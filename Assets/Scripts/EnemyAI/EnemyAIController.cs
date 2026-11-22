using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using CasualPrototype.Combat;
using CasualPrototype.Core;

namespace CasualPrototype.EnemyAI
{
    /// <summary>
    /// 敌人 AI 控制器（实现 Docs/specs/09-EnemyAI design.md 的 EnemyAI 职责）。
    /// 本版本实现状态：Idle / Chasing（含小怪 A 接触伤害 R-AI-001）/ Jumping（小怪 B 跳跃攻击 R-AI-002）
    /// / Throwing（小怪 C 远程投掷 R-AI-003）/ Dead；Boss 行为待后续任务。
    /// 跳跃时序与 Buffalo_Jump_Attack_Trial（v09）对齐：
    /// 起跳 0.60s 显示落点预警 → 1.333s 落地结算范围伤害 2 点 → 1.60s 动作结束回追击。
    /// 发动时锁定目标位置，按动画骨骼的水平进度调整视觉落点，动作结束后将 transform 对齐到锁定点。
    /// 伤害节流：小怪 A 的接触伤害依赖玩家的 1 秒无敌帧（PlayerHealth），本控制器不再自写计时器。
    /// Update() 内零 GC：OverlapSphereNonAlloc / SphereCastNonAlloc、静态复用缓冲、缓存 Animator 哈希与目标 IDamageable。
    /// </summary>
    [RequireComponent(typeof(EnemyHealth))]
    public sealed class EnemyAIController : MonoBehaviour, IEnemyAI
    {
        private static readonly List<EnemyAIController> s_bodies = new List<EnemyAIController>(32);
        private CapsuleCollider _body;
        private float _bodyRadius;
        private Vector3 _bodyRestCenter;

        public static float GetBodyRadius(CapsuleCollider body)
        {
            if (body == null || !body.enabled || body.isTrigger) return 0f;
            Vector3 scale = body.transform.lossyScale;
            return body.radius * Mathf.Max(Mathf.Abs(scale.x), Mathf.Abs(scale.z));
        }

        public static bool IsBodySpaceFree(Scene scene, Vector3 position, float radius) =>
            ClipBodyStep(scene, position, Vector3.zero, 0f, radius, null, out _) > 0f;

        private static float ClipBodyStep(Scene scene, Vector3 origin, Vector3 direction, float distance,
            float radius, EnemyAIController self, out Vector3 obstacleNormal)
        {
            obstacleNormal = Vector3.zero;
            bool testPoint = direction == Vector3.zero;
            float limit = testPoint ? 1f : distance;
            if (radius <= 0f) return limit;
            foreach (EnemyAIController other in s_bodies)
            {
                if (other == self || other.gameObject.scene != scene || other._bodyRadius <= 0f ||
                    other._body == null || !other._body.enabled) continue;
                float combined = radius + other._bodyRadius;
                limit = MovementController.LimitAtBody(origin, direction, other._transform.position, combined, limit, testPoint, ref obstacleNormal);
                if (other._currentState == EnemyState.Jumping)
                    limit = MovementController.LimitAtBody(origin, direction, other.LandingPoint, combined, limit, testPoint, ref obstacleNormal);
                if (limit <= 0f) break;
            }
            return limit;
        }

        public static float ClipPlayerStep(Scene scene, Vector3 origin, Vector3 direction, float distance, float radius)
        {
            Vector3 normal = Vector3.zero;
            bool testPoint = direction == Vector3.zero;
            float limit = testPoint ? 1f : distance;
            foreach (EnemyAIController enemy in s_bodies)
            {
                if (enemy.gameObject.scene != scene || !enemy._body.enabled ||
                    (enemy._currentState == EnemyState.Jumping && !enemy._damageApplied)) continue;
                limit = MovementController.LimitAtBody(origin, direction, enemy.ContactCenter, radius + enemy._bodyRadius,
                    limit, testPoint, ref normal);
                if (limit <= 0f) break;
            }
            return limit;
        }

        private Vector3 ContactCenter => _currentState == EnemyState.Jumping ? LandingPoint : _transform.position;

        public event System.Action OnJumpWarning;
        public event System.Action OnJumpLanded;
        public event System.Action OnContactHit;
        [Header("类型与配置")]
        [Tooltip("敌人类型；本版本实现 B（跳跃攻击）")]
        [SerializeField]
        private EnemyType _enemyType = EnemyType.B;

        [Tooltip("AI 数值配置（ScriptableObject）")]
        [SerializeField]
        private EnemyAIConfig _config;

        [Header("引用")]
        [Tooltip("追击目标（玩家）")]
        [SerializeField]
        private Transform _target;

