namespace CasualPrototype.EnemyAI
{
    /// <summary>敌人类型（对应 Docs/specs/09-EnemyAI design.md）。</summary>
    public enum EnemyType
    {
        /// <summary>小怪 A：直线追击。</summary>
        A = 0,

        /// <summary>小怪 B：跳跃攻击（水牛）。</summary>
        B = 1,

        /// <summary>小怪 C：远程投掷。</summary>
        C = 2,

        /// <summary>Boss：三阶段。</summary>
        Boss = 3
    }
}