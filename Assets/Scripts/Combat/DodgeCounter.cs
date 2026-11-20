using UnityEngine;

namespace CasualPrototype.Combat
{
    /// <summary>
    /// 完美闪避（擦弹）反击：订阅 <see cref="CombatEvents.NearMissDetected"/>，
    /// 冷却结束后以玩家为中心生成冲击波，对范围内所有 <see cref="EnemyHealth"/> 造成伤害。
    /// 挂在玩家根节点上。伤害结算只在触发时执行一次，不在热路径。
    /// </summary>
    public sealed class DodgeCounter : MonoBehaviour
    {
        [Header("冲击波")]
        [Tooltip("冲击波半径（米）")]
        [SerializeField] private float _radius = 3f;

        [Tooltip("对每个敌人的伤害")]
        [SerializeField] private int _damage = 3;

        [Tooltip("两次触发的最小间隔（秒）")]
        [SerializeField] private float _cooldown = 1.5f;

        [Header("表现")]
        [Tooltip("冲击波颜色")]
        [SerializeField] private Color _ringColor = new Color(1f, 0.85f, 0.3f, 1f);

        [Tooltip("冲击波持续时间（秒）")]
        [SerializeField] private float _ringDuration = 0.35f;

        [Tooltip("冲击波离地高度（米）")]
        [SerializeField] private float _ringHeight = 0.15f;

        [Header("调试")]
        [SerializeField] private bool _logTrigger = true;

        private float _nextTriggerTime;

        private void OnEnable()
        {
            CombatEvents.NearMissDetected += HandleNearMiss;
        }

        private void OnDisable()
        {
            CombatEvents.NearMissDetected -= HandleNearMiss;
        }

        private void HandleNearMiss(Vector3 position)
        {
            if (Time.time < _nextTriggerTime)
            {
                return;
            }

            _nextTriggerTime = Time.time + _cooldown;

            if (_logTrigger)
            {
                Debug.Log("[DodgeCounter] 完美闪避触发冲击波，擦弹位置 " + position);
            }

            ShockwaveRing.Spawn(transform.position, _radius, _ringColor, _ringDuration, _ringHeight);
            ApplyDamage();
        }

        private void ApplyDamage()
        {
            // 触发频率受冷却限制，这里的查找不会进入每帧热路径
            var enemies = FindObjectsOfType<EnemyHealth>();
            var origin = transform.position;
            float sqrRadius = _radius * _radius;

            for (int i = 0; i < enemies.Length; i++)
            {
                var enemy = enemies[i];
                if (enemy == null || enemy.IsDead)
                {
                    continue;
                }

                if ((enemy.transform.position - origin).sqrMagnitude > sqrRadius)
                {
                    continue;
                }

                enemy.TakeDamage(_damage, gameObject);
            }
        }
    }
}