        [Tooltip("跳跃动画 Animator；留空时自动取子对象上的")]
        [SerializeField]
        private Animator _animator;

        [Tooltip("落点预警特效视图；留空则不显示预警")]
        [SerializeField]
        private LandingWarnFxView _warnFx;

        [Header("远程投掷（小怪 C，R-AI-003）")]
        [Tooltip("椰子落点预警圈预制体")]
        [SerializeField]
        private LandingWarnFxView _throwWarningPrefab;

        [Tooltip("弹幕预制体（含 EnemyProjectile 脚本）；留空则不发射弹幕")]
        [SerializeField]
        private EnemyProjectile _projectilePrefab;

        [Tooltip("弹幕出生点；留空则用敌人自身前方偏上的默认点")]
        [SerializeField]
        private Transform _projectileSpawnPoint;

        [Tooltip("弹幕对象池初始容量")]
        [Min(1)]
        [SerializeField]
        private int _projectilePoolCapacity = 8;

        [Tooltip("弹幕对象池最大容量")]
        [Min(1)]
        [SerializeField]
        private int _projectilePoolMaxSize = 32;

        [Tooltip("投掷动画状态名（Animator State 完整名）；留空则不播动画")]
        [SerializeField]
        private string _throwStateName = "";

        [Tooltip("投掷动画里椰子脱手的时刻（秒，从进入 Throwing 起算）")]
        [Min(0f)]
        [SerializeField]
        private float _throwReleaseTime = 0.45f;

        [Tooltip("投掷状态持续时长（秒）；应与投掷动画总时长一致")]
        [Min(0.05f)]
        [SerializeField]
        private float _throwRecoverTime = 0.8f;

        [Tooltip("投掷结束后切换到的动画状态名；留空则不改")]
        [SerializeField]
        private string _throwRecoverStateName = "";

        [Tooltip("抛射角解算失败时的兜底仰角（度）；速度不足以覆盖距离时使用")]
        [SerializeField]
        [Range(5f, 80f)]
        private float _throwFallbackAngle = 35f;

        [Tooltip("瞄准点相对目标重心的抬高量（米）；一般取目标胶囊体中心高度")]
        [SerializeField]
        private Vector3 _projectileAimOffset = new Vector3(0f, 0.9f, 0f);

        [Tooltip("投掷时握在手中的椰子道具预制体（挂在出生点上）；留空则不显示手中椰子")]
        [SerializeField]
        private GameObject _heldPropPrefab;

        [Tooltip("手中椰子相对手部骨骼的本地偏移")]
        [SerializeField]
        private Vector3 _heldPropLocalOffset = Vector3.zero;

        [Tooltip("手中椰子的本地欧拉角")]
        [SerializeField]
        private Vector3 _heldPropLocalEuler = Vector3.zero;

        [Tooltip("手中椰子的统一缩放；0 表示沿用预制体自身缩放")]
        [SerializeField]
        private float _heldPropScale = 0f;

        [Header("追击动画（可选，留空不影响 A/B 小怪）")]
        [Tooltip("追击移动时播放的动画状态名；留空则不播")]
        [SerializeField]
        private string _moveStateName = "";

        [Tooltip("原地待机时播放的动画状态名；留空则不播")]
        [SerializeField]
        private string _idleStateName = "";

        [Header("程序化跑动（没有 Move 动画时使用，例如小怪 B）")]
        [Tooltip("没有 Move 动画时，用上下起伏 + 左右摇摆模拟跑动")]
        [SerializeField]
        private bool _proceduralRunBob = true;

        [Tooltip("跑动上下起伏高度（米）")]
        [Min(0f)]
        [SerializeField]
        private float _runBobHeight = 0.06f;

        [Tooltip("跑动起伏频率（次/秒）")]
        [Min(0f)]
        [SerializeField]
        private float _runBobFrequency = 8f;

        [Tooltip("跑动左右摇摆角度（度）")]
        [Min(0f)]
        [SerializeField]
        private float _runBobSwayDegrees = 3f;

        [Tooltip("跑动前倾角度（度）")]
        [Min(0f)]
        [SerializeField]
        private float _runBobLeanDegrees = 6f;

        [Header("运行时状态（只读）")]
        [SerializeField]
        private EnemyState _currentState = EnemyState.Idle;

        [SerializeField]
        private float _jumpTimer;

        [SerializeField]
        private float _throwTimer;

        [SerializeField]
        private float _stateTime;

        /// <summary>小怪 C 投掷状态内是否已经放过弹幕（保证一次投掷只发一枚）。</summary>
        private bool _throwFired;
        private float _throwImpactTime;
        private Vector3 _throwImpactPoint;
        private LandingWarnFxView _throwWarning;

