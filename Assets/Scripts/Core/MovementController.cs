using UnityEngine;
using System;
using UnityEngine.SceneManagement;

namespace CasualPrototype.Core
{
    /// <summary>
    /// 移动控制器，挂载在主角对象上。
    /// 接收虚拟摇杆方向并移动主角，支持点击地面瞬移。
    /// 到达目标后停止并抛出 OnMoveCompleted。
    /// Update() 内零 GC：不使用 LINQ、不拼字符串、不频繁实例化对象。
    /// </summary>
    public class MovementController : MonoBehaviour
    {
        public event System.Action OnMoveCompleted;
        public event System.Action OnTeleported;
        public event System.Action OnLaunched;
        public Vector3 TeleportOrigin { get; private set; }
        public float TeleportReadyFraction => _teleportCooldown > 0f
            ? 1f - Mathf.Clamp01(_teleportCooldownTimer / _teleportCooldown)
            : 1f;

        [Header("引用")]
        [Tooltip("移动数值配置（ScriptableObject）")]
        [SerializeField]
        private CombatConfig _combatConfig;

        [Tooltip("起伏地面的碰撞体；未设置时按平地移动。")]
        [SerializeField]
        private Collider _groundCollider;

        [Header("场景障碍")]
        [Tooltip("阻挡玩家移动的石头碰撞体，由场景配置。")]
        [SerializeField] private Collider[] _rockObstacles;
        [Tooltip("玩家移动时的水平碰撞检测半径（米）。")]
        [Min(0.01f)] [SerializeField] private float _obstacleProbeRadius = 0.3f;
        [Tooltip("水平检测中心离地高度（米）。")]
        [Min(0.01f)] [SerializeField] private float _obstacleProbeHeight = 0.3f;
        private static readonly RaycastHit[] s_obstacleHits = new RaycastHit[128];

        [Header("击飞动画")]
        [Tooltip("击飞动画片段的原始时长，用于与击飞时间同步。")]
        [Min(0.01f)] [SerializeField] private float _hitAirborneClipDuration = 0.45f;
        [Tooltip("击飞与待机之间的动画过渡时间。")]
        [Min(0f)] [SerializeField] private float _hitAirborneBlendDuration = 0.04f;

        [Header("瞬移")]
        [Tooltip("瞬移的最大距离（米）")]
        [Min(0f)]
        [SerializeField]
        private float _teleportMaxDistance = 8f;

        [Tooltip("瞬移冷却（秒）")]
        [Min(0f)]
        [SerializeField]
        private float _teleportCooldown = 1f;

        [Header("运行时状态")]
        [SerializeField]
        private Vector3 _currentTarget;
        [SerializeField]
        private bool _isMoving;

        private Transform _transform;
        private Animator _animator;
        public delegate float EnemyBodyStepLimiter(Scene scene, Vector3 origin, Vector3 direction, float distance, float radius);

        private Func<bool> _blocksEnemyBodies;
        private EnemyBodyStepLimiter _enemyBodyStepLimiter;
        private Transform _bossBody;
        private float _bossBodyRadius;

        public float BodyRadius => _obstacleProbeRadius;
        public bool BlocksEnemyBodies => _blocksEnemyBodies == null || _blocksEnemyBodies();

        public void ConfigureEnemyBodyBlocking(Func<bool> canCollide, EnemyBodyStepLimiter limiter)
        {
            _blocksEnemyBodies = canCollide;
            _enemyBodyStepLimiter = limiter;
        }

        public void SetBossBody(Transform body, float radius)
        {
            _bossBody = body;
            _bossBodyRadius = radius;
        }

        public bool TouchesEnemyBody(Vector3 center, float radius)
        {
            Vector3 offset = _transform.position - center;
            offset.y = 0f;
            float contactRadius = BodyRadius + radius + 0.001f;
            return offset.sqrMagnitude <= contactRadius * contactRadius;
        }

