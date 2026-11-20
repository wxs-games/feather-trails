using UnityEngine;

namespace CasualPrototype.Core
{
    /// <summary>
    /// 战斗相关数值配置（ScriptableObject）。
    /// 可实例化为多个 .asset 文件，在 Inspector 中修改数值无需重新编译。
    /// 移动模块使用其中的 moveSpeed / stopDistance / rotationSpeed。
    /// </summary>
    [CreateAssetMenu(menuName = "CasualPrototype/CombatConfig", fileName = "CombatConfig")]
    public class CombatConfig : ScriptableObject
    {
        [Header("移动数值")]
        [Tooltip("主角移动速度（单位/秒）")]
        [SerializeField]
        private float _moveSpeed = 5f;

        [Tooltip("判定到达目标点的距离阈值（单位）")]
        [SerializeField]
        private float _stopDistance = 0.1f;

        [Tooltip("朝移动方向收拢的速率（每秒）；数值越大，转身越快。")]
        [SerializeField]
        private float _rotationSpeed = 10f;

        [Tooltip("从起跑速度到满推目标速度的时间（秒）；松手与减速仍即时响应。")]
        [SerializeField, Min(0f)] private float _joystickStartRamp = 0.075f;

        [Tooltip("跑动中目标方向偏差达到直角时的额外转向倍率。")]
        [SerializeField, Min(1f)] private float _sharpTurnMultiplier = 1.65f;

        [Header("瞬移")]
        [Tooltip("落点被挡住时，沿原方向向近处寻找有效落点的最大距离。")]
        [SerializeField, Min(0f)] private float _teleportLandingRecoveryDistance = 1.25f;

        [Tooltip("瞬移落地后保留位移朝向的时间（秒）。这段时间内仍可移动。")]
        [SerializeField, Min(0f)] private float _teleportFacingHoldSeconds = 0.16f;

        public float MoveSpeed => _moveSpeed;
        public float StopDistance => _stopDistance;
        public float RotationSpeed => _rotationSpeed;
        public float JoystickStartRamp => _joystickStartRamp;
        public float SharpTurnMultiplier => _sharpTurnMultiplier;
        public float TeleportLandingRecoveryDistance => _teleportLandingRecoveryDistance;
        public float TeleportFacingHoldSeconds => _teleportFacingHoldSeconds;
    }
}