        private static readonly int JumpStateHash = Animator.StringToHash("JumpAttack");

        private Transform _transform;
        private EnemyHealth _health;
        private bool _warnShown;
        private bool _damageApplied;
        private Transform _jumpMotionBone;
        private Vector3 _jumpBoneStart;
        private Vector3 _jumpStartPosition;
        private Vector3 _jumpForward;
        private IDamageable _targetDamageable;
        private MovementController _targetMovement;
        private EnemyProjectilePool _projectilePool;

        /// <summary>投掷时握在手中的椰子道具实例（挂在出生点上，脱手时关闭）。</summary>
        private GameObject _heldProp;

        /// <summary>当前正在播放的追击动画状态全名；避免每帧重复 Play。</summary>
        private string _activeLocoState;

        /// <summary>程序化跑动的视觉根（模型根）及其基准局部姿态。</summary>
        private Transform _visualRoot;
        private Vector3 _visualBaseLocalPosition;
        private Quaternion _visualBaseLocalRotation;
        private float _runBobPhase;
        private bool _runBobActive;
        private bool _runBobDesired;
        private bool _hasRockDetour;
        private Vector3 _rockDetourPoint;

        /// <summary>最近一次跳跃的落点（世界坐标），供调试与测试读取。</summary>
        public Vector3 LandingPoint { get; private set; }

        /// <summary>累计跳跃次数（调试与测试用）。</summary>
        public int JumpCount { get; private set; }

        public EnemyType Type => _enemyType;

        public void SetInitialThrowDelay(float delay)
        {
            if (_enemyType == EnemyType.C) _throwTimer = -Mathf.Max(0f, delay);
        }
        public EnemyState CurrentState => _currentState;

        private void Awake()
        {
            _transform = transform;
            _body = GetComponent<CapsuleCollider>();
            if (_body != null) _bodyRestCenter = _body.center;
            _health = GetComponent<EnemyHealth>();
            if (_animator == null)
            {
                _animator = GetComponentInChildren<Animator>(true);
            }

            if (_animator != null)
            {
                _visualRoot = _animator.transform;
                _visualBaseLocalPosition = _visualRoot.localPosition;
                _visualBaseLocalRotation = _visualRoot.localRotation;
                _jumpMotionBone = _animator.transform.Find("BuffaloJump_Trial_Rig/root");
            }

            // 缓存目标的 IDamageable，避免在 Update 里 GetComponent（热路径零分配）
            _targetDamageable = _target != null ? _target.GetComponentInParent<IDamageable>() : null;
            _targetMovement = _target != null ? _target.GetComponentInParent<MovementController>() : null;

            // 小怪 C 弹幕对象池：池内对象挂在敌人自身层级下，随敌人一并销毁
            if (_projectilePrefab != null)
            {
                _projectilePool = new EnemyProjectilePool(_projectilePrefab, _transform, _projectilePoolCapacity, _projectilePoolMaxSize);
            }

            if (_enemyType == EnemyType.C && _throwWarningPrefab != null)
            {
                _throwWarning = Instantiate(_throwWarningPrefab);
                UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(_throwWarning.gameObject, gameObject.scene);
                _throwWarning.Hide();
            }

            // 小怪 C 手中椰子：挂在手部骨骼上，投掷起手时显示、脱手帧关闭
            if (_heldPropPrefab != null && _projectileSpawnPoint != null)
            {
                _heldProp = Instantiate(_heldPropPrefab, _projectileSpawnPoint, false);
                _heldProp.name = _heldPropPrefab.name + "_Held";
                _heldProp.transform.localPosition = _heldPropLocalOffset;
                _heldProp.transform.localRotation = Quaternion.Euler(_heldPropLocalEuler);
                if (_heldPropScale > 0f)
                {
                    _heldProp.transform.localScale = Vector3.one * _heldPropScale;
                }
                _heldProp.SetActive(false);
            }

            LandingPoint = _transform.position;
        }

        private void OnEnable()
        {
            _bodyRadius = GetBodyRadius(_body);
            if (_bodyRadius > 0f) s_bodies.Add(this);
            if (_health != null)
            {
                _health.OnDied += HandleDied;
            }
        }

        private void OnDisable()
        {
            s_bodies.Remove(this);
            if (_body != null) _body.center = _bodyRestCenter;
            if (_health != null)
            {
                _health.OnDied -= HandleDied;
            }
            if (_throwWarning != null) _throwWarning.Hide();
        }

        private void OnDestroy()
        {
            if (_throwWarning != null) Destroy(_throwWarning.gameObject);
        }

