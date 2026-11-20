using System.Collections;
using UnityEngine;

namespace CasualPrototype.UI
{
    /// <summary>播放关卡地点标题；显示期间由关卡流程暂停游戏时间。</summary>
    public sealed class LevelIntroView : MonoBehaviour
    {
        [SerializeField] private CanvasGroup _group;
        [SerializeField, Min(0f)] private float _fadeInSeconds = 0.35f;
        [SerializeField, Min(0f)] private float _holdSeconds = 1.5f;
        [SerializeField, Min(0f)] private float _fadeOutSeconds = 0.4f;

        public IEnumerator Play()
        {
            if (_group == null) yield break;
            _group.gameObject.SetActive(true);
            yield return Fade(0f, 1f, _fadeInSeconds);
            yield return new WaitForSecondsRealtime(_holdSeconds);
            yield return Fade(1f, 0f, _fadeOutSeconds);
            _group.gameObject.SetActive(false);
        }

        private IEnumerator Fade(float from, float to, float duration)
        {
            _group.alpha = from;
            float elapsed = 0f;
            while (elapsed < duration)
            {
                elapsed += Time.unscaledDeltaTime;
                _group.alpha = Mathf.Lerp(from, to, Mathf.Clamp01(elapsed / duration));
                yield return null;
            }
            _group.alpha = to;
        }
    }
}
