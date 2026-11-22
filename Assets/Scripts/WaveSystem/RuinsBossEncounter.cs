using CasualPrototype.Combat;
using CasualPrototype.Core;
using UnityEngine;

namespace CasualPrototype.WaveSystem
{
    public sealed class RuinsBossEncounter : MonoBehaviour
    {
        [SerializeField] private WaveSystemController _waves;
        [SerializeField] private PlayerHealth _player;
        [SerializeField] private GameObject _boss;
        [SerializeField] private LandingWarnFxView _warning;
        [SerializeField] private ParticleSystem _impact;
        [SerializeField] private RuinsBossVfx _effects;
        [SerializeField] private RuinsBossEntranceVideo _entranceVideo;
        [SerializeField, Min(1)] private int _firstWave = 4;
        [SerializeField, Min(0.1f)] private float _entryDistance = 6.2f;
        [SerializeField, Min(0.1f)] private float _minimumEntryDistance = 4.3f;
        [SerializeField, Min(0.1f)] private float _entryFootprintRadius = 1.2f;
        [SerializeField, Min(0.1f)] private float _entryFramingHeight = 1.5f;
        [SerializeField, Min(4f)] private float _domainRadius = 8.5f;
        [SerializeField, Min(0.05f)] private float _entryRetryDelay = 0.25f;
        [Header("攻击")]
        [SerializeField, Min(0.1f)] private float _windup = 0.86f;
        [SerializeField, Min(0.1f)] private float _recovery = 1.35f;
        [SerializeField, Min(0.1f)] private float _radius = 2.55f;
        [SerializeField, Min(0f)] private float _predictionSeconds = 0.52f;
        [SerializeField, Min(0.1f)] private float _laneWindup = 0.8f;
        [SerializeField, Min(0.1f)] private float _laneHalfWidth = 1.85f;
        [SerializeField, Min(0.1f)] private float _ringWindup = 1.15f;
        [SerializeField, Min(0.1f)] private float _ringSafeRadius = 4.4f;
        [SerializeField, Min(1)] private int _damage = 1;

        private const string WindupClipName = "Boss_Windup";
        private const int EntryDirections = 16;
        private const float EntryViewportMargin = 0.18f;
        private static readonly int s_idleState = Animator.StringToHash("Base Layer.Boss_Idle");
        private static readonly int s_windupState = Animator.StringToHash("Base Layer.Boss_Windup");
        private static readonly int s_slamState = Animator.StringToHash("Base Layer.Boss_Slam");
        private readonly Plane[] _frustumPlanes = new Plane[6];
        private readonly Vector3[] _bossFramingCorners = new Vector3[8];

        private bool _active;
        private bool _charging;
        private bool _waitingForEntrance;
        private bool _entrancePlayed;
        private bool _domainActive;
        private Vector3 _domainCenter;
        private float _remaining;
        private Vector3 _strikePoint;
        private RuinsBossStrike _strike;
        private int _nextAttack;
        private Animator _animator;
        private Renderer _bossRenderer;
        private MovementController _movement;
        private UnityEngine.Camera _camera;
        private float _windupClipLength;

        private void Awake()
        {
            _movement = _player.GetComponentInParent<MovementController>();
            _camera = UnityEngine.Camera.main;
            _movement.SetBossBody(_boss.transform, _entryFootprintRadius);
            _bossRenderer = _boss.GetComponentInChildren<Renderer>(true);
            if (_bossRenderer != null)
            {
                Bounds bounds = _bossRenderer.localBounds;
                Quaternion inverseRotation = Quaternion.Inverse(_boss.transform.rotation);
                for (int index = 0; index < _bossFramingCorners.Length; index++)
                {
                    var corner = new Vector3(
                        (index & 1) != 0 ? bounds.max.x : bounds.min.x,
                        (index & 2) != 0 ? bounds.max.y : bounds.min.y,
                        (index & 4) != 0 ? bounds.max.z : bounds.min.z);
                    Vector3 world = _bossRenderer.transform.TransformPoint(corner);
                    _bossFramingCorners[index] = inverseRotation * (world - _boss.transform.position);
                }
            }

            _animator = _boss.GetComponentInChildren<Animator>(true);
            if (_animator == null || _animator.runtimeAnimatorController == null) return;

            foreach (AnimationClip clip in _animator.runtimeAnimatorController.animationClips)
            {
                if (clip.name != WindupClipName) continue;
                _windupClipLength = clip.length;
                break;
            }
        }

        private void OnEnable()
        {
            _boss.SetActive(false);
            _warning.Hide();
            _waves.OnWaveStarted += BeginWave;
            _waves.OnDefeated += End;
            _waves.OnSurvived += End;
        }

        private void OnDisable()
        {
            _waves.OnWaveStarted -= BeginWave;
            _waves.OnDefeated -= End;
            _waves.OnSurvived -= End;
            End();
        }