        private void HandleDied()
        {
            s_bodies.Remove(this);
            if (_body != null) _body.enabled = false;
            ChangeState(EnemyState.Dead);
            if (_animator != null)
            {
                _animator.enabled = false;
            }
        }

        /// <summary>设置追击目标（玩家）；传 null 回到 Idle。</summary>
        public void SetTarget(Transform target)
        {
            if (_target != target) _hasRockDetour = false;
            _target = target;
            _targetDamageable = target != null ? target.GetComponentInParent<IDamageable>() : null;
            _targetMovement = target != null ? target.GetComponentInParent<MovementController>() : null;
            ChangeState(target != null ? EnemyState.Chasing : EnemyState.Idle);
        }

        private void Update()
        {
            if (Time.deltaTime <= 0f) return;
            switch (_currentState)
            {
                case EnemyState.Chasing:
                    TickChasing();
                    break;
                case EnemyState.Jumping:
                    TickJumping();
                    break;
                case EnemyState.Throwing:
                    TickThrowing();
                    break;
                case EnemyState.Idle:
                case EnemyState.Dead:
                default:
                    break;
            }

            if (_currentState != EnemyState.Dead && (_currentState != EnemyState.Jumping || _damageApplied))
                TickContactDamage();
        }

        private void ChangeState(EnemyState next)
        {
            if (_currentState == next)
            {
                return;
            }
            if (_currentState == EnemyState.Throwing && !_throwFired)
            {
                if (_heldProp != null) _heldProp.SetActive(false);
                if (_throwWarning != null) _throwWarning.Hide();
            }
            _currentState = next;
            _stateTime = 0f;
        }

        private void TickChasing()
        {
            if (_config == null || _target == null)
            {
                ChangeState(EnemyState.Idle);
                return;
            }

            Vector3 toTarget = _target.position - _transform.position;
            toTarget.y = 0f;
            float distance = toTarget.magnitude;
            bool approaching = false;

            if (distance > 0.01f)
            {
                Vector3 direction = toTarget / distance;
                // 追击位移：A 停在接触半径内侧，既不与玩家模型重叠又能持续触发接触伤害；
                // B/C 保持配置的停止距离原地准备。
                float stopDistance = _enemyType == EnemyType.A
                    ? 0f
                    : _config.ChaseStopDistance;
                Collider blockingRock = null;
                bool directBlocked = _targetMovement != null && _targetMovement.TryGetBlockingRock(
                    _transform.position, _target.position, _config.RockProbeRadius, _config.RockProbeHeight, out blockingRock);
                if (distance > stopDistance || directBlocked)
                {
                    if (directBlocked && !_hasRockDetour)
                        _hasRockDetour = TryChooseRockDetour(blockingRock, _target.position, out _rockDetourPoint);
                    Vector3 destination = _hasRockDetour ? _rockDetourPoint : _target.position;
                    Vector3 toDestination = destination - _transform.position;
                    toDestination.y = 0f;
                    float destinationDistance = toDestination.magnitude;
                    if (_hasRockDetour && destinationDistance <= _config.RockDetourArrival)
                    {
                        _hasRockDetour = false;
                    }
                    else if ((!directBlocked || _hasRockDetour) && destinationDistance > 0.0001f)
                    {
                        direction = toDestination / destinationDistance;
                        float allowedDistance = _hasRockDetour ? destinationDistance : Mathf.Max(0f, distance - stopDistance);
                        float step = Mathf.Min(_config.ChaseSpeed * Time.deltaTime, allowedDistance);
                        if (TryMoveThroughCrowd(direction, step, out Vector3 nextPosition))
                        {
                            direction = (nextPosition - _transform.position).normalized;
                            _transform.position = nextPosition;
                            approaching = true;
                        }
                        else if (_hasRockDetour)
                        {
                            _hasRockDetour = false;
                        }
                    }
                }
                var targetRotation = Quaternion.LookRotation(direction);
                _transform.rotation = Quaternion.Slerp(_transform.rotation, targetRotation, _config.TurnSpeed * Time.deltaTime);
            }

            // 追击动画：移动播 Move、原地待机播 Idle（未配置状态名时对 A/B 小怪无影响）
            PlayLocoState(approaching ? _moveStateName : _idleStateName);

            switch (_enemyType)
            {
                case EnemyType.B:
                    _jumpTimer += Time.deltaTime;
                    if (_jumpTimer >= _config.JumpInterval)
                    {
                        BeginJump();
                    }
                    break;
                case EnemyType.C:
                    _throwTimer += Time.deltaTime;
                    if (_throwTimer >= _config.ThrowInterval)
                    {
                        BeginThrow();
                    }
                    break;
                default:
                    break; // Boss 行为在后续任务实现
            }

            // 没有 Move 动画的敌人（小怪 B）用程序化起伏表现跑动
            _runBobDesired = approaching
                && _enemyType == EnemyType.B
                && string.IsNullOrEmpty(_moveStateName)
                && _currentState == EnemyState.Chasing;
        }

