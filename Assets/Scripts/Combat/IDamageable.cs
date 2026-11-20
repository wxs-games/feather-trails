using UnityEngine;

namespace CasualPrototype.Combat
{
    /// <summary>
    /// 可受伤对象接口（对应 Docs/specs/02-Combat T-COM-001）。
    /// 玩家与敌人均实现此接口；攻击方只依赖接口，不依赖具体实现。
    /// </summary>
    public interface IDamageable
    {
        /// <summary>当前生命值。</summary>
        float CurrentHP { get; }

        /// <summary>是否已死亡。</summary>
        bool IsDead { get; }

        /// <summary>
        /// 受到伤害。
        /// </summary>
        /// <param name="amount">伤害点数。</param>
        /// <param name="instigator">伤害来源对象（可为 null）。</param>
        void TakeDamage(int amount, GameObject instigator);
    }
}