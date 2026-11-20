using System.Linq;
using CasualPrototype.UI;
using CasualPrototype.WaveSystem;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace CasualPrototype.Editor
{
    /// <summary>
    /// 在 Gameplay 场景生成主菜单 / 暂停 / 设置 / 结算的 MenuCanvas 覆盖层，
    /// 并把 Gameplay 的波次改为手动开始（BeginSurvival 由主菜单 Start 按钮触发）。
    /// 菜单复用 HUD 的 ui_hud_* 九宫格精灵；P1-5 面板套件到位后可替换。
    /// </summary>
    public static class GameUiSetup
    {
        private const string SpriteFolder = "Assets/Art/UI/HUD/";
        private const string FontFolder = "Assets/Art/UI/Fonts/";
        private static readonly Color TextDark = new Color(0.16f, 0.16f, 0.16f, 1f);
        private static readonly Color TextMuted = new Color(0.36f, 0.36f, 0.36f, 1f);
        private static readonly Color Primary = new Color(0.66f, 0.82f, 0.30f, 1f);

        [MenuItem("Tools/UI/Create Game Menu Canvas")]
        public static void BuildMenu()
        {
            Debug.Log("[GameUiSetup] " + BuildForActiveScene());
        }

        public static string BuildForActiveScene()
        {
            var scene = SceneManager.GetActiveScene();
            var hud = GameObject.Find("HUD");
            var waveGo = GameObject.Find("WaveSystem");
            if (hud == null || waveGo == null) return "missing HUD/WaveSystem";

            var wave = waveGo.GetComponent<WaveSystemController>();
            var hudView = hud.GetComponent<HudView>();
            var pauseButton = hud.GetComponentsInChildren<Button>(true).FirstOrDefault(b => b.name == "PauseButton");
            if (wave == null || hudView == null || pauseButton == null) return "missing wave/hudView/pauseButton";

            var oldMenu = scene.GetRootGameObjects().FirstOrDefault(r => r.name == "MenuCanvas");
            if (oldMenu != null) Undo.DestroyObjectImmediate(oldMenu);

            var topSprite = LoadSprite("ui_hud_topbar");
            var buttonSprite = LoadSprite("ui_hud_timer_capsule");
            var handleSprite = LoadSprite("ui_hud_pause_button");
            var heavy = LoadFont("ui_font_main_heavy_SDF");
            var regular = LoadFont("ui_font_main_regular_SDF");
            if (topSprite == null || buttonSprite == null || handleSprite == null || heavy == null || regular == null)
            {
                return "missing sprites/fonts";
            }

            EnsureEventSystem();

            var root = new GameObject("MenuCanvas", typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            Undo.RegisterCreatedObjectUndo(root, "Create MenuCanvas");
            var canvas = root.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 100;
            var scaler = root.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1080f, 1920f);
            scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight;
            scaler.matchWidthOrHeight = 0.5f;

            var safe = new GameObject("SafeArea", typeof(RectTransform), typeof(SafeAreaFitter));
            safe.transform.SetParent(root.transform, false);
            Stretch(safe.GetComponent<RectTransform>());

            // 主菜单
            RectTransform mainCard;
            var mainPanel = CreatePanel("MainMenuPanel", safe.transform, topSprite, 900f, 640f, out mainCard);
            CreateText(mainCard, "Title", "生存挑战", heavy, 80f, TextDark, new Vector2(0f, 235f), new Vector2(800f, 100f));
            CreateText(mainCard, "Subtitle", "撑满 60 秒", regular, 36f, TextMuted, new Vector2(0f, 150f), new Vector2(700f, 60f));
            var startButton = CreateButton(mainCard, "StartButton", "开始游戏", heavy, buttonSprite, new Vector2(0f, 50f), new Vector2(420f, 110f), true);
            var mainSettingsButton = CreateButton(mainCard, "SettingsButton", "设置", heavy, buttonSprite, new Vector2(0f, -80f), new Vector2(420f, 110f), false);
            var exitButton = CreateButton(mainCard, "ExitButton", "退出", heavy, buttonSprite, new Vector2(0f, -210f), new Vector2(420f, 110f), false);

            // 暂停
            RectTransform pauseCard;
            var pausePanel = CreatePanel("PausePanel", safe.transform, topSprite, 900f, 520f, out pauseCard);
            CreateText(pauseCard, "Title", "暂停", heavy, 80f, TextDark, new Vector2(0f, 190f), new Vector2(800f, 90f));
            var resumeButton = CreateButton(pauseCard, "ResumeButton", "继续", heavy, buttonSprite, new Vector2(0f, 60f), new Vector2(420f, 105f), true);
            var pauseSettingsButton = CreateButton(pauseCard, "SettingsButton", "设置", heavy, buttonSprite, new Vector2(0f, -70f), new Vector2(420f, 105f), false);
            var pauseMainMenuButton = CreateButton(pauseCard, "MainMenuButton", "主菜单", heavy, buttonSprite, new Vector2(0f, -200f), new Vector2(420f, 105f), false);

            // 设置
            RectTransform settingsCard;
            var settingsPanel = CreatePanel("SettingsPanel", safe.transform, topSprite, 900f, 600f, out settingsCard);
            CreateText(settingsCard, "Title", "设置", heavy, 80f, TextDark, new Vector2(0f, 230f), new Vector2(800f, 90f));
            CreateText(settingsCard, "VolumeLabel", "音量", regular, 40f, TextDark, new Vector2(0f, 150f), new Vector2(700f, 50f));
            var volumeSlider = CreateSlider(settingsCard, handleSprite, new Vector2(0f, 90f), new Vector2(480f, 48f));
            var qualityLabel = CreateText(settingsCard, "QualityLabel", "画质：高", regular, 40f, TextDark, new Vector2(0f, 10f), new Vector2(700f, 50f));
            var qualityButton = CreateButton(settingsCard, "QualityButton", "切换画质", heavy, buttonSprite, new Vector2(0f, -60f), new Vector2(420f, 100f), false);
            var settingsBackButton = CreateButton(settingsCard, "BackButton", "返回", heavy, buttonSprite, new Vector2(0f, -205f), new Vector2(420f, 100f), false);

            // 结算
            RectTransform resultCard;
            var resultPanel = CreatePanel("ResultPanel", safe.transform, topSprite, 900f, 560f, out resultCard);
            var resultTitle = CreateText(resultCard, "Title", "生存成功！", heavy, 72f, TextDark, new Vector2(0f, 210f), new Vector2(800f, 100f));
            var resultDetail = CreateText(resultCard, "Detail", "生存 60.0 秒 · 第 4/4 波", regular, 38f, TextMuted, new Vector2(0f, 120f), new Vector2(800f, 60f));
            var restartButton = CreateButton(resultCard, "RestartButton", "重新开始", heavy, buttonSprite, new Vector2(0f, -10f), new Vector2(420f, 110f), true);
            var resultMainMenuButton = CreateButton(resultCard, "MainMenuButton", "主菜单", heavy, buttonSprite, new Vector2(0f, -150f), new Vector2(420f, 110f), false);

            var controller = root.AddComponent<GameUiController>();
            var so = new SerializedObject(controller);
            SetObject(so, "_waveSystem", wave);
            SetObject(so, "_pauseButton", pauseButton);
            SetObject(so, "_mainMenuPanel", mainPanel);
            SetObject(so, "_pausePanel", pausePanel);
            SetObject(so, "_settingsPanel", settingsPanel);
            SetObject(so, "_resultPanel", resultPanel);
            SetObject(so, "_startButton", startButton);
            SetObject(so, "_mainSettingsButton", mainSettingsButton);
            SetObject(so, "_exitButton", exitButton);
            SetObject(so, "_resumeButton", resumeButton);
            SetObject(so, "_pauseSettingsButton", pauseSettingsButton);
            SetObject(so, "_pauseMainMenuButton", pauseMainMenuButton);
            SetObject(so, "_volumeSlider", volumeSlider);
            SetObject(so, "_qualityButton", qualityButton);
            SetObject(so, "_qualityLabel", qualityLabel);
            SetObject(so, "_settingsBackButton", settingsBackButton);
            SetObject(so, "_resultTitle", resultTitle);
            SetObject(so, "_resultDetail", resultDetail);
            SetObject(so, "_restartButton", restartButton);
            SetObject(so, "_resultMainMenuButton", resultMainMenuButton);
            so.ApplyModifiedPropertiesWithoutUndo();

            var waveSo = new SerializedObject(wave);
            var autoStart = waveSo.FindProperty("_autoStart");
            if (autoStart != null) autoStart.boolValue = false;
            waveSo.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(wave);

            var hudSo = new SerializedObject(hudView);
            var showResult = hudSo.FindProperty("_showResultInHint");
            if (showResult != null) showResult.boolValue = false;
            hudSo.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(hudView);

            mainPanel.SetActive(true);
            pausePanel.SetActive(false);
            settingsPanel.SetActive(false);
            resultPanel.SetActive(false);

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            return "MenuCanvas created: main/pause/settings/result; wave autoStart=false; result hint=false; saved " + scene.path;
        }

        private static Sprite LoadSprite(string name)
        {
            return AssetDatabase.LoadAssetAtPath<Sprite>(SpriteFolder + name + ".png");
        }

        private static TMP_FontAsset LoadFont(string name)
        {
            return AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(FontFolder + name + ".asset");
        }

        private static void EnsureEventSystem()
        {
            if (Object.FindObjectOfType<EventSystem>() != null) return;
            var go = new GameObject("EventSystem", typeof(EventSystem), typeof(StandaloneInputModule));
            Undo.RegisterCreatedObjectUndo(go, "Create EventSystem");
        }

        private static GameObject CreatePanel(string name, Transform parent, Sprite sprite, float width, float height, out RectTransform card)
        {
            var panel = new GameObject(name, typeof(RectTransform));
            panel.transform.SetParent(parent, false);
            Stretch(panel.GetComponent<RectTransform>());

            var dim = new GameObject("Dim", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            dim.transform.SetParent(panel.transform, false);
            Stretch(dim.GetComponent<RectTransform>());
            var dimImage = dim.GetComponent<Image>();
            dimImage.color = new Color(0.03f, 0.05f, 0.07f, 0.74f);
            dimImage.raycastTarget = true;

            var cardGo = new GameObject("Card", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            cardGo.transform.SetParent(panel.transform, false);
            card = cardGo.GetComponent<RectTransform>();
            SetRect(card, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f),
                Vector2.zero, new Vector2(width, height));
            var cardImage = cardGo.GetComponent<Image>();
            cardImage.sprite = sprite;
            cardImage.type = Image.Type.Sliced;
            cardImage.color = Color.white;
            cardImage.raycastTarget = true;

            return panel;
        }

        private static TMP_Text CreateText(RectTransform parent, string name, string text, TMP_FontAsset font, float size,
            Color color, Vector2 pos, Vector2 rectSize)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(CanvasRenderer), typeof(TextMeshProUGUI));
            go.transform.SetParent(parent, false);
            var rt = go.GetComponent<RectTransform>();
            SetRect(rt, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), pos, rectSize);
            var tmp = go.GetComponent<TextMeshProUGUI>();
            tmp.text = text;
            tmp.font = font;
            tmp.fontSize = size;
            tmp.color = color;
            tmp.alignment = TextAlignmentOptions.Center;
            tmp.raycastTarget = false;
            return tmp;
        }

        private static Button CreateButton(RectTransform parent, string name, string label, TMP_FontAsset font,
            Sprite sprite, Vector2 pos, Vector2 rectSize, bool primary)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image), typeof(Button));
            go.transform.SetParent(parent, false);
            var rt = go.GetComponent<RectTransform>();
            SetRect(rt, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), pos, rectSize);

            var image = go.GetComponent<Image>();
            image.sprite = sprite;
            image.type = Image.Type.Sliced;
            image.color = primary ? Primary : Color.white;
            image.raycastTarget = true;

            var button = go.GetComponent<Button>();
            button.targetGraphic = image;
            button.transition = Selectable.Transition.ColorTint;
            var colors = button.colors;
            colors.normalColor = Color.white;
            colors.highlightedColor = new Color(0.95f, 0.95f, 0.95f, 1f);
            colors.pressedColor = new Color(0.82f, 0.82f, 0.82f, 1f);
            colors.selectedColor = Color.white;
            colors.disabledColor = new Color(0.6f, 0.6f, 0.6f, 0.5f);
            button.colors = colors;

            var text = CreateText(rt, "Label", label, font, 44f, TextDark, Vector2.zero, rectSize);
            Stretch(text.rectTransform);
            return button;
        }

        private static Slider CreateSlider(RectTransform parent, Sprite handleSprite, Vector2 pos, Vector2 rectSize)
        {
            var go = new GameObject("VolumeSlider", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image), typeof(Slider));
            go.transform.SetParent(parent, false);
            var rt = go.GetComponent<RectTransform>();
            SetRect(rt, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), pos, rectSize);
            var background = go.GetComponent<Image>();
            background.color = new Color(0.15f, 0.17f, 0.20f, 0.35f);
            background.raycastTarget = true;

            var fillArea = new GameObject("Fill Area", typeof(RectTransform));
            fillArea.transform.SetParent(go.transform, false);
            var fillAreaRt = fillArea.GetComponent<RectTransform>();
            Stretch(fillAreaRt);
            fillAreaRt.offsetMin = new Vector2(4f, 4f);
            fillAreaRt.offsetMax = new Vector2(-4f, -4f);

            var fill = new GameObject("Fill", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            fill.transform.SetParent(fillArea.transform, false);
            var fillRt = fill.GetComponent<RectTransform>();
            Stretch(fillRt);
            var fillImage = fill.GetComponent<Image>();
            fillImage.color = Primary;
            fillImage.raycastTarget = false;

            var handleArea = new GameObject("Handle Slide Area", typeof(RectTransform));
            handleArea.transform.SetParent(go.transform, false);
            var handleAreaRt = handleArea.GetComponent<RectTransform>();
            Stretch(handleAreaRt);
            handleAreaRt.offsetMin = new Vector2(24f, 0f);
            handleAreaRt.offsetMax = new Vector2(-24f, 0f);

            var handle = new GameObject("Handle", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            handle.transform.SetParent(handleArea.transform, false);
            var handleRt = handle.GetComponent<RectTransform>();
            SetRect(handleRt, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(0.5f, 0.5f),
                Vector2.zero, new Vector2(48f, 48f));
            var handleImage = handle.GetComponent<Image>();
            handleImage.sprite = handleSprite;
            handleImage.type = Image.Type.Sliced;
            handleImage.color = Color.white;
            handleImage.raycastTarget = true;

            var slider = go.GetComponent<Slider>();
            slider.fillRect = fillRt;
            slider.handleRect = handleRt;
            slider.targetGraphic = handleImage;
            slider.direction = Slider.Direction.LeftToRight;
            slider.minValue = 0f;
            slider.maxValue = 1f;
            slider.value = 1f;
            slider.transition = Selectable.Transition.None;
            return slider;
        }

        private static void SetObject(SerializedObject so, string name, Object value)
        {
            var property = so.FindProperty(name);
            if (property != null) property.objectReferenceValue = value;
        }

        private static void Stretch(RectTransform rt)
        {
            SetRect(rt, Vector2.zero, Vector2.one, new Vector2(0.5f, 0.5f), Vector2.zero, Vector2.zero);
        }

        private static void SetRect(RectTransform rt, Vector2 anchorMin, Vector2 anchorMax, Vector2 pivot,
            Vector2 anchoredPosition, Vector2 sizeDelta)
        {
            rt.anchorMin = anchorMin;
            rt.anchorMax = anchorMax;
            rt.pivot = pivot;
            rt.anchoredPosition = anchoredPosition;
            rt.sizeDelta = sizeDelta;
            EditorUtility.SetDirty(rt);
        }
    }
}
