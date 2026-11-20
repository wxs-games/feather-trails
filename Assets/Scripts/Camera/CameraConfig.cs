using UnityEngine;

namespace CasualPrototype.Camera
{
    /// <summary>
    /// 相机参数配置（ScriptableObject）。
    /// 可实例化为多个 .asset 文件，在 Inspector 中修改参数无需重新编译。
    /// </summary>
    [CreateAssetMenu(menuName = "CasualPrototype/CameraConfig", fileName = "CameraConfig")]
    public class CameraConfig : ScriptableObject
    {
        [Header("相机参数")]
        [Tooltip("相机与目标在 Y 轴上的距离（单位）")]
        [SerializeField]
        private float _cameraDistance = 19f;

        [Tooltip("相机向下俯角（度），0 为水平，90 为正上方；有效范围 1–89")]
        [SerializeField, Range(1f, 89f)]
        private float _cameraAngle = 55f;

        [Tooltip("相机绕目标 Y 轴的朝向偏角（度），0 为正后方，180 为正面")]
        [SerializeField, Range(0f, 360f)]
        private float _yaw = 0f;

        [Tooltip("以 60 FPS 为基准的跟随插值系数；0 为不跟随，1 为立即跟随。")]
        [SerializeField, Range(0f, 1f)]
        private float _smoothFactor = 0.1f;

        public float CameraDistance => _cameraDistance;
        public float CameraAngle => Mathf.Clamp(_cameraAngle, 1f, 89f);
        public float CameraYaw => _yaw % 360f;
        public float SmoothFactor => _smoothFactor;
    }
}