        private float ClipEnemyBodies(Vector3 origin, Vector3 direction, float distance)
        {
            if (!BlocksEnemyBodies) return direction == Vector3.zero ? 1f : distance;
            float limit = _enemyBodyStepLimiter != null
                ? _enemyBodyStepLimiter(gameObject.scene, origin, direction, distance, BodyRadius)
                : direction == Vector3.zero ? 1f : distance;
            if (_bossBody == null || !_bossBody.gameObject.activeInHierarchy) return limit;
            Vector3 normal = Vector3.zero;
            return LimitAtBody(origin, direction, _bossBody.position, BodyRadius + _bossBodyRadius,
                limit, direction == Vector3.zero, ref normal);
        }

        public static float LimitAtBody(Vector3 origin, Vector3 direction, Vector3 center, float radius,
            float limit, bool testPoint, ref Vector3 obstacleNormal)
        {
            Vector3 toBody = center - origin;
            toBody.y = 0f;
            float gapSquared = toBody.sqrMagnitude - radius * radius;
            if (testPoint) return gapSquared < 0f ? 0f : limit;
            float projection = Vector3.Dot(toBody, direction);
            if (projection <= 0.00001f) return limit;
            float discriminant = projection * projection - gapSquared;
            if (discriminant <= 0f) return limit;
            float contact = Mathf.Max(0f, projection - Mathf.Sqrt(discriminant));
            if (contact >= limit) return limit;
            obstacleNormal = (direction * contact - toBody).normalized;
            return contact;
        }

        private Vector3 ClipMovementAtEnemyBodies(Vector3 origin, Vector3 destination)
        {
            Vector3 delta = destination - origin;
            delta.y = 0f;
            float distance = delta.magnitude;
            if (distance <= 0.00001f) return destination;
            Vector3 direction = delta / distance;
            return origin + direction * ClipEnemyBodies(origin, direction, distance);
        }
        private bool _hasRunPlayback;
        private float _currentMoveSpeed;
        private float _joystickSpeed;
        private Camera _movementCamera;
        private Vector2 _joystickInput;
        private bool _joystickWasMoving;
        private Vector3 _movementCircleCenter;
        private float _movementCircleRadius;
        private float _teleportCooldownTimer;
        private float _teleportFacingRemaining;
        private Vector3 _knockbackVelocity;
        private float _knockbackRemaining;
        private float _knockbackDuration;
        private float _knockbackHeight;
        private Vector3 _knockbackGroundPosition;
        private bool _airborneAnimationActive;
        private float _animatorSpeedBeforeAirborne;

        private static readonly int s_moveSpeedHash = Animator.StringToHash("MoveSpeed");
        private static readonly int s_runPlaybackHash = Animator.StringToHash("RunPlayback");
        private static readonly int s_hitAirborneHash = Animator.StringToHash("HitAirborne");
        private static readonly int s_idleHash = Animator.StringToHash("Idle");

        public float MoveSpeed => _combatConfig != null ? _combatConfig.MoveSpeed : 5f;
        public float CurrentMoveSpeed => _currentMoveSpeed;
        internal bool IsInKnockback => _knockbackRemaining > 0f;
        public float StopDistance => _combatConfig != null ? _combatConfig.StopDistance : 0.1f;
        public float RotationSpeed => _combatConfig != null ? _combatConfig.RotationSpeed : 10f;

        public Vector3 CurrentTarget
        {
            get => _currentTarget;
            private set => _currentTarget = value;
        }

        public bool IsMoving
        {
            get => _isMoving;
            private set => _isMoving = value;
        }

        private void Awake()
        {
            _transform = transform;
            _animator = GetComponentInChildren<Animator>(true);
            if (_animator != null)
            {
                foreach (var parameter in _animator.parameters)
                    _hasRunPlayback |= parameter.nameHash == s_runPlaybackHash && parameter.type == AnimatorControllerParameterType.Float;
            }
            _movementCamera = Camera.main;
            if (TryGetGroundPosition(_transform.position, out var groundPosition))
            {
                _transform.position = groundPosition;
            }
            CurrentTarget = _transform.position;
            IsMoving = false;
        }

