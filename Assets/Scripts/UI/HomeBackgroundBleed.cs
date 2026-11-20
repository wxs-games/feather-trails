using UnityEngine;

namespace CasualPrototype.UI
{
    /// <summary>主界面画面覆盖安全区外，交互控件仍留在安全区内。</summary>
    [RequireComponent(typeof(RectTransform))]
    public sealed class HomeBackgroundBleed : MonoBehaviour
    {
        [SerializeField] private RectTransform _background;
        private RectTransform _root;
        private Rect _lastSafeArea;
        private Vector2Int _lastScreenSize;

        private void Awake() { _root = (RectTransform)transform; Apply(); }
        private void OnEnable() { if (_root == null) _root = (RectTransform)transform; Apply(); }
        private void Update()
        {
            if (_lastSafeArea != Screen.safeArea || _lastScreenSize.x != Screen.width || _lastScreenSize.y != Screen.height) Apply();
        }
        private void Apply()
        {
            if (_background == null || _root == null || Screen.width <= 0 || Screen.height <= 0) return;
            var safeArea = Screen.safeArea;
            var rect = _root.rect;
            if (rect.width <= 0f || rect.height <= 0f || safeArea.width <= 0f || safeArea.height <= 0f) return;
            _lastSafeArea = safeArea;
            _lastScreenSize = new Vector2Int(Screen.width, Screen.height);
            _background.anchorMin = Vector2.zero;
            _background.anchorMax = Vector2.one;
            _background.offsetMin = new Vector2(-_lastSafeArea.xMin * rect.width / _lastSafeArea.width, -_lastSafeArea.yMin * rect.height / _lastSafeArea.height);
            _background.offsetMax = new Vector2((Screen.width - _lastSafeArea.xMax) * rect.width / _lastSafeArea.width, (Screen.height - _lastSafeArea.yMax) * rect.height / _lastSafeArea.height);
        }
    }
}
