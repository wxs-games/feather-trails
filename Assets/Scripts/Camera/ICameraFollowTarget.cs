using UnityEngine;

namespace CasualPrototype.Camera
{
    /// <summary>
    /// 可被相机跟随的目标接口。
    /// 任何对象只要实现此接口并暴露 FollowTransform，即可被 CameraController 跟踪。
    /// 与具体角色类型解耦，不依赖 MovementController 或主角类。
    /// </summary>
    public interface ICameraFollowTarget
    {
        Transform FollowTransform { get; }
    }
}
