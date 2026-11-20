namespace CasualPrototype.EnemyAI
{
    /// <summary>敌人行为状态（对应 Docs/specs/09-EnemyAI design.md）。</summary>
    public enum EnemyState
    {
        /// <summary>无目标待机。</summary>
        Idle = 0,

        /// <summary>追击玩家。</summary>
        Chasing = 1,

        /// <summary>跳跃攻击（小怪 B）：预警 → 起跳 → 落地结算。</summary>
        Jumping = 2,

        /// <summary>远程投掷（小怪 C，待实现 T-AI-005）。</summary>
        Throwing = 3,

        /// <summary>已死亡，停止所有行为。</summary>
        Dead = 4
    }
}