using UnityEngine;

namespace CasualPrototype.UI
{
    /// <summary>
    /// 把 RectTransform 贴合到设备安全区（刘海/圆角/手势条）。
    /// 挂在 Canvas 下的全屏容器上，横向占满、纵向扣除安全区。
    /// Update 内零分配：只在安全区或分辨率变化时重算。
    /// </summary>
    [RequireComponent(typeof(RectTransform))]
    public class SafeAreaFitter : MonoBehaviour
    {
        [Header("各边是否扣除安全区")]
        [SerializeField] private bool _applyLeft = true;
        [SerializeField] private bool _applyRight = true;
        [SerializeField] private bool _applyTop = true;
        [SerializeField] private bool _applyBottom = true;

        [Header("额外内边距（像素，基于 1080 宽）")]
        [SerializeField] private Vector4 _padding;

        private RectTransform _rect;
        private Rect _lastSafeArea;
        private Vector2Int _lastScreenSize;
        private Vector4 _lastPadding;

        private void Awake()
        {
            _rect = GetComponent<RectTransform>();
            Apply();
        }

        private void Update()
        {
            if (Screen.safeArea == _lastSafeArea
                && Screen.width == _lastScreenSize.x
                && Screen.height == _lastScreenSize.y
                && _padding == _lastPadding)
            {
                return;
            }

            Apply();
        }

        private void Apply()
        {
            if (_rect == null)
            {
                _rect = GetComponent<RectTransform>();
            }

            _lastSafeArea = Screen.safeArea;
            _lastScreenSize = new Vector2Int(Screen.width, Screen.height);
            _lastPadding = _padding;

            if (Screen.width <= 0 || Screen.height <= 0)
            {
                return;
            }

            var safe = _lastSafeArea;
            var anchorMin = safe.position;
            var anchorMax = safe.position + safe.size;
            anchorMin.x /= Screen.width;
            anchorMin.y /= Screen.height;
            anchorMax.x /= Screen.width;
            anchorMax.y /= Screen.height;

            if (!_applyLeft)
            {
                anchorMin.x = 0f;
            }

            if (!_applyBottom)
            {
                anchorMin.y = 0f;
            }

            if (!_applyRight)
            {
                anchorMax.x = 1f;
            }

            if (!_applyTop)
            {
                anchorMax.y = 1f;
            }

            _rect.anchorMin = anchorMin;
            _rect.anchorMax = anchorMax;

            _rect.offsetMin = new Vector2(_padding.x, _padding.w);
            _rect.offsetMax = new Vector2(-_padding.y, -_padding.z);
        }
    }
}