        private void OnDisable()
        {
            if (_airborneAnimationActive && _animator != null)
            {
                _animator.speed = _animatorSpeedBeforeAirborne;
                _airborneAnimationActive = false;
            }
        }

        private void Update()
        {
            float deltaTime = Time.deltaTime;
            if (deltaTime <= 0f) return;

            if (_teleportCooldownTimer > 0f)
            {
                _teleportCooldownTimer -= deltaTime;
            }
            bool preserveTeleportFacing = _teleportFacingRemaining > 0f;
            if (preserveTeleportFacing)
                _teleportFacingRemaining = Mathf.Max(0f, _teleportFacingRemaining - deltaTime);

            if (_knockbackRemaining > 0f)
            {
                float elapsed = Mathf.Min(deltaTime, _knockbackRemaining);
                Vector3 next = ClampToMovementCircle(_knockbackGroundPosition + _knockbackVelocity * elapsed);
                if (IsRockBlocked(_knockbackGroundPosition, next) ||
                    (_groundCollider != null && !TryGetGroundPosition(next, out next)))
                {
                    next = _knockbackGroundPosition;
                    _knockbackVelocity = Vector3.zero;
                }
                _knockbackGroundPosition = next;
                _knockbackRemaining = Mathf.Max(0f, _knockbackRemaining - elapsed);
                float progress = 1f - _knockbackRemaining / _knockbackDuration;
                next.y += 4f * _knockbackHeight * progress * (1f - progress);
                _transform.position = next;
                CurrentTarget = _transform.position;
                if (_knockbackRemaining <= 0f) FinishAirborneAnimation();
                return;
            }

            if (_joystickInput.sqrMagnitude > 0.000001f)
            {
                Vector3 joystickDirection = GetCameraRelativeDirection(_joystickInput);
                CurrentTarget = _transform.position + joystickDirection.normalized * 10f;
                IsMoving = true;
                _joystickWasMoving = true;
            }
            else if (_joystickWasMoving)
            {
                _joystickWasMoving = false;
                Stop();
            }

            if (!IsMoving)
            {
                return;
            }

            float requestedSpeed = _joystickWasMoving ? GetJoystickSpeed(deltaTime) : MoveSpeed;
            var horizontalTarget = CurrentTarget;
            Vector3 origin = _transform.position;
            horizontalTarget.y = origin.y;
            var nextPosition = ClampToMovementCircle(Vector3.MoveTowards(origin, horizontalTarget, requestedSpeed * deltaTime));
            if (TryGetBlockingRockHit(origin, nextPosition, _obstacleProbeRadius, _obstacleProbeHeight, out var hit))
            {
                nextPosition = ResolveObstacleMovement(origin, nextPosition - origin, hit, _joystickWasMoving);
                Vector3 inside = ClampToMovementCircle(nextPosition);
                if (inside != nextPosition && IsRockBlocked(origin, inside)) inside = origin;
                nextPosition = inside;
                if ((nextPosition - origin).sqrMagnitude < 0.00000001f)
                {
                    Stop();
                    return;
                }
            }
            nextPosition = ClipMovementAtEnemyBodies(origin, nextPosition);
            if ((_movementCircleRadius > 0f && _joystickWasMoving && (nextPosition - origin).sqrMagnitude < 0.00000001f) ||
                (_groundCollider != null && !TryGetGroundPosition(nextPosition, out nextPosition)))
            {
                Stop();
                return;
            }
            _transform.position = nextPosition;

            Vector3 direction = nextPosition - origin;
            direction.y = 0f;
            _currentMoveSpeed = direction.magnitude / deltaTime;
            if (!preserveTeleportFacing && direction.sqrMagnitude > 0.00000001f)
            {
                Quaternion targetRotation = Quaternion.LookRotation(direction);
                float turnRate = RotationSpeed;
                if (_joystickWasMoving)
                {
                    float sharpness = Mathf.InverseLerp(0.7071f, 0f, Vector3.Dot(_transform.forward, direction.normalized));
                    float multiplier = _combatConfig != null ? _combatConfig.SharpTurnMultiplier : 1.65f;
                    turnRate *= Mathf.Lerp(1f, multiplier, sharpness);
                }
                _transform.rotation = Quaternion.Slerp(_transform.rotation, targetRotation, 1f - Mathf.Exp(-turnRate * deltaTime));
            }

            // RunPlayback only scales the run clip. Impact and idle animation retain their own timing.
            if (_animator != null)
            {
                _animator.SetFloat(s_moveSpeedHash, _currentMoveSpeed > 0.01f ? 1f : 0f);
                if (_hasRunPlayback)
                {
                    float playback = Mathf.Lerp(0.35f, 1f, Mathf.Clamp01(_currentMoveSpeed / Mathf.Max(0.01f, MoveSpeed)));
                    _animator.SetFloat(s_runPlaybackHash, playback, 0.04f, deltaTime);
                }
            }

            // 到达目标判定
            horizontalTarget.y = _transform.position.y;
            if (Vector3.Distance(_transform.position, horizontalTarget) < StopDistance)
            {
                horizontalTarget = ClipMovementAtEnemyBodies(_transform.position, horizontalTarget);
                if (!IsRockBlocked(_transform.position, horizontalTarget) && (_groundCollider == null || TryGetGroundPosition(horizontalTarget, out horizontalTarget)))
                {
                    _transform.position = horizontalTarget;
                    CurrentTarget = horizontalTarget;
                }
                Stop();
                OnMoveCompleted?.Invoke();
            }
        }