        private void BeginWave(int wave)
        {
            if (wave == 1)
            {
                if (_active) End();
                _entrancePlayed = false;
            }
            if (_active || wave != _firstWave) return;
            _active = true;
            _waitingForEntrance = !_entrancePlayed && _entranceVideo != null && _entranceVideo.TryPlay();
            _entrancePlayed = true;
            if (!_waitingForEntrance) StartFight();
            else
            {
                _movement.SetJoystickInput(Vector2.zero);
                _movement.Stop();
            }
        }

        private void StartFight()
        {
            _nextAttack = 0;
            _waves.EnterBossDuel();
            _remaining = TryEnterNearPlayer() ? _recovery : _entryRetryDelay;
        }

        private void Update()
        {
            if (!_active || !_waves.IsRunning || _player.IsDead || Time.timeScale <= 0f) return;
            if (_waitingForEntrance)
            {
                if (_entranceVideo.IsActive) return;
                _waitingForEntrance = false;
                StartFight();
                return;
            }
            if (_boss.activeInHierarchy && _movement.BlocksEnemyBodies &&
                _movement.TouchesEnemyBody(_boss.transform.position, _entryFootprintRadius))
            {
                _player.TakeDamage(_damage, _boss);
                if (_player.IsDead) return;
            }
            _remaining -= Time.deltaTime;
            if (_remaining > 0f) return;

            if (!_boss.activeSelf)
            {
                _remaining = TryEnterNearPlayer() ? _recovery : _entryRetryDelay;
                return;
            }

            if (!_charging)
            {
                if (!IsBossInView() && !TryEnterNearPlayer())
                {
                    _remaining = _entryRetryDelay;
                    return;
                }

                BeginAttack();
                return;
            }

            ResolveAttack();
        }

        private void BeginAttack()
        {
            Vector3 playerPosition = _player.transform.position;
            Vector3 facing = playerPosition - _boss.transform.position;
            facing.y = 0f;
            if (facing.sqrMagnitude < 0.001f) facing = _boss.transform.forward;

            bool groundEffects = _effects != null && _effects.UsesGroundEffects;
            int attack = groundEffects ? _nextAttack : 0;
            _nextAttack = (_nextAttack + 1) % 3;
            float duration;
            switch (attack)
            {
                case 1:
                    _strikePoint = playerPosition;
                    _strike = RuinsBossStrike.Lane(_domainCenter, _domainRadius, playerPosition, facing, _laneHalfWidth);
                    duration = _laneWindup;
                    break;
                case 2:
                    _strikePoint = playerPosition;
                    _strike = RuinsBossStrike.OuterRing(_domainCenter, _domainRadius, Mathf.Min(_ringSafeRadius, _domainRadius - 0.5f));
                    duration = _ringWindup;
                    break;
                default:
                    _strikePoint = PredictLanding(playerPosition);
                    _strike = RuinsBossStrike.Circle(_strikePoint, _radius);
                    facing = _strikePoint - _boss.transform.position;
                    facing.y = 0f;
                    duration = _windup;
                    break;
            }

            if (facing.sqrMagnitude > 0.001f) _boss.transform.rotation = Quaternion.LookRotation(facing);
            if (groundEffects) _effects.PlayWindup(_boss.transform.position, _strike, duration, _movement);
            else _warning.ShowAt(_strikePoint, duration, _radius);
            if (_animator != null)
            {
                _animator.speed = _windupClipLength > 0f ? _windupClipLength / duration : 1f;
                _animator.Play(s_windupState, 0, 0f);
            }
            _charging = true;
            _remaining = duration;
        }

        private Vector3 PredictLanding(Vector3 playerPosition)
        {
            if (!_movement.IsMoving) return playerPosition;
            Vector3 travel = _movement.CurrentTarget - playerPosition;
            travel.y = 0f;
            travel = Vector3.ClampMagnitude(travel, _movement.CurrentMoveSpeed * _predictionSeconds);
            for (int step = 4; step > 0; step--)
            {
                Vector3 point = playerPosition + travel * (step * 0.25f);
                Vector3 fromCenter = point - _domainCenter;
                fromCenter.y = 0f;
                if (fromCenter.sqrMagnitude <= _domainRadius * _domainRadius &&
                    _movement.TryGetGroundPosition(point, out Vector3 ground) && !_movement.IsRockAtPosition(ground))
                    return ground;
            }
            return playerPosition;
        }

        private void ResolveAttack()
        {
            _warning.Hide();
            if (_animator != null)
            {
                _animator.speed = 1f;
                _animator.Play(s_slamState, 0, 0f);
            }
            if (_effects != null && _effects.UsesGroundEffects)
            {
                _effects.PlaySlam(_strike, _strikePoint, _movement);
            }
            else
            {
                _impact.transform.position = _strikePoint + Vector3.up * 0.05f;
                _impact.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
                _impact.Play(true);
            }
            if (_strike.Contains(_player.transform.position))
                _player.TakeDamage(_damage, _boss);
            _charging = false;
            _remaining = _recovery;
        }

