using UnityEngine;

namespace CasualPrototype.EnemyAI
{
    /// <summary>
    /// 敌人 AI 数值配置（ScriptableObject，对应 Docs/specs/09-EnemyAI T-AI-001）。
    /// 跳跃动画时序与位移来自 Buffalo_Jump_Attack_Trial（v09）root 曲线的实测分析。
    /// </summary>
    [CreateAssetMenu(menuName = "CasualPrototype/EnemyAIConfig", fileName = "EnemyAIConfig")]
    public class EnemyAIConfig : ScriptableObject
    {
        [Header("追击")]
        [Tooltip("追击速度（单位/秒）")]
        [SerializeField]
        private float _chaseSpeed = 3.5f;

        [Tooltip("转向速度（度/秒 的插值系数）")]
        [SerializeField]
        private float _turnSpeed = 8f;

        [Tooltip("追击停止距离（米）：与玩家距离小于此值不再靠近，原地准备跳跃")]
        [SerializeField]
        private float _chaseStopDistance = 2f;

        [Tooltip("敌人移动时的石头阻挡检测半径（米）。")]
        [Min(0.01f)] [SerializeField] private float _rockProbeRadius = 0.6f;
        [Tooltip("敌人石头阻挡检测中心离地高度（米）。")]
        [Min(0.01f)] [SerializeField] private float _rockProbeHeight = 0.5f;

        [Tooltip("怪物绕过石头边缘时预留的额外空间（米）。")]
        [Min(0.01f)] [SerializeField] private float _rockDetourClearance = 0.25f;
        [Tooltip("接近绕行点到此距离时转向下一个目标（米）。")]
        [Min(0.01f)] [SerializeField] private float _rockDetourArrival = 0.08f;

        [Header("跳跃攻击（小怪 B，R-AI-002）")]
        [Tooltip("跳跃攻击间隔（秒）；spec 定为 3 秒")]
        [Min(0.5f)]
        [SerializeField]
        private float _jumpInterval = 3f;

        [Tooltip("单次跳跃的水平距离（米）；必须与跳跃动画自带位移一致（v09 实测 2.2），否则视觉位置与逻辑落点不符")]
        [SerializeField]
        private float _jumpDistance = 2.2f;

        [Tooltip("优先跳到玩家前方的概率；玩家未移动时落到当前位置。")]
        [Range(0f, 1f)] [SerializeField] private float _jumpInterceptChance = 0.5f;

        [Tooltip("选择堵路时，除预计落地前玩家移动距离外，额外瞄准的前方距离（米）。")]
        [Min(0f)] [SerializeField] private float _jumpInterceptDistance = 2f;

        [Tooltip("落地范围伤害半径（米）；应与落点预警圈半径一致（LandingWarnFxConfig 默认 1.5）")]
        [SerializeField]
        private float _jumpRadius = 1.5f;

        [Tooltip("落地范围伤害点数")]
        [Min(1)]
        [SerializeField]
        private int _jumpDamage = 2;

        [Tooltip("踩踏命中主角后的击退距离（米）。")]
        [Min(0f)] [SerializeField] private float _jumpKnockbackDistance = 1.2f;
        [Tooltip("踩踏击退持续时间（秒）。")]
        [Min(0.01f)] [SerializeField] private float _jumpKnockbackDuration = 0.2f;

        [Header("接触伤害（小怪 A，R-AI-001）")]
        [Tooltip("接触玩家时造成的伤害点数")]
        [Min(1)]
        [SerializeField]
        private int _contactDamage = 1;

        [Tooltip("接触判定半径（米）：与玩家距离小于此值时视为接触")]
        [SerializeField]
        private float _contactRadius = 0.9f;

        [Tooltip("小怪 A 接触命中时击飞主角的水平距离（米）。")]
        [Min(0f)] [SerializeField] private float _contactLaunchDistance = 1.2f;
        [Tooltip("小怪 A 击飞持续时间（秒）。")]
        [Min(0.01f)] [SerializeField] private float _contactLaunchDuration = 0.45f;
        [Tooltip("小怪 A 击飞主角的最大离地高度（米）。")]
        [Min(0f)] [SerializeField] private float _contactLaunchHeight = 0.6f;