        private bool TryMoveThroughCrowd(Vector3 direction, float distance, out Vector3 next)
        {
            if (TryCrowdStep(direction, distance, out next, out Vector3 normal)) return true;
            if (normal == Vector3.zero) return false;
            Vector3 tangent = Vector3.Cross(Vector3.up, normal);
            if (Vector3.Dot(tangent, direction) < -0.001f) tangent = -tangent;
            return TryCrowdStep(tangent, distance, out next, out _) ||
                TryCrowdStep(-tangent, distance, out next, out _);
        }

        private bool TryCrowdStep(Vector3 direction, float distance, out Vector3 next, out Vector3 obstacleNormal)
        {
            Vector3 origin = _transform.position;
            float step = ClipBodyStep(gameObject.scene, origin, direction, distance, _bodyRadius, this, out obstacleNormal);
            if (_bodyRadius > 0f && _targetMovement != null && _targetMovement.BlocksEnemyBodies)
                step = MovementController.LimitAtBody(origin, direction, _targetMovement.transform.position,
                    _bodyRadius + _targetMovement.BodyRadius, step, false, ref obstacleNormal);
            next = origin + direction * step;
            return step > 0.0001f && (_targetMovement == null ||
                !_targetMovement.IsRockBlockedForAgent(origin, next, _config.RockProbeRadius, _config.RockProbeHeight));
        }

        /// <summary>选取最近阻挡石头包围盒外侧可到达的绕行角点。</summary>
        private bool TryChooseRockDetour(Collider rock, Vector3 target, out Vector3 waypoint)
        {
            waypoint = _transform.position;
            if (rock == null || _targetMovement == null) return false;
            Bounds bounds = rock.bounds;
            float margin = _config.RockProbeRadius + _config.RockDetourClearance;
            float bestScore = float.PositiveInfinity;
            bool found = false;
            for (int i = 0; i < 4; i++)
            {
                Vector3 candidate = new Vector3(
                    (i & 1) == 0 ? bounds.min.x - margin : bounds.max.x + margin,
                    _transform.position.y,
                    (i & 2) == 0 ? bounds.min.z - margin : bounds.max.z + margin);
                if ((candidate - _transform.position).sqrMagnitude <= _config.RockDetourArrival * _config.RockDetourArrival * 4f) continue;
                if (_targetMovement.IsRockBlockedForAgent(_transform.position, candidate, _config.RockProbeRadius, _config.RockProbeHeight)) continue;
                float score = Vector3.Distance(_transform.position, candidate) + Vector3.Distance(candidate, target);
                if (_targetMovement.IsRockBlockedForAgent(candidate, target, _config.RockProbeRadius, _config.RockProbeHeight))
                    score += bounds.size.x + bounds.size.z;
                if (score < bestScore)
                {
                    bestScore = score;
                    waypoint = candidate;
                    found = true;
                }
            }
            return found;
        }

        /// <summary>
        /// 程序化跑动：在 Animator 求值之后覆盖模型根的局部姿态。
        /// 只在没有 Move 动画时启用；进入跳跃/投掷/死亡时恢复基准姿态并停用。
        /// </summary>
        private void LateUpdate()
        {
            if (_currentState == EnemyState.Jumping && _jumpMotionBone != null && _config != null)
            {
                Vector3 animatedPosition = _jumpMotionBone.position;
                Vector3 displacement = animatedPosition - _jumpBoneStart;
                float progress = Mathf.Clamp01(Vector3.Dot(displacement, _jumpForward) / Mathf.Max(0.001f, _config.JumpDistance));
                Vector3 correctedPosition = _jumpBoneStart + (LandingPoint - _jumpStartPosition) * progress;
                correctedPosition.y = animatedPosition.y;
                _jumpMotionBone.position = correctedPosition;
            }

            if (!_proceduralRunBob || _visualRoot == null)
            {
                return;
            }

            if (_runBobDesired)
            {
                _runBobPhase += Time.deltaTime * _runBobFrequency;
                float bob = Mathf.Abs(Mathf.Sin(_runBobPhase)) * _runBobHeight;
                float sway = Mathf.Sin(_runBobPhase) * _runBobSwayDegrees;
                _visualRoot.localPosition = _visualBaseLocalPosition + Vector3.up * bob;
                _visualRoot.localRotation = _visualBaseLocalRotation
                    * Quaternion.Euler(_runBobLeanDegrees, 0f, sway);
                _runBobActive = true;
                return;
            }

            if (_runBobActive)
            {
                _visualRoot.localPosition = _visualBaseLocalPosition;
                _visualRoot.localRotation = _visualBaseLocalRotation;
                _runBobActive = false;
                _runBobPhase = 0f;
            }
        }

