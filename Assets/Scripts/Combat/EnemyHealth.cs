using UnityEngine;

namespace CasualPrototype.Combat
{
    /// <summary>
    /// 敌人生命值（最小实现，对应 Docs/specs/02-Combat T-COM-003 的受伤与死亡部分）。
    /// HP 归零后标记死亡并触发事件，由 EnemyAI 切换到 Dead 状态停止行为。
    /// </summary>
    public sealed class EnemyHealth : MonoBehaviour, IDamageable
    {
        /// <summary>生命值变化事件：参数为（当前 HP, 最大 HP）。</summary>
        public event System.Action<int, int> OnHPChanged;

        /// <summary>死亡事件。</summary>
        public event System.Action OnDied;

        [Header("数值")]
        [Tooltip("最大生命值")]
        [Min(1)]
        [SerializeField]
        private int _maxHP = 10;

        [Header("调试")]
        [Tooltip("受伤时输出日志")]
        [SerializeField]
        private bool _logDamage = true;

        private int _currentHP;
        private bool _notifiedDeath;

        public float CurrentHP => _currentHP;
        public int MaxHP => _maxHP;
        public bool IsDead => _currentHP <= 0;

        private void Awake()
        {
            _currentHP = _maxHP;
        }

        public void TakeDamage(int amount, GameObject instigator)
        {
            if (IsDead || amount <= 0)
            {
                return;
            }

            _currentHP = Mathf.Max(0, _currentHP - amount);

            if (_logDamage)
            {
                Debug.Log("[EnemyHealth] " + name + " 受到 " + amount + " 点伤害，剩余 HP " + _currentHP + "/" + _maxHP);
            }

            OnHPChanged?.Invoke(_currentHP, _maxHP);

            if (IsDead && !_notifiedDeath)
            {
                _notifiedDeath = true;
                OnDied?.Invoke();
            }
        }
    }
}