        private float GetJoystickSpeed(float deltaTime)
        {
            float desired = MoveSpeed * _joystickInput.magnitude;
            float ramp = _combatConfig != null ? _combatConfig.JoystickStartRamp : 0.075f;
            if (ramp <= 0f || desired <= _joystickSpeed)
                return _joystickSpeed = desired;

            const float initialSpeedFraction = 0.65f;
            float startSpeed = Mathf.Max(_joystickSpeed, desired * initialSpeedFraction);
            _joystickSpeed = Mathf.MoveTowards(startSpeed, desired, MoveSpeed * (1f - initialSpeedFraction) * deltaTime / ramp);
            return _joystickSpeed;
        }

        /// <summary>检查水平移动路径是否被当前场景的石头阻挡。</summary>
        public bool IsRockBlocked(Vector3 from, Vector3 to)
        {
            return IsRockBlockedForAgent(from, to, _obstacleProbeRadius, _obstacleProbeHeight);
        }

        /// <summary>使用调用者的体型检测当前场景中的石头。</summary>
        public bool IsRockBlockedForAgent(Vector3 from, Vector3 to, float radius, float height)
        {
            return TryGetBlockingRock(from, to, radius, height, out _);
        }

        /// <summary>返回路径上最近的石头，供追击者计算绕行点。</summary>
        public bool TryGetBlockingRock(Vector3 from, Vector3 to, float radius, float height, out Collider blockingRock)
        {
            bool blocked = TryGetBlockingRockHit(from, to, radius, height, out var nearestHit);
            blockingRock = nearestHit.collider;
            return blocked;
        }

