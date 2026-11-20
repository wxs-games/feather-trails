using UnityEngine;

namespace CasualPrototype.Camera
{
    /// <summary>
    /// 相机控制器对外接口。
    /// 允许其他系统（如过场动画、Boss 特写）临时接管相机目标或配置。
    /// </summary>
    public interface ICameraController
    {
        /// <summary>
        /// 切换跟随目标。
        /// </summary>
        void SetTarget(Transform target);

        /// <summary>
        /// 切换相机配置（运行时更换 CameraConfig SO）。
        /// </summary>
        void SetConfig(CameraConfig config);

        /// <summary>
        /// 当前相机相对目标的偏移量。
        /// </summary>
        Vector3 CurrentOffset { get; }
    }
}