        [Header("远程投掷（小怪 C，R-AI-003 / T-AI-005）")]
        [Tooltip("投掷间隔（秒）")]
        [Min(0.5f)]
        [SerializeField]
        private float _throwInterval = 2f;

        [Tooltip("弹幕命中伤害点数")]
        [Min(1)]
        [SerializeField]
        private int _throwDamage = 1;

        [Tooltip("弹幕飞行速度（米/秒）")]
        [SerializeField]
        private float _projectileSpeed = 8f;

        [Tooltip("椰子飞行最高点高出起点或目标的最小高度（米）。")]
        [Min(0.1f)] [SerializeField] private float _projectileArcHeight = 1.5f;
        [Tooltip("按水平距离计算的最长飞行时间（秒）。")]
        [Min(0.1f)] [SerializeField] private float _projectileMaxFlightTime = 2.5f;

        [Tooltip("椰子落地伤害半径。设为 0 时保留飞行命中模式。")]
        [Min(0f)] [SerializeField] private float _throwImpactRadius;
        [Tooltip("脱手前多少秒锁定落点并显示预警。")]
        [Min(0f)] [SerializeField] private float _throwWarningLeadTime = 0.25f;
        [Tooltip("锁定落点后，椰子的最短飞行时间。")]
        [Min(0.1f)] [SerializeField] private float _throwMinFlightTime = 0.45f;

        [Header("跳跃动画时序（秒，来自 v09 root 位移曲线分析）")]
        [Tooltip("起跳时刻：此时显示落点预警圈")]
        [SerializeField]
        private float _takeoffTime = 0.6f;

        [Tooltip("落地时刻：此时结算范围伤害")]
        [SerializeField]
        private float _landTime = 1.333f;

        [Tooltip("动画总时长")]
        [SerializeField]
        private float _clipLength = 1.6f;

        public float ChaseSpeed => _chaseSpeed;
        public float TurnSpeed => _turnSpeed;
        public float ChaseStopDistance => _chaseStopDistance;
        public float RockProbeRadius => _rockProbeRadius;
        public float RockProbeHeight => _rockProbeHeight;
        public float RockDetourClearance => _rockDetourClearance;
        public float RockDetourArrival => _rockDetourArrival;
        public float JumpInterval => _jumpInterval;
        public float JumpDistance => _jumpDistance;
        public float JumpInterceptChance => _jumpInterceptChance;
        public float JumpInterceptDistance => _jumpInterceptDistance;
        public float JumpRadius => _jumpRadius;
        public int JumpDamage => _jumpDamage;
        public float JumpKnockbackDistance => _jumpKnockbackDistance;
        public float JumpKnockbackDuration => _jumpKnockbackDuration;
        public int ContactDamage => _contactDamage;
        public float ContactRadius => _contactRadius;
        public float ContactLaunchDistance => _contactLaunchDistance;
        public float ContactLaunchDuration => _contactLaunchDuration;
        public float ContactLaunchHeight => _contactLaunchHeight;
        public float ThrowInterval => _throwInterval;
        public int ThrowDamage => _throwDamage;
        public float ProjectileSpeed => _projectileSpeed;
        public float ProjectileArcHeight => _projectileArcHeight;
        public float ProjectileMaxFlightTime => _projectileMaxFlightTime;
        public float ThrowImpactRadius => _throwImpactRadius;
        public float ThrowWarningLeadTime => _throwWarningLeadTime;
        public float ThrowMinFlightTime => _throwMinFlightTime;
        public float TakeoffTime => _takeoffTime;
        public float LandTime => _landTime;
        public float ClipLength => _clipLength;

        /// <summary>滞空时长（起跳 → 落地），即落点预警圈应显示的时长。</summary>
        public float AirTime => Mathf.Max(0.05f, _landTime - _takeoffTime);
    }
}