        private bool TryGetBlockingRockHit(Vector3 from, Vector3 to, float radius, float height, out RaycastHit nearestHit)
        {
            nearestHit = default;
            if (_rockObstacles == null || _rockObstacles.Length == 0) return false;
            Vector3 delta = to - from;
            delta.y = 0f;
            float distance = delta.magnitude;
            if (distance <= 0.0001f) return false;
            Vector3 origin = from + Vector3.up * Mathf.Max(0.01f, height);
            Vector3 direction = delta / distance;
            int count = Physics.SphereCastNonAlloc(origin, Mathf.Max(0.01f, radius), direction, s_obstacleHits, distance, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            float nearestDistance = float.PositiveInfinity;
            for (int i = 0; i < count; i++)
            {
                RaycastHit hit = s_obstacleHits[i];
                Collider obstacle = hit.collider;
                for (int j = 0; j < _rockObstacles.Length; j++)
                {
                    if (obstacle != _rockObstacles[j] || hit.distance >= nearestDistance) continue;
                    if (hit.distance == 0f && CanLeaveBoxContact(obstacle, origin, direction)) break;
                    nearestHit = hit;
                    nearestDistance = hit.distance;
                    break;
                }
            }
            return nearestDistance < float.PositiveInfinity;
        }

        private Vector3 ResolveObstacleMovement(Vector3 origin, Vector3 movement, RaycastHit hit, bool slide)
        {
            const float contactMargin = 0.01f;
            Vector3 approach = movement.normalized * Mathf.Max(0f, hit.distance - contactMargin);
            Vector3 contact = origin + approach;
            if (!slide) return contact;

            Vector3 normal = hit.normal;
            if (hit.distance == 0f)
            {
                if (!(hit.collider is BoxCollider box)) return contact;
                Vector3 center = origin + Vector3.up * _obstacleProbeHeight;
                normal = center - box.ClosestPoint(center);
            }
            normal.y = 0f;
            if (normal.sqrMagnitude < 0.01f) return contact;

            Vector3 tangent = Vector3.ProjectOnPlane(movement - approach, normal);
            if (TryGetBlockingRockHit(contact, contact + tangent, _obstacleProbeRadius, _obstacleProbeHeight, out var nextHit))
                tangent = tangent.normalized * Mathf.Max(0f, nextHit.distance - contactMargin);
            return contact + tangent;
        }

        private static bool CanLeaveBoxContact(Collider obstacle, Vector3 origin, Vector3 direction)
        {
            if (!(obstacle is BoxCollider)) return false;

            // A cast that starts touching a box reports distance zero even when leaving it.
            Vector3 outward = origin - obstacle.ClosestPoint(origin);
            outward.y = 0f;
            return outward.sqrMagnitude > 0.000001f && Vector3.Dot(outward, direction) >= -0.00001f;
        }

        /// <summary>检查指定位置是否与当前场景的石头重叠。</summary>
        public bool IsRockAtPosition(Vector3 position)
        {
            if (_rockObstacles == null) return false;
            Vector3 probe = position + Vector3.up * _obstacleProbeHeight;
            float radiusSquared = _obstacleProbeRadius * _obstacleProbeRadius;
            for (int i = 0; i < _rockObstacles.Length; i++)
            {
                Collider obstacle = _rockObstacles[i];
                if (obstacle != null && obstacle.enabled && obstacle.gameObject.activeInHierarchy &&
                    obstacle.bounds.SqrDistance(probe) < radiusSquared) return true;
            }
            return false;
        }

        /// <summary>
        /// 设置新的移动目标点（由 InputDetector 调用）。
        /// </summary>
        public void SetTarget(Vector3 worldPosition)
        {
            if (_knockbackRemaining > 0f) return;
            worldPosition = ClampToMovementCircle(worldPosition);
            if (_groundCollider == null)
            {
                worldPosition.y = _transform.position.y;
            }
            else if (!TryGetGroundPosition(worldPosition, out worldPosition))
            {
                return;
            }
            if (_joystickInput.sqrMagnitude <= 0.000001f) _joystickWasMoving = false;
            CurrentTarget = worldPosition;
            IsMoving = true;
        }

        /// <summary>设置摇杆方向；零向量表示松手。</summary>
        public void SetJoystickInput(Vector2 input)
        {
            _joystickInput = Vector2.ClampMagnitude(input, 1f);
        }

        /// <summary>切换关卡时更换阻挡玩家与敌人的场景障碍。</summary>
        public void SetLevelObstacles(Collider[] obstacles)
        {
            _rockObstacles = obstacles;
        }

        public void SetMovementCircle(Vector3 center, float radius)
        {
            _movementCircleCenter = center;
            _movementCircleRadius = Mathf.Max(0f, radius);
            CurrentTarget = ClampToMovementCircle(CurrentTarget);
        }

        public void ClearMovementCircle() => _movementCircleRadius = 0f;

        private Vector3 ClampToMovementCircle(Vector3 position)
        {
            if (_movementCircleRadius <= 0f) return position;
            Vector3 offset = position - _movementCircleCenter;
            offset.y = 0f;
            if (offset.sqrMagnitude <= _movementCircleRadius * _movementCircleRadius) return position;
            Vector3 boundary = _movementCircleCenter + offset.normalized * _movementCircleRadius;
            boundary.y = position.y;
            return boundary;
        }

        /// <summary>将鼠标点击的地面位置作为移动目标。</summary>
        public void SetTargetScreen(Vector2 screenPosition)
        {
            if (_movementCamera == null || _groundCollider == null) return;
            Ray ray = _movementCamera.ScreenPointToRay(screenPosition);
            if (_groundCollider.Raycast(ray, out RaycastHit hit, _movementCamera.farClipPlane))
                SetTarget(hit.point);
        }

        /// <summary>向当前移动方向瞬移；静止时沿角色朝向瞬移。</summary>
        public void TeleportForward()
        {
            Vector3 direction = IsMoving ? CurrentTarget - _transform.position : _transform.forward;
            direction.y = 0f;
            if (direction.sqrMagnitude < 0.0001f) direction = _transform.forward;
            direction.y = 0f;
            if (direction.sqrMagnitude > 0.0001f)
                TeleportTo(_transform.position + direction.normalized * _teleportMaxDistance);
        }

        private Vector3 GetCameraRelativeDirection(Vector2 input)
        {
            Vector3 forward = _movementCamera != null ? _movementCamera.transform.forward : Vector3.forward;
            forward.y = 0f;
            forward = forward.sqrMagnitude > 0.0001f ? forward.normalized : Vector3.forward;
            Vector3 right = new Vector3(forward.z, 0f, -forward.x);
            return right * input.x + forward * input.y;
        }

        public void TeleportInDirection(Vector2 input)
        {
            if (input.sqrMagnitude <= 0.0001f) return;
            Vector3 direction = GetCameraRelativeDirection(input.normalized);
            TeleportTo(_transform.position + direction * _teleportMaxDistance);
        }

        /// <summary>点击屏幕地面并尝试瞬移；地面以外的位置不会触发。</summary>
        public void TeleportToScreen(Vector2 screenPosition)
        {
            if (_movementCamera == null || _groundCollider == null) return;
            Ray ray = _movementCamera.ScreenPointToRay(screenPosition);
            if (_groundCollider.Raycast(ray, out RaycastHit hit, _movementCamera.farClipPlane))
                TeleportTo(hit.point);
        }

        /// <summary>向目标最多瞬移 <see cref="_teleportMaxDistance"/> 米，冷却期内忽略。</summary>
        public void TeleportTo(Vector3 worldPosition)
        {
            if (_knockbackRemaining > 0f || Time.timeScale <= 0f) return;
            if (_teleportCooldownTimer > 0f)
            {
                return;
            }

            var delta = worldPosition - _transform.position;
            delta.y = 0f;
            Vector3 direction = delta.normalized;
            float distance = LimitTeleportDistance(direction, Mathf.Min(delta.magnitude, _teleportMaxDistance));
            if (distance < 0.05f)
            {
                return;
            }

            if (!TryGetTeleportLanding(direction, distance, out var target)) return;
            TeleportOrigin = _transform.position;
            _transform.position = target;
            _transform.rotation = Quaternion.LookRotation(direction);
            _teleportFacingRemaining = _combatConfig != null ? _combatConfig.TeleportFacingHoldSeconds : 0.16f;
            Stop();
            _teleportCooldownTimer = _teleportCooldown;
            OnTeleported?.Invoke();
            OnMoveCompleted?.Invoke();
        }

        private float LimitTeleportDistance(Vector3 direction, float distance)
        {
            if (_movementCircleRadius <= 0f) return distance;

            Vector3 offset = _transform.position - _movementCircleCenter;
            offset.y = 0f;
            float projection = Vector3.Dot(offset, direction);
            float discriminant = projection * projection + _movementCircleRadius * _movementCircleRadius - offset.sqrMagnitude;
            float exit = -projection + Mathf.Sqrt(Mathf.Max(0f, discriminant));
            return Mathf.Min(distance, Mathf.Max(0f, exit));
        }

        private bool TryGetTeleportLanding(Vector3 direction, float distance, out Vector3 target)
        {
            // Only recover nearby landings, along the selected direction.
            float recovery = _combatConfig != null ? _combatConfig.TeleportLandingRecoveryDistance : 1.25f;
            const int recoverySteps = 5;
            for (int i = 0; i <= recoverySteps; i++)
            {
                float landingDistance = distance - recovery * i / recoverySteps;
                if (i > 0 && (recovery <= 0f || landingDistance < 0.35f)) break;
                target = ClampToMovementCircle(_transform.position + direction * landingDistance);
                var offset = target - _transform.position;
                offset.y = 0f;
                if (offset.sqrMagnitude < 0.05f * 0.05f) break;
                if ((_groundCollider == null || TryGetGroundPosition(target, out target)) && !IsRockAtPosition(target) &&
                    ClipEnemyBodies(target, Vector3.zero, 0f) > 0f) return true;
            }
            target = default;
            return false;
        }

        /// <summary>
        /// 停止移动。
        /// </summary>
        public void Stop()
        {
            IsMoving = false;
            _currentMoveSpeed = 0f;
            _joystickSpeed = 0f;
            CurrentTarget = _transform.position;

            if (_animator != null)
            {
                _animator.SetFloat(s_moveSpeedHash, 0f);
            }
        }

        /// <summary>取消当前移动并按指定方向施加短暂击退，仍受场景障碍和地面约束。</summary>
        public void ApplyKnockback(Vector3 direction, float distance, float duration)
        {
            ApplyKnockback(direction, distance, duration, 0f);
        }

        /// <summary>施加带可配置抛起高度的击退，结束时返回地面。</summary>
        public void ApplyKnockback(Vector3 direction, float distance, float duration, float height)
        {
            direction.y = 0f;
            if (direction.sqrMagnitude < 0.0001f || distance <= 0f || duration <= 0f) return;
            if (_airborneAnimationActive) FinishAirborneAnimation();
            Stop();
            _knockbackVelocity = direction.normalized * (distance / duration);
            _knockbackRemaining = duration;
            _knockbackDuration = duration;
            _knockbackHeight = Mathf.Max(0f, height);
            _knockbackGroundPosition = _transform.position;
            if (_knockbackHeight > 0f) OnLaunched?.Invoke();
            if (_knockbackHeight > 0f && _animator != null && _animator.HasState(0, s_hitAirborneHash))
            {
                _animatorSpeedBeforeAirborne = _animator.speed;
                _airborneAnimationActive = true;
                _animator.speed = _hitAirborneClipDuration / duration;
                _animator.CrossFadeInFixedTime(s_hitAirborneHash, _hitAirborneBlendDuration, 0);
            }
        }

        private void FinishAirborneAnimation()
        {
            if (!_airborneAnimationActive) return;
            _airborneAnimationActive = false;
            if (_animator == null) return;
            _animator.speed = _animatorSpeedBeforeAirborne;
            if (_animator.HasState(0, s_idleHash))
                _animator.CrossFadeInFixedTime(s_idleHash, _hitAirborneBlendDuration, 0);
        }

        public bool TryGetGroundPosition(Vector3 position, out Vector3 groundPosition)
        {
            groundPosition = position;
            if (_groundCollider == null || !_groundCollider.enabled || !_groundCollider.gameObject.activeInHierarchy)
            {
                return false;
            }

            var bounds = _groundCollider.bounds;
            var origin = new Vector3(position.x, bounds.max.y + 1f, position.z);
            if (!_groundCollider.Raycast(new Ray(origin, Vector3.down), out var hit, bounds.size.y + 2f))
            {
                return false;
            }

            groundPosition.y = hit.point.y;
            return true;
        }

        /// <summary>
        /// 外部接口：供其他系统（如战斗、波次系统）暂时禁用移动。
        /// </summary>
        public void SetMovingEnabled(bool enabled)
        {
            if (!enabled)
            {
                Stop();
            }
        }
    }
}
