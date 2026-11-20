using UnityEngine;

namespace CasualPrototype.Core
{
    /// <summary>
    /// 已废弃：相机逻辑已迁移至独立模块 <see cref="CasualPrototype.Camera.CameraController" />。
    /// 本类保留仅为向后兼容，新代码请使用 <c>Assets/Scripts/Camera/</c> 下的实现。
    /// </summary>
    [System.Obsolete("请使用 CasualPrototype.Camera.CameraController（独立相机模块）代替。", false)]
    public class CameraController : MonoBehaviour
    {
        [Header("目标")]
        [Tooltip("要跟随的主角 Transform")]
        [SerializeField]
        private Transform _target;

        [Header("相机参数")]
        [Tooltip("相机与主角在 Y 轴上的距离（单位）")]
        [SerializeField]
        private float _cameraDistance = 19f;

        [Tooltip("相机俯视角度（度），0 为正上方，越大越斜向")]
        [SerializeField]
        private float _cameraAngle = 55f;

        [Tooltip("相机平滑跟随插值系数，0 为瞬间跟随，1 为不跟随")]
        [SerializeField, Range(0f, 1f)]
        private float _smoothFactor = 0.1f;

        private Transform _cameraTransform;
        private Vector3 _offset;

        private void Awake()
        {
            _cameraTransform = transform;
            RecalculateOffset();
        }

        private void LateUpdate()
        {
            if (_target == null)
            {
                return;
            }

            var desiredPosition = _target.position + _offset;
            _cameraTransform.position = Vector3.Lerp(_cameraTransform.position, desiredPosition, _smoothFactor);
            _cameraTransform.rotation = Quaternion.Euler(_cameraAngle, 0f, 0f);
        }

        public void RecalculateOffset()
        {
            var rad = _cameraAngle * Mathf.Deg2Rad;
            var vertical = _cameraDistance;
            var horizontal = _cameraDistance * Mathf.Tan(rad);
            _offset = new Vector3(0f, vertical, -horizontal);
        }

#if UNITY_EDITOR
        private void OnValidate()
        {
            RecalculateOffset();
        }
#endif
    }
}
