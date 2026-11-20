using UnityEngine;

namespace CasualPrototype.Camera
{
    /// <summary>
    /// 固定俯视跟随相机，挂载在主相机对象上。
    /// LateUpdate 中跟随目标 XZ 平面位置，Y 轴高度固定，不随目标移动而晃动。
    /// 与具体游戏逻辑解耦，仅依赖 ICameraFollowTarget 或直接绑定 Transform。
    /// LateUpdate() 内零 GC：不使用 LINQ、不拼字符串、不频繁实例化对象。
    /// </summary>
    public class CameraController : MonoBehaviour, ICameraController
    {
        [Header("配置")]
        [Tooltip("相机参数配置（ScriptableObject）")]
        [SerializeField]
        private CameraConfig _config;

        [Header("目标")]
        [Tooltip("要跟随的目标 Transform（未指定时尝试查找 ICameraFollowTarget）")]
        [SerializeField]
        private Transform _target;

        private Transform _cameraTransform;
        private Vector3 _offset;

        public Vector3 CurrentOffset => _offset;

        private void Awake()
        {
            _cameraTransform = transform;

            if (_config == null)
            {
                // 回退默认值，避免运行时空引用
                _offset = new Vector3(0f, 19f, -19f / Mathf.Tan(55f * Mathf.Deg2Rad));
            }
            else
            {
                RecalculateOffset();
            }

            // 若未指定目标，尝试在场景中查找实现 ICameraFollowTarget 的对象
            if (_target == null)
            {
                var followTarget = FindObjectOfType<MonoBehaviour>(true) as ICameraFollowTarget;
                if (followTarget != null && followTarget.FollowTransform != null)
                {
                    _target = followTarget.FollowTransform;
                }
            }
        }

        private void LateUpdate()
        {
            if (_target == null)
            {
                return;
            }

            var desiredPosition = _target.position + _offset;

            if (_config != null)
            {
                float blend = 1f - Mathf.Pow(1f - _config.SmoothFactor, Time.deltaTime * 60f);
                _cameraTransform.position = Vector3.Lerp(_cameraTransform.position, desiredPosition, blend);
            }
            else
            {
                _cameraTransform.position = desiredPosition;
            }

            // 始终按配置的俯角与朝向看目标，不随目标旋转
            if (_config != null)
            {
                _cameraTransform.rotation = Quaternion.Euler(_config.CameraAngle, _config.CameraYaw, 0f);
            }
            else
            {
                _cameraTransform.rotation = Quaternion.Euler(55f, 0f, 0f);
            }
        }

        /// <summary>
        /// 根据配置中的距离和角度重新计算相机相对目标的偏移量。
        /// </summary>
        public void RecalculateOffset()
        {
            if (_config == null)
            {
                return;
            }

            var rad = _config.CameraAngle * Mathf.Deg2Rad;
            var vertical = _config.CameraDistance;
            var horizontal = _config.CameraDistance / Mathf.Tan(rad);
            // 先构造"正后方"偏移，再绕 Y 轴旋转到配置的朝向
            var backOffset = new Vector3(0f, vertical, -horizontal);
            _offset = Quaternion.Euler(0f, _config.CameraYaw, 0f) * backOffset;
        }

        /// <summary>
        /// 切换跟随目标。
        /// </summary>
        public void SetTarget(Transform target)
        {
            _target = target;
        }

        /// <summary>
        /// 切换相机配置（运行时更换 CameraConfig SO）。
        /// </summary>
        public void SetConfig(CameraConfig config)
        {
            _config = config;
            RecalculateOffset();
        }

#if UNITY_EDITOR
        private void OnValidate()
        {
            RecalculateOffset();
        }
#endif
    }
}
