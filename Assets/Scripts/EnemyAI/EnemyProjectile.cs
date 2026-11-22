using UnityEngine;
using CasualPrototype.Combat;

namespace CasualPrototype.EnemyAI
{
    /// <summary>
    /// 小怪 C 远程弹幕（Docs/specs/09-EnemyAI R-AI-003 / Docs/specs/02-Combat R-COM-008）。
    /// 抛物线飞行（初速 + 重力，弧线由 EnemyAIController 解算抛射角决定）+ 手动 SphereCast 命中检测
    /// （与本项目 OverlapSphereNonAlloc 同风格：不依赖刚体与碰撞层回调、8m/s 高速也不会穿透、Update 内零 GC）。
    /// 命中 IDamageable 扣 ThrowDamage；命中或超时后交还对象池。
    /// </summary>
    public sealed class EnemyProjectile : MonoBehaviour
    {
        [Header("命中检测（手动 SphereCast，零 GC）")]
        [Tooltip("命中检测球半径（米）")]
        [SerializeField]
        private float _radius = 0.25f;

        [Tooltip("命中层掩码；命中后仍会按 IDamageable 过滤，建议只勾玩家所在层")]
        [SerializeField]
        private LayerMask _hitMask = ~0;

        [Header("飞行弧线")]
        [Tooltip("重力加速度（米/秒²）；0 表示纯直线飞行。EnemyAIController 解算抛射角时会读取此值，两边必须一致")]
        [SerializeField]
        private float _gravity = 12f;

        [Header("生命周期")]
        [Tooltip("最长存活时间（秒）；超时自动回收，避免弹幕飞出场景后泄漏")]
        [SerializeField]
        private float _maxLifetime = 3f;

        [Header("擦弹判定（完美闪避，CR-20261109-02）")]
        [Tooltip("弹幕与瞄准目标距离小于该值且未命中时，判定为擦弹")]
        [SerializeField]
        private float _nearMissRadius = 0.8f;

        [Tooltip("瞄准点的额外高度偏移（目标 Pivot 通常在脚底）")]
        [SerializeField]
        private Vector3 _nearMissTargetOffset = new Vector3(0f, 0.8f, 0f);

        [Header("调试")]
        [Tooltip("命中时输出日志（验证用）")]
        [SerializeField]
        private bool _logHit = true;

        private static readonly RaycastHit[] s_hits = new RaycastHit[4];

        private Transform _transform;
        private Vector3 _velocity;
        private Vector3 _direction;
        private Vector3 _lastWorldPosition;
        private int _damage;
        private float _elapsed;
        private GameObject _owner;
        private bool _active;
        private Transform _aimTarget;
        private bool _nearMissRaised;
        private Vector3 _impactPoint;
        private float _impactTime;
        private float _impactRadius;
        private IDamageable _impactTarget;
        private System.Action<EnemyProjectile> _release;

        /// <summary>是否处于飞行中。</summary>
        public bool IsActive => _active;

        /// <summary>重力加速度（米/秒²）；供发射方解算抛射角时使用。</summary>
        public float Gravity => _gravity;

        private void Awake()
        {
            _transform = transform;
        }

        /// <summary>由对象池注入回收回调（仅需设置一次）。</summary>
        public void SetReleaseCallback(System.Action<EnemyProjectile> release)
        {
            _release = release;
        }

        /// <summary>发射：从当前位置沿 direction 抛出；direction 的竖直分量会被保留，由重力形成弧线。</summary>
        public void Launch(Vector3 direction, int damage, float speed, GameObject owner)
        {
            if (direction.sqrMagnitude < 0.0001f)
            {
                direction = Vector3.forward;
            }

            _direction = direction.normalized;
            _velocity = _direction * Mathf.Max(0.01f, speed);
            _lastWorldPosition = _transform.position;
            _damage = damage;
            _owner = owner;
            _elapsed = 0f;
            _active = true;
            _nearMissRaised = false;
            _aimTarget = null;
            _impactTarget = null;
            _impactTime = 0f;
            _transform.rotation = Quaternion.LookRotation(_direction);
        }

        public void SetGroundImpact(Vector3 point, float flightTime, float radius, IDamageable target)
        {
            _impactPoint = point;
            _impactTime = flightTime;
            _impactRadius = radius;
            _impactTarget = target;
        }