        private bool TryEnterNearPlayer()
        {
            if (_movement == null) return false;

            Vector3 playerPosition = _player.transform.position;
            Vector3 forward = _movement.IsMoving ? _movement.CurrentTarget - playerPosition : _player.transform.forward;
            forward.y = 0f;
            if (forward.sqrMagnitude < 0.001f) forward = Vector3.forward;
            forward.Normalize();

            float minimumDistance = Mathf.Min(_minimumEntryDistance, _entryDistance);
            return TryEnterAtDistance(playerPosition, forward, _entryDistance, requireFullView: true) ||
                TryEnterAtDistance(playerPosition, forward, minimumDistance, requireFullView: true) ||
                TryEnterAtDistance(playerPosition, forward, minimumDistance, requireFullView: false);
        }

        private bool TryEnterAtDistance(Vector3 playerPosition, Vector3 forward, float distance, bool requireFullView)
        {
            for (int index = 0; index < EntryDirections; index++)
            {
                // Prefer the player's travel direction, then alternate to either side.
                int angleStep = index % 2 == 0 ? -(index / 2) : (index + 1) / 2;
                Vector3 direction = Quaternion.Euler(0f, angleStep * (360f / EntryDirections), 0f) * forward;
                Quaternion facing = Quaternion.LookRotation(-direction);
                if (!_movement.TryGetGroundPosition(playerPosition + direction * distance, out Vector3 landing) ||
                    !IsInDomain(landing) || !FitsInView(landing, facing, requireFullView) || !HasRoomToLand(landing))
                    continue;

                _boss.transform.SetPositionAndRotation(landing, facing);
                if (!_domainActive)
                {
                    _domainActive = true;
                    _domainCenter = (playerPosition + landing) * 0.5f;
                    _movement.SetMovementCircle(_domainCenter, _domainRadius);
                    _effects?.ShowDomain(_domainCenter, _domainRadius, landing, _movement);
                }
                _boss.SetActive(true);
                if (_animator != null)
                {
                    _animator.speed = 1f;
                    _animator.Play(s_idleState, 0, 0f);
                }
                if (_effects != null && _effects.UsesGroundEffects)
                    _effects.PlayArrival(landing, _movement);
                return true;
            }
            return false;
        }

        private bool IsInDomain(Vector3 point)
        {
            if (!_domainActive) return true;
            Vector3 offset = point - _domainCenter;
            offset.y = 0f;
            float usableRadius = _domainRadius - _entryFootprintRadius;
            return offset.sqrMagnitude <= usableRadius * usableRadius;
        }

        private bool FitsInView(Vector3 landing, Quaternion facing, bool requireFullView)
        {
            if (_camera == null) return true;

            if (!IsInViewport(landing + Vector3.up * _entryFramingHeight, EntryViewportMargin)) return false;
            if (!requireFullView || _bossRenderer == null) return true;

            foreach (Vector3 corner in _bossFramingCorners)
            {
                if (!IsInViewport(landing + facing * corner, 0f)) return false;
            }
            return true;
        }

        private bool IsInViewport(Vector3 worldPoint, float margin)
        {
            Vector3 viewport = _camera.WorldToViewportPoint(worldPoint);
            return viewport.z > 0f && viewport.x >= margin && viewport.x <= 1f - margin &&
                viewport.y >= margin && viewport.y <= 1f - margin;
        }

        private bool HasRoomToLand(Vector3 landing)
        {
            if (_movement.IsRockAtPosition(landing)) return false;

            for (int index = 0; index < 8; index++)
            {
                Vector3 edge = Quaternion.Euler(0f, index * 45f, 0f) * Vector3.forward * _entryFootprintRadius;
                if (!_movement.TryGetGroundPosition(landing + edge, out Vector3 ground) || _movement.IsRockAtPosition(ground))
                    return false;
            }
            return true;
        }

        private bool IsBossInView()
        {
            if (_camera == null || _bossRenderer == null) return true;

            GeometryUtility.CalculateFrustumPlanes(_camera, _frustumPlanes);
            return GeometryUtility.TestPlanesAABB(_frustumPlanes, _bossRenderer.bounds);
        }

        private void End()
        {
            _active = false;
            _charging = false;
            _waitingForEntrance = false;
            _entranceVideo?.Cancel(!_waves.IsResolved);
            _domainActive = false;
            _movement?.ClearMovementCircle();
            _warning.Hide();
            _impact.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            _effects?.StopEffects();
            _boss.SetActive(false);
        }
    }
}
