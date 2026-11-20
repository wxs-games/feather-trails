using UnityEngine;

namespace CasualPrototype.Combat
{
    /// <summary>
    /// 玩家生命值（最小实现，对应 Docs/specs/02-Combat T-COM-004 的受伤与无敌帧部分）。
    /// 受伤后进入无敌时间，期间免疫伤害；HP 归零触发死亡事件。
    /// Update() 内零 GC：仅做计时器减法。
    /// </summary>
    public sealed class PlayerHealth : MonoBehaviour, IDamageable
    {
        /// <summary>生命值变化事件：参数为（当前 HP, 最大 HP）。</summary>
        public event System.Action<int, int> OnHPChanged;

        /// <summary>实际受到伤害事件：参数为本次减少的生命值和伤害来源。</summary>
        public event System.Action<int, GameObject> OnDamaged;

        /// <summary>死亡事件。</summary>
        public event System.Action OnDied;

        [Header("数值")]
        [Tooltip("最大生命值（CR-20261104-01 定为 3）")]
        [Min(1)]
        [SerializeField]
        private int _maxHP = 3;

        [Tooltip("受伤后的无敌时间（秒）")]
        [Min(0f)]
        [SerializeField]
        private float _invincibleDuration = 1f;

        [Header("调试")]
        [Tooltip("受伤时输出日志（验证用）")]
        [SerializeField]
        private bool _logDamage = true;

        private int _currentHP;
        private float _invincibleTimer;

        public float CurrentHP => _currentHP;
        public int MaxHP => _maxHP;
        public bool IsDead => _currentHP <= 0;
        public bool IsInvincible => _invincibleTimer > 0f;

        public void RestoreForLevelTransition(int health)
        {
            _currentHP = Mathf.Clamp(health, 1, _maxHP);
            OnHPChanged?.Invoke(_currentHP, _maxHP);
        }

        private void Awake()
        {
            _currentHP = _maxHP;
        }

        private void Update()
        {
            if (_invincibleTimer > 0f)
            {
                _invincibleTimer -= Time.deltaTime;
            }
        }

        public void TakeDamage(int amount, GameObject instigator)
        {
            if (IsDead || IsInvincible || amount <= 0)
            {
                return;
            }

            int previousHP = _currentHP;
            _currentHP = Mathf.Max(0, _currentHP - amount);
            _invincibleTimer = _invincibleDuration;

            if (_logDamage)
            {
                Debug.Log("[PlayerHealth] 受到 " + amount + " 点伤害，剩余 HP " + _currentHP + "/" + _maxHP +
                          "（来源：" + (instigator != null ? instigator.name : "null") + "）");
            }

            OnHPChanged?.Invoke(_currentHP, _maxHP);
            OnDamaged?.Invoke(previousHP - _currentHP, instigator);

            if (IsDead)
            {
                Debug.Log("[PlayerHealth] 玩家 HP 归零");
                OnDied?.Invoke();
            }
        }
    }
}
