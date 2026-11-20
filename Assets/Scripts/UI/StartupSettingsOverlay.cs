using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace CasualPrototype.UI
{
    /// <summary>启动、登录和开场漫画期间可用的设置。</summary>
    public sealed class StartupSettingsOverlay : MonoBehaviour
    {
        private GameObject _panel;
        private TMP_Text _qualityText;
        public bool IsOpen => _panel != null && _panel.activeSelf;

        public static StartupSettingsOverlay Create(Transform parent, TMP_Text fontSource, Sprite settingsIcon, Texture2D joystickIconAtlas)
        {
            if (parent == null || fontSource == null || fontSource.font == null) return null;
            var root = new GameObject("StartupSettings", typeof(RectTransform), typeof(StartupSettingsOverlay));
            root.transform.SetParent(parent, false);
            var view = root.GetComponent<StartupSettingsOverlay>();
            view.Build(fontSource.font, settingsIcon, joystickIconAtlas);
            return view;
        }

        private void Build(TMP_FontAsset font, Sprite settingsIcon, Texture2D joystickIconAtlas)
        {
            Bounds((RectTransform)transform, Vector2.zero, Vector2.one);
            if (EventSystem.current == null)
            {
                var events = new GameObject("StartupEventSystem", typeof(EventSystem), typeof(StandaloneInputModule));
                events.transform.SetParent(transform, false);
            }
            var safe = Rect("SafeArea", transform, Vector2.zero, Vector2.one);
            safe.gameObject.AddComponent<SafeAreaFitter>();
            var settings = Rect("Settings", safe, new Vector2(.03f, .91f), new Vector2(.20f, .975f));
            var icon = settings.gameObject.AddComponent<Image>();
            icon.sprite = settingsIcon;
            icon.preserveAspect = true;
            settings.gameObject.AddComponent<Button>().onClick.AddListener(Open);
            var overlay = Rect("Panel", safe, Vector2.zero, Vector2.one);
            overlay.gameObject.AddComponent<Image>().color = new Color(.1f, .15f, .08f, .72f);
            _panel = overlay.gameObject;
            var card = Rect("Card", overlay, new Vector2(.07f, .29f), new Vector2(.93f, .72f));
            card.gameObject.AddComponent<Image>().color = new Color(1f, .96f, .84f, 1f);
            Label("Title", card, font, "设置", new Vector2(.05f, .81f), new Vector2(.95f, .97f));
            Label("Volume", card, font, "音量", new Vector2(.05f, .68f), new Vector2(.95f, .79f));
            Button("VolumeDown", card, font, "音量 −", new Vector2(.08f, .53f), new Vector2(.47f, .67f), () => SetVolume(-.1f));
            Button("VolumeUp", card, font, "音量 +", new Vector2(.53f, .53f), new Vector2(.92f, .67f), () => SetVolume(.1f));
            _qualityText = Label("Quality", card, font, "", new Vector2(.08f, .42f), new Vector2(.92f, .52f));
            Button("QualityButton", card, font, "切换画质", new Vector2(.08f, .27f), new Vector2(.92f, .40f), ChangeQuality);
            Button("Exit", card, font, "退出游戏", new Vector2(.08f, .11f), new Vector2(.47f, .24f), Exit);
            Button("Back", card, font, "返回", new Vector2(.53f, .11f), new Vector2(.92f, .24f), () => _panel.SetActive(false));
            JoystickLayoutSettings.AddEntry(overlay, font, new Vector2(.23f, .74f), new Vector2(.77f, .80f), joystickIconAtlas);
            _panel.SetActive(false);
            int quality = PlayerPrefs.GetInt("ui_quality", QualitySettings.GetQualityLevel());
            if (quality >= 0 && quality < QualitySettings.names.Length) QualitySettings.SetQualityLevel(quality, true);
            AudioListener.volume = PlayerPrefs.GetFloat("ui_volume", AudioListener.volume);
            UpdateQuality();
        }

        private void LateUpdate() { transform.SetAsLastSibling(); }
        private void Open() { _panel.SetActive(true); UpdateQuality(); }
        private void SetVolume(float delta) { AudioListener.volume = Mathf.Clamp01(AudioListener.volume + delta); PlayerPrefs.SetFloat("ui_volume", AudioListener.volume); PlayerPrefs.Save(); }
        private void ChangeQuality() { int count = QualitySettings.names.Length; if (count == 0) return; int next = (QualitySettings.GetQualityLevel() + 1) % count; QualitySettings.SetQualityLevel(next, true); PlayerPrefs.SetInt("ui_quality", next); PlayerPrefs.Save(); UpdateQuality(); }
        private void UpdateQuality() { if (_qualityText != null) _qualityText.text = "画质：" + QualitySettings.names[QualitySettings.GetQualityLevel()]; }
        private void Exit() { PlayerPrefs.Save();
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
        internal static RectTransform Rect(string name, Transform parent, Vector2 min, Vector2 max) { var go = new GameObject(name, typeof(RectTransform)); go.transform.SetParent(parent, false); var rect = (RectTransform)go.transform; Bounds(rect, min, max); return rect; }
        private static void Bounds(RectTransform rect, Vector2 min, Vector2 max) { rect.anchorMin = min; rect.anchorMax = max; rect.offsetMin = Vector2.zero; rect.offsetMax = Vector2.zero; }
        internal static TMP_Text Label(string name, Transform parent, TMP_FontAsset font, string value, Vector2 min, Vector2 max) { var rect = Rect(name, parent, min, max); var t = rect.gameObject.AddComponent<TextMeshProUGUI>(); t.font = font; t.text = value; t.fontSize = 42; t.enableAutoSizing = true; t.fontSizeMin = 20; t.fontSizeMax = 48; t.alignment = TextAlignmentOptions.Center; t.color = new Color(.28f, .15f, .06f); t.raycastTarget = false; return t; }
        internal static void Button(string name, Transform parent, TMP_FontAsset font, string value, Vector2 min, Vector2 max, UnityEngine.Events.UnityAction action) { var rect = Rect(name, parent, min, max); rect.gameObject.AddComponent<Image>().color = new Color(1f, .69f, .18f); rect.gameObject.AddComponent<Button>().onClick.AddListener(action); Label("Label", rect, font, value, Vector2.zero, Vector2.one); }
    }
}
