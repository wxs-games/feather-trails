using UnityEngine;

namespace CasualPrototype.UI
{
    /// <summary>主菜单 Logo 浮动与开始按钮轻微呼吸；暂停时仍然播放。</summary>
    public sealed class HomeMenuMotion : MonoBehaviour
    {
        [SerializeField] private RectTransform _logo;
        [SerializeField] private RectTransform _start;
        [SerializeField] private float _logoAmplitude = 4f;
        [SerializeField] private float _buttonScaleAmplitude = 0.025f;
        private Vector2 _logoPosition;

        private void Awake()
        {
            if (_logo != null) _logoPosition = _logo.anchoredPosition;
        }

        private void Update()
        {
            float time = Time.unscaledTime;
            if (_logo != null) _logo.anchoredPosition = _logoPosition + Vector2.up * (_logoAmplitude * Mathf.Sin(time * 1.5f));
            if (_start != null) _start.localScale = Vector3.one * (1f + _buttonScaleAmplitude * Mathf.Sin(time * 2f));
        }
    }
}