        private void TickContactDamage()
        {
            if (_config == null || _bodyRadius <= 0f || _targetMovement == null ||
                !_targetMovement.BlocksEnemyBodies || _targetDamageable == null || _targetDamageable.IsDead ||
                !_targetMovement.TouchesEnemyBody(ContactCenter, _bodyRadius)) return;

            var playerHealth = _targetDamageable as PlayerHealth;
            float hpBefore = playerHealth != null ? playerHealth.CurrentHP : 0f;
            _targetDamageable.TakeDamage(_config.ContactDamage, gameObject);
            if (playerHealth == null || playerHealth.CurrentHP >= hpBefore || _targetMovement == null) return;
            OnContactHit?.Invoke();
            Vector3 away = _target.position - ContactCenter;
            away.y = 0f;
            if (away.sqrMagnitude < 0.0001f) away = _transform.forward;
            _targetMovement.ApplyKnockback(away, _config.ContactLaunchDistance, _config.ContactLaunchDuration, _config.ContactLaunchHeight);
        }

        private void BeginThrow()
        {
            _throwTimer = 0f;
            _throwFired = false;
            _throwImpactTime = 0f;
            _activeLocoState = null;
            ChangeState(EnemyState.Throwing);

            // 播投掷动画；椰子不在此刻发射，等挥臂到脱手帧再发（FireProjectile 在 TickThrowing 里）
            if (_animator != null && !string.IsNullOrEmpty(_throwStateName))
            {
                _animator.enabled = true;
                _animator.Play(Animator.StringToHash(_throwStateName), 0, 0f);
            }

            // 起手时把椰子放进手里，跟手一起做完抓握 → 后引 → 甩出
            if (_heldProp != null)
            {
                _heldProp.SetActive(true);
            }
        }

        private void TickThrowing()
        {
            _stateTime += Time.deltaTime;

            if (_target == null)
            {
                ChangeState(EnemyState.Idle);
                return;
            }

            if (!_throwFired && _throwImpactTime <= 0f && _throwWarning != null &&
                _projectilePool != null && _config.ThrowImpactRadius > 0f &&
                _stateTime >= Mathf.Max(0f, _throwReleaseTime - _config.ThrowWarningLeadTime))
            {
                LockThrowImpact();
            }

            // 脱手时刻：动画挥臂到位后才让椰子生成
            if (!_throwFired && _stateTime >= _throwReleaseTime)
            {
                _throwFired = true;
                FireProjectile();
            }

            if (_stateTime >= _throwRecoverTime)
            {
                if (_animator != null && !string.IsNullOrEmpty(_throwRecoverStateName))
                {
                    _animator.Play(Animator.StringToHash(_throwRecoverStateName), 0, 0f);
                }
                _activeLocoState = null;
                ChangeState(EnemyState.Chasing);
            }
        }

        private void LockThrowImpact()
        {
            Vector3 offset = _target.position - _transform.position;
            offset.y = 0f;
            _throwImpactTime = Mathf.Clamp(offset.magnitude / Mathf.Max(0.1f, _config.ProjectileSpeed),
                _config.ThrowMinFlightTime, Mathf.Max(_config.ThrowMinFlightTime, _config.ProjectileMaxFlightTime));
            float warningTime = Mathf.Max(0f, _throwReleaseTime - _stateTime) + _throwImpactTime;
            _throwImpactPoint = _target.position;

            if (_targetMovement != null)
            {
                Vector3 direction = _targetMovement.CurrentTarget - _target.position;
                direction.y = 0f;
                float leadDistance = _targetMovement.CurrentMoveSpeed * warningTime;
                Vector3 predicted = Vector3.MoveTowards(_target.position, _target.position + direction, leadDistance);
                if (!_targetMovement.IsRockBlocked(_target.position, predicted) &&
                    _targetMovement.TryGetGroundPosition(predicted, out Vector3 ground))
                {
                    _throwImpactPoint = ground;
                }
                else if (_targetMovement.TryGetGroundPosition(_target.position, out ground))
                {
                    _throwImpactPoint = ground;
                }
            }

            _throwWarning.ShowAt(_throwImpactPoint, warningTime, _config.ThrowImpactRadius);
        }

        /// <summary>播放追击动画状态（状态名未配置或与当前一致时不动作）。</summary>
        private void PlayLocoState(string stateName)
        {
            if (_animator == null || string.IsNullOrEmpty(stateName) || stateName == _activeLocoState)
            {
                return;
            }

            _activeLocoState = stateName;
            _animator.enabled = true;
            _animator.Play(Animator.StringToHash(stateName), 0, 0f);
        }

