using UnityEngine;

namespace CasualPrototype.EnemyAI
{
    /// <summary>
    /// 敌人 AI 对外接口（对应 Docs/specs/09-EnemyAI design.md）。
    /// 波次、战斗等系统只依赖此接口，不关心具体敌人实现。
    /// </summary>
    public interface IEnemyAI
    {
        /// <summary>敌人类型。</summary>
        EnemyType Type { get; }

        /// <summary>当前行为状态。</summary>
        EnemyState CurrentState { get; }

        /// <summary>设置追击目标（玩家）；传 null 回到 Idle。</summary>
        void SetTarget(Transform target);
    }
}