        /// <summary>设置擦弹判定的瞄准目标（通常是玩家）；由发射方在发射后调用。</summary>
        public void SetAimTarget(Transform target)
        {
            _aimTarget = target;
        }

        private void Update()
        {
            if (!_active)
            {
                return;
            }

            float dt = Time.deltaTime;
            if (_impactTime > 0f)
            {
                TickGroundImpact(dt);
                return;
            }

            Vector3 stepVec = _velocity * dt + Vector3.down * (0.5f * _gravity * dt * dt);
            _velocity.y -= _gravity * dt;
            float step = stepVec.magnitude;
            if (step <= 1e-5f)
            {
                return;
            }

            _direction = stepVec / step;
            // 池内弹幕挂在敌人层级下；飞行时沿世界坐标前进，不能跟随敌人的位移。
            Vector3 origin = _lastWorldPosition;

            int count = Physics.SphereCastNonAlloc(origin, _radius, _direction, s_hits, step, _hitMask, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < count; i++)
            {
                RaycastHit hit = s_hits[i];

                // 起点在碰撞体内部时 Unity 会补一条 distance=0、point=zero 的伪命中，跳过以免误判
                if (hit.distance <= 0f && hit.point == Vector3.zero)
                {
                    continue;
                }

                IDamageable damageable = hit.collider.GetComponentInParent<IDamageable>();
                if (damageable == null || damageable.IsDead)
                {
                    continue;
                }

                // 不打到自己（发射者）
                if (_owner != null && hit.collider.transform.root.gameObject == _owner)
                {
                    continue;
                }

                damageable.TakeDamage(_damage, _owner);
                if (_logHit)
                {
                    Debug.Log("[EnemyProjectile] 命中 " + damageable + "，造成 " + _damage + " 点伤害");
                }

                Release();
                return;
            }

            _transform.position = origin + stepVec;
            _lastWorldPosition = _transform.position;
            _transform.rotation = Quaternion.LookRotation(_direction);

            // 擦弹判定：贴近目标但本次未命中 → 通知玩家侧触发完美闪避反击
            if (!_nearMissRaised && _aimTarget != null)
            {
                Vector3 aimPoint = _aimTarget.position + _nearMissTargetOffset;
                if ((_transform.position - aimPoint).sqrMagnitude <= _nearMissRadius * _nearMissRadius)
                {
                    _nearMissRaised = true;
                    CombatEvents.RaiseNearMiss(_transform.position);
                }
            }

            _elapsed += dt;
            if (_elapsed >= _maxLifetime)
            {
                Release();
            }
        }

        private void TickGroundImpact(float deltaTime)
        {
            float stepTime = Mathf.Min(deltaTime, _impactTime - _elapsed);
            _lastWorldPosition += _velocity * stepTime + Vector3.down * (0.5f * _gravity * stepTime * stepTime);
            _velocity.y -= _gravity * stepTime;
            _elapsed += stepTime;
            _transform.position = _lastWorldPosition;
            if (_velocity.sqrMagnitude > 0.0001f)
            {
                _transform.rotation = Quaternion.LookRotation(_velocity);
            }

            if (_elapsed < _impactTime)
            {
                return;
            }

            _transform.position = _impactPoint;
            CombatEvents.RaiseCoconutLanded(_impactPoint);
            if (_aimTarget != null && _aimTarget.gameObject.activeInHierarchy && _impactTarget != null && !_impactTarget.IsDead)
            {
                Vector3 offset = _aimTarget.position - _impactPoint;
                offset.y = 0f;
                if (offset.sqrMagnitude <= _impactRadius * _impactRadius)
                {
                    _impactTarget.TakeDamage(_damage, _owner);
                }
                else if (offset.sqrMagnitude <= (_impactRadius + _nearMissRadius) * (_impactRadius + _nearMissRadius))
                {
                    CombatEvents.RaiseNearMiss(_impactPoint);
                }
            }
            Release();
        }

        private void Release()
        {
            _active = false;
            if (_release != null)
            {
                _release(this);
            }
            else
            {
                gameObject.SetActive(false);
            }
        }
    }
}