        /// <summary>
        /// 小怪 C 向玩家发射一枚弹幕（R-AI-003）；弹幕从对象池取用。
        /// 用标准抛物线解算发射仰角，让椰子以弧线落向目标高度，而不是贴着地面直线飞。
        /// </summary>
        private void FireProjectile()
        {
            if (_config == null || _target == null || _projectilePool == null)
            {
                return;
            }

            Vector3 spawnPosition = _projectileSpawnPoint != null
                ? _projectileSpawnPoint.position
                : _transform.position + Vector3.up * 0.8f + _transform.forward * 0.5f;

            // 手中的椰子脱手：隐藏手里那颗，改由对象池生成飞行弹幕
            if (_heldProp != null)
            {
                _heldProp.SetActive(false);
            }

            if (_throwImpactTime > 0f)
            {
                Vector3 impactOffset = _throwImpactPoint - spawnPosition;
                Vector3 impactVelocity = impactOffset / _throwImpactTime +
                    Vector3.up * (0.5f * _projectilePrefab.Gravity * _throwImpactTime);
                Vector3 impactDirection = impactVelocity.sqrMagnitude > 0.0001f ? impactVelocity.normalized : _transform.forward;
                EnemyProjectile coconut = _projectilePool.Spawn(spawnPosition, Quaternion.LookRotation(impactDirection),
                    impactDirection, _config.ThrowDamage, impactVelocity.magnitude, gameObject);
                coconut.SetAimTarget(_target);
                coconut.SetGroundImpact(_throwImpactPoint, _throwImpactTime, _config.ThrowImpactRadius, _targetDamageable);
                return;
            }

            Vector3 toTarget = _target.position + _projectileAimOffset - spawnPosition;
            float horizontalDistance = new Vector2(toTarget.x, toTarget.z).magnitude;
            if (horizontalDistance < 0.05f)
            {
                return;
            }

            float speed = Mathf.Max(0.1f, _config.ProjectileSpeed);
            float gravity = _projectilePrefab != null ? Mathf.Max(0.01f, _projectilePrefab.Gravity) : 0.01f;
            Vector3 velocity = CalculateArcVelocity(toTarget, gravity, speed, _config.ProjectileArcHeight, _config.ProjectileMaxFlightTime);
            Vector3 direction = velocity.normalized;
            EnemyProjectile projectile = _projectilePool.Spawn(spawnPosition, Quaternion.LookRotation(direction), direction, _config.ThrowDamage, velocity.magnitude, gameObject);
            if (projectile != null)
            {
                // 擦弹判定需要知道瞄准目标（CR-20261109-02）
                projectile.SetAimTarget(_target);
            }
        }

        public static Vector3 CalculateArcVelocity(Vector3 offset, float gravity, float horizontalSpeed, float arcHeight, float maxFlightTime)
        {
            float g = Mathf.Max(0.01f, gravity);
            float heightAboveStart = Mathf.Max(0f, offset.y) + Mathf.Max(0.1f, arcHeight);
            float heightAboveTarget = heightAboveStart - offset.y;
            float arcTime = Mathf.Sqrt(2f * heightAboveStart / g) + Mathf.Sqrt(2f * heightAboveTarget / g);
            Vector3 horizontal = new Vector3(offset.x, 0f, offset.z);
            float travelTime = Mathf.Max(arcTime, Mathf.Min(horizontal.magnitude / Mathf.Max(0.1f, horizontalSpeed), Mathf.Max(arcTime, maxFlightTime)));
            Vector3 velocity = horizontal / travelTime;
            velocity.y = (offset.y + 0.5f * g * travelTime * travelTime) / travelTime;
            return velocity;
        }

