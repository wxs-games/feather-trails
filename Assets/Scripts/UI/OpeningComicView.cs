using System;
using System.Collections;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace CasualPrototype.UI
{
    /// <summary>加载结束后播放的点击式漫画；使用已有静态分镜，不依赖视频。</summary>
    public sealed class OpeningComicView : MonoBehaviour
    {
        private static readonly string[] Dialogue =
        {
            "鸭子：走吧，一起去看看地图的另一边！",
            "乌龟：等一下……草丛里是什么？",
            "鸭子：别怕，是一只史莱姆！",
            "乌龟：安全了吗？我的帽子……",
            "鸭子：怪物追来了，快跑！",
            "鸭子：你的帽子在这里……我一定会找到你！"
        };

        private Texture2D[] _panels;
        private Action _finished;
        private Func<float> _playClick;
        private RectTransform _previous;
        private RectTransform _current;
        private RawImage _previousImage;
        private RawImage _currentImage;
        private CanvasGroup _currentGroup;
        private TMP_Text _dialogue;
        private TMP_Text _previousDialogue;
        private float _duration;
        private int _index;
        private bool _transitioning;
        private const float CharactersPerSecond = 20f;
        private float _revealedCharacters;
        private int _dialogueLength;

        private void Update()
        {
            if (_closing || _dialogue == null || _dialogue.maxVisibleCharacters >= _dialogueLength) return;
            // Loading a panel can stall a frame. Keep the first words readable after a stall.
            _revealedCharacters += Mathf.Min(Time.unscaledDeltaTime, 0.1f) * CharactersPerSecond;
            _dialogue.maxVisibleCharacters = Mathf.Min(_dialogueLength, Mathf.FloorToInt(_revealedCharacters));
        }
        private bool _closing;
        private bool _closed;
        private GameObject _ownedEventSystem;

        public static bool TryShow(Transform parent, Texture2D[] panels, TMP_Text fontSource,
            float duration, Func<float> playClick, Action finished)
        {
            if (parent == null || panels == null || panels.Length == 0 || fontSource == null || fontSource.font == null)
                return false;
            for (int i = 0; i < panels.Length; i++)
                if (panels[i] == null) return false;

            var go = new GameObject("OpeningComic", typeof(RectTransform), typeof(OpeningComicView));
            go.transform.SetParent(parent, false);
            var view = go.GetComponent<OpeningComicView>();
            view._panels = panels;
            view._finished = finished;
            view._playClick = playClick;
            view._duration = Mathf.Max(0.01f, duration);
            view.Build(fontSource.font);
            return true;
        }

        private void Build(TMP_FontAsset font)
        {
            Stretch((RectTransform)transform);
            if (EventSystem.current == null)
                _ownedEventSystem = new GameObject("OpeningComicEventSystem", typeof(EventSystem), typeof(StandaloneInputModule));

            var background = gameObject.AddComponent<Image>();
            background.color = new Color(0.12f, 0.17f, 0.10f, 1f);
            var advance = gameObject.AddComponent<Button>();
            advance.transition = Selectable.Transition.None;
            advance.onClick.AddListener(Advance);

            RectTransform safe = MakeRect("SafeArea", transform);
            Stretch(safe);
            safe.gameObject.AddComponent<SafeAreaFitter>();
            RectTransform frame = MakeRect("ComicFrames", safe);
            SetBounds(frame, new Vector2(0.03f, 0.035f), new Vector2(0.97f, 0.985f));
            _previous = MakePanel("PreviousPanel", frame, out _previousImage, out _);
            _current = MakePanel("CurrentPanel", frame, out _currentImage, out _currentGroup);
            _previous.gameObject.SetActive(false);
            _currentImage.texture = _panels[0];
            FitTexture(_currentImage, 0);

            _previousDialogue = MakeDialogue(_previous, font);
            _dialogue = MakeDialogue(_current, font);
            Canvas.ForceUpdateCanvases();
            SetDialogue();

            RectTransform skip = MakeRect("Skip", safe);
            SetBounds(skip, new Vector2(0.75f, 0.925f), new Vector2(0.96f, 0.985f));
            var skipImage = skip.gameObject.AddComponent<Image>();
            skipImage.color = new Color(0.1f, 0.1f, 0.1f, 0.7f);
            var skipButton = skip.gameObject.AddComponent<Button>();
            skipButton.onClick.AddListener(FinishWithClick);
            var skipText = MakeText("Label", skip, font, 30f, TextAlignmentOptions.Center);
            skipText.text = "跳过";
            Stretch(skipText.rectTransform);
        }

        private static TMP_Text MakeDialogue(RectTransform panel, TMP_FontAsset font)
        {
            var box = MakeRect("DialogueBackground", panel);
            SetBounds(box, new Vector2(.06f, .06f), new Vector2(.94f, .25f));
            var background = box.gameObject.AddComponent<Image>();
            background.color = new Color(.19f, .12f, .06f, .9f);
            background.raycastTarget = false;
            var text = MakeText("Dialogue", box, font, 42f, TextAlignmentOptions.MidlineLeft);
            SetBounds(text.rectTransform, new Vector2(.045f, .1f), new Vector2(.955f, .9f));
            return text;
        }

        private void Advance()
        {
            if (_closed || _closing) return;
            if (_dialogue.maxVisibleCharacters < _dialogueLength)
            {
                _dialogue.maxVisibleCharacters = _dialogueLength;
                return;
            }
            if (_transitioning) return;
            if (_index + 1 >= _panels.Length) { FinishWithClick(); return; }
            _playClick?.Invoke();
            _previousImage.texture = _panels[_index];
            _previousDialogue.text = _dialogue.text;
            FitTexture(_previousImage, _index);
            _previous.gameObject.SetActive(true);
            _currentImage.texture = _panels[++_index];
            FitTexture(_currentImage, _index);
            SetDialogue();
            StartCoroutine(AnimateTransition());
        }

        private IEnumerator AnimateTransition()
        {
            _transitioning = true;
            float duration = _index == 4 ? _duration * .65f : _duration;
            float elapsed = 0f;
            _currentGroup.alpha = 0f;
            while (elapsed < duration)
            {
                elapsed += Time.unscaledDeltaTime;
                _currentGroup.alpha = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(elapsed / duration));
                yield return null;
            }
            _previous.gameObject.SetActive(false);
            _currentGroup.alpha = 1f;
            _transitioning = false;
        }

        private void SetDialogue()
        {
            _dialogue.text = _index < Dialogue.Length ? Dialogue[_index] : "";
            _dialogue.ForceMeshUpdate(forceTextReparsing: true);
            _dialogueLength = _dialogue.textInfo.characterCount;
            _revealedCharacters = 0f;
            _dialogue.maxVisibleCharacters = 0;
        }

        private void FinishWithClick()
        {
            if (_closed || _closing) return;
            StartCoroutine(PlayClickAndClose());
        }

        private IEnumerator PlayClickAndClose()
        {
            _closing = true;
            float duration = _playClick?.Invoke() ?? 0f;
            if (duration > 0f) yield return new WaitForSecondsRealtime(duration);
            Close();
        }

        private void Close()
        {
            if (_closed) return;
            _closed = true;
            if (_ownedEventSystem != null) Destroy(_ownedEventSystem);
            gameObject.SetActive(false);
            Destroy(gameObject);
            _finished?.Invoke();
        }

        private static RectTransform MakePanel(string name, Transform parent, out RawImage image, out CanvasGroup group)
        {
            RectTransform panel = MakeRect(name, parent);
            Stretch(panel);
            panel.gameObject.AddComponent<RectMask2D>();
            group = panel.gameObject.AddComponent<CanvasGroup>();
            RectTransform picture = MakeRect("Picture", panel);
            Stretch(picture);
            // The characters sit below the image centre; keep that area in the crop.
            picture.pivot = new Vector2(0.5f, 0.38f);
            image = picture.gameObject.AddComponent<RawImage>();
            image.raycastTarget = false;
            var fitter = picture.gameObject.AddComponent<AspectRatioFitter>();
            // Fill each comic cell; RectMask2D trims the surrounding scenery.
            fitter.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
            return panel;
        }

        private static void FitTexture(RawImage image, int index)
        {
            var tex = image.texture;
            // The chase shot has enemies higher in frame than the other panels.
            image.rectTransform.pivot = new Vector2(0.5f, index == 4 ? 0.45f : 0.38f);
            image.GetComponent<AspectRatioFitter>().aspectRatio = (float)tex.width / tex.height;
        }

        private static TMP_Text MakeText(string name, Transform parent, TMP_FontAsset font, float size, TextAlignmentOptions alignment)
        {
            var rect = MakeRect(name, parent);
            var text = rect.gameObject.AddComponent<TextMeshProUGUI>();
            text.font = font;
            text.fontSize = size;
            text.enableAutoSizing = true;
            text.fontSizeMin = size * 0.65f;
            text.fontSizeMax = size;
            text.color = Color.white;
            text.alignment = alignment;
            text.raycastTarget = false;
            return text;
        }

        private static RectTransform MakeRect(string name, Transform parent)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            return (RectTransform)go.transform;
        }

        private static void Stretch(RectTransform rect) => SetBounds(rect, Vector2.zero, Vector2.one);
        private static void SetBounds(RectTransform rect, Vector2 min, Vector2 max)
        {
            rect.anchorMin = min;
            rect.anchorMax = max;
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;
        }
    }
}
