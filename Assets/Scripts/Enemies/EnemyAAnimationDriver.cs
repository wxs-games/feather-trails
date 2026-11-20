using CasualPrototype.Combat;
using UnityEngine;

namespace CasualPrototype.Enemies
{
    /// <summary>
    /// 小怪 A 的 Animator 驱动：按位移速度切换 Idle/Move，受伤与死亡用 Trigger。
    /// 只读位移与生命值事件，不改变 AI 行为；Update 内零分配。
    /// </summary>
    public sealed class EnemyAAnimationDriver : MonoBehaviour
    {
        [Header("引用")]
        [Tooltip("Animator；留空则自动取子对象上的")]
        [SerializeField]
        private Animator _animator;

        [Tooltip("敌人生命值；留空则取本对象上的")]
        [SerializeField]
        private EnemyHealth _health;

        [Header("参数")]
        [Tooltip("判定为移动的最小速度（米/秒）")]
        [Min(0f)]
        [SerializeField]
        private float _moveSpeedThreshold = 0.15f;

        private static readonly int SpeedHash = Animator.StringToHash("Speed");
        private static readonly int HurtHash = Animator.StringToHash("Hurt");
        private static readonly int DieHash = Animator.StringToHash("Die");

        private Vector3 _lastPosition;
        private bool _isDead;

        private void Awake()
        {
            if (_animator == null)
            {
                _animator = GetComponentInChildren<Animator>(true);
            }

            if (_health == null)
            {
                _health = GetComponent<EnemyHealth>();
            }

            _lastPosition = transform.position;
        }

        private void OnEnable()
        {
            if (_health != null)
            {
                _health.OnHPChanged += HandleHPChanged;
                _health.OnDied += HandleDied;
            }
        }

        private void OnDisable()
        {
            if (_health != null)
            {
                _health.OnHPChanged -= HandleHPChanged;
                _health.OnDied -= HandleDied;
            }
        }

        private void Update()
        {
            if (_animator == null)
            {
                return;
            }

            Vector3 delta = transform.position - _lastPosition;
            _lastPosition = transform.position;

            float speed = delta.magnitude / Mathf.Max(Time.deltaTime, 0.0001f);
            _animator.SetFloat(SpeedHash, speed > _moveSpeedThreshold ? speed : 0f);
        }

        private void HandleHPChanged(int current, int max)
        {
            if (_animator != null && !_isDead)
            {
                _animator.SetTrigger(HurtHash);
            }
        }

        private void HandleDied()
        {
            _isDead = true;

            if (_animator != null)
            {
                _animator.SetTrigger(DieHash);
            }
        }
    }
}