        private void BeginJump()
        {
            if (_target == null || _animator == null || _jumpMotionBone == null || _config.JumpDistance <= 0f)
            {
                _jumpTimer = 0f;
                Debug.LogWarning("[EnemyAIController] 跳跃攻击缺少目标、动画或跳跃根骨骼。", this);
                return;
            }
            _jumpTimer = 0f;
            _warnShown = false;
            _damageApplied = false;
            _activeLocoState = null;

            _jumpStartPosition = _transform.position;
            LandingPoint = _target.position;
            if (_targetMovement != null && _targetMovement.IsMoving && Random.value < _config.JumpInterceptChance)
            {
                Vector3 direction = _targetMovement.CurrentTarget - _target.position;
                direction.y = 0f;
                float remaining = direction.magnitude;
                if (remaining > 0.0001f)
                {
                    float predictedTravel = _targetMovement.MoveSpeed * Mathf.Max(0f, _config.LandTime);
                    float interceptDistance = predictedTravel + _config.JumpInterceptDistance;
                    LandingPoint += direction / remaining * Mathf.Min(remaining, interceptDistance);
                }
            }
            LandingPoint = new Vector3(LandingPoint.x, _jumpStartPosition.y, LandingPoint.z);
            if (ClipBodyStep(gameObject.scene, LandingPoint, Vector3.zero, 0f, _bodyRadius, this, out _) <= 0f)
            {
                Vector3 offset = _transform.right * Mathf.Min(_bodyRadius * 2f, _config.JumpRadius);
                bool found = false;
                for (int i = 0; i < 6; i++)
                {
                    Vector3 candidate = LandingPoint + Quaternion.Euler(0f, i * 60f, 0f) * offset;
                    if (!CanLandAt(candidate)) continue;
                    LandingPoint = candidate;
                    found = true;
                    break;
                }
                if (!found) return;
            }
            else if (!CanLandAt(LandingPoint)) return;
            JumpCount++;
            Vector3 forward = LandingPoint - _jumpStartPosition;
            if (forward.sqrMagnitude < 0.0001f)
            {
                forward = _transform.forward;
            }
            forward.Normalize();
            _transform.rotation = Quaternion.LookRotation(forward);
            _jumpForward = forward;

            if (_animator != null)
            {
                _animator.enabled = true;
                _animator.Play(JumpStateHash, 0, 0f);
                _animator.Update(0f);
                _jumpBoneStart = _jumpMotionBone.position;
            }

            ChangeState(EnemyState.Jumping);
        }

        private bool CanLandAt(Vector3 point) =>
            ClipBodyStep(gameObject.scene, point, Vector3.zero, 0f, _bodyRadius, this, out _) > 0f &&
            (_targetMovement == null || (!_targetMovement.IsRockAtPosition(point) &&
                !_targetMovement.IsRockBlockedForAgent(_jumpStartPosition, point, _config.RockProbeRadius, _config.RockProbeHeight)));

        private void TickJumping()
        {
            if (_config == null)
            {
                ChangeState(EnemyState.Idle);
                return;
            }

            _stateTime += Time.deltaTime;

            // 下蹲蓄力时就显示落点，直到落地结算，给玩家完整的躲避时间。
            if (!_warnShown)
            {
                _warnShown = true;
                OnJumpWarning?.Invoke();
                if (_warnFx != null)
                {
                    _warnFx.ShowAt(LandingPoint, _config.LandTime, _config.JumpRadius);
                }
            }

            // 落地瞬间：范围伤害结算
            if (!_damageApplied && _stateTime >= _config.LandTime)
            {
                _damageApplied = true;
                if (_body != null)
                    _body.center = _bodyRestCenter + _transform.InverseTransformVector(LandingPoint - _transform.position);
                OnJumpLanded?.Invoke();
                ApplyLandingDamage();
            }

            // 动作播完：transform 对齐到落点并关闭动画，保证视觉连续
            if (_stateTime >= _config.ClipLength)
            {
                _transform.position = LandingPoint;
                if (_body != null) _body.center = _bodyRestCenter;
                if (_animator != null)
                {
                    _animator.Rebind();
                    _animator.enabled = false;
                }
                _activeLocoState = null;
                ChangeState(_target != null ? EnemyState.Chasing : EnemyState.Idle);
            }
        }

        /// <summary>落地点的水平圆形范围命中当前玩家时，伤害生效后将玩家向外击退。</summary>
        private void ApplyLandingDamage()
        {
            if (_target == null || _targetDamageable == null || _targetDamageable.IsDead) return;
            Vector3 away = _target.position - LandingPoint;
            away.y = 0f;
            if (away.sqrMagnitude > _config.JumpRadius * _config.JumpRadius) return;

            var playerHealth = _targetDamageable as PlayerHealth;
            float hpBefore = playerHealth != null ? playerHealth.CurrentHP : 0f;
            _targetDamageable.TakeDamage(_config.JumpDamage, gameObject);
            if (playerHealth == null || playerHealth.CurrentHP >= hpBefore || _targetMovement == null) return;
            if (away.sqrMagnitude < 0.0001f) away = _jumpForward;
            _targetMovement.ApplyKnockback(away, _config.JumpKnockbackDistance, _config.JumpKnockbackDuration);
        }
    

        private void Start()
        {
            // 支持通过 Inspector 预设目标：启动时若已有目标则直接进入追击
            if (_target != null)
            {
                ChangeState(EnemyState.Chasing);
            }
        }
}
}
