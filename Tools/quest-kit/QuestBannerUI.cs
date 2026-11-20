// ============================================================================
// 【模板 · 可选 UI】任务预告横幅：接取 / 完成 / 交付时在屏幕左上角弹出提示。
// 复制到 <工程根>/Assets/Scripts/Quest/ 后由 Unity 编译，挂到常驻根对象即可。
// 不依赖任何工程类型；UI 结构在运行时动态生成，无需预制体。
// ============================================================================
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace GameFramework
{
    /// <summary>
    /// 订阅 QuestManager.OnQuestChanged，按状态变化弹横幅。
    ///
    /// 两个关键设计：
    /// 1) 动画用 **unscaled 时间** 驱动——接任务发生在对话中（timeScale=0），横幅照样能播完。
    /// 2) 每条任务记「上次见到的状态」，避免启动瞬间把历史状态全部弹一遍。
    /// </summary>
    public class QuestBannerUI : MonoBehaviour
    {
        private const float FadeIn = 0.2f;
        private const float HoldTime = 2.2f;
        private const float FadeOut = 0.4f;

        [Tooltip("横幅锚点。默认左上角（顶部中央常被背包占、右上常被金币占）")]
        public Vector2 anchoredPosition = new Vector2(24f, -12f);
        public Vector2 size = new Vector2(660f, 92f);

        private readonly Dictionary<string, QuestState> _lastSeen = new Dictionary<string, QuestState>();
        private readonly Queue<(string title, string banner, Color color)> _queue =
            new Queue<(string, string, Color)>();

        private CanvasGroup _cg;
        private Text _titleText;
        private Text _bannerText;
        private Image _bg;

        private float _state;   // 0=淡入 1=停留 2=淡出 3=空闲
        private float _timer;

        void Start()
        {
            BuildUI();
            if (QuestManager.Instance != null)
            {
                foreach (var q in QuestManager.Instance.quests)
                {
                    if (q != null && !_lastSeen.ContainsKey(q.questId))
                        _lastSeen[q.questId] = QuestManager.Instance.GetState(q.questId);
                }
            }
            SetAlpha(0f);
        }

        void OnEnable() => QuestManager.OnQuestChanged += HandleQuestChanged;
        void OnDisable() => QuestManager.OnQuestChanged -= HandleQuestChanged;

        void Update()
        {
            if (_state >= 3)
            {
                if (_queue.Count > 0) { _state = 0; _timer = 0f; PlayNext(); }
                return;
            }

            _timer += Time.unscaledDeltaTime;
            switch (_state)
            {
                case 0:
                    SetAlpha(Mathf.Clamp01(_timer / FadeIn));
                    if (_timer >= FadeIn) { _state = 1; _timer = 0f; }
                    break;
                case 1:
                    if (_timer >= HoldTime) { _state = 2; _timer = 0f; }
                    break;
                case 2:
                    SetAlpha(1f - Mathf.Clamp01(_timer / FadeOut));
                    if (_timer >= FadeOut)
                    {
                        _state = 3;
                        SetAlpha(0f);
                        _titleText.text = "";
                        _bannerText.text = "";
                    }
                    break;
            }
        }

        private void HandleQuestChanged(QuestSO quest)
        {
            if (quest == null || QuestManager.Instance == null) return;

            _lastSeen.TryGetValue(quest.questId, out var prev);
            QuestState cur = QuestManager.Instance.GetState(quest.questId);
            _lastSeen[quest.questId] = cur;
            if (cur == prev) return;

            switch (cur)
            {
                case QuestState.InProgress:
                    _queue.Enqueue(("新任务", quest.title, new Color(0.55f, 0.85f, 1f)));
                    break;
                case QuestState.Completed:
                    _queue.Enqueue(("任务完成", quest.title, new Color(1f, 0.85f, 0.3f)));
                    break;
                case QuestState.Delivered:
                    string reward = "";
                    if (quest.rewardGold > 0) reward += $"  金币 +{quest.rewardGold}";
                    if (quest.rewardExp > 0) reward += $"  经验 +{quest.rewardExp}";
                    _queue.Enqueue(("任务交付", quest.title + reward, new Color(0.55f, 1f, 0.65f)));
                    break;
            }
        }

        private void PlayNext()
        {
            var (title, banner, color) = _queue.Dequeue();
            _titleText.text = title;
            _bannerText.text = banner;
            _titleText.color = color;
            _bg.color = new Color(0.08f, 0.08f, 0.1f, 0.92f);
        }

        private void SetAlpha(float a)
        {
            if (_cg != null) _cg.alpha = a;
        }

        // ========== UI 生成 ==========

        private void BuildUI()
        {
            var canvasGO = new GameObject("QuestBannerCanvas",
                typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            canvasGO.transform.SetParent(transform, false);
            var canvas = canvasGO.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 60;   // 高于常规对话框，预告永远压在最上层
            var scaler = canvasGO.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);

            var bannerGO = new GameObject("Banner", typeof(RectTransform), typeof(Image), typeof(CanvasGroup));
            bannerGO.transform.SetParent(canvasGO.transform, false);
            var rt = (RectTransform)bannerGO.transform;
            rt.anchorMin = new Vector2(0f, 1f);
            rt.anchorMax = new Vector2(0f, 1f);
            rt.pivot = new Vector2(0f, 1f);
            rt.anchoredPosition = anchoredPosition;
            rt.sizeDelta = size;
            _bg = bannerGO.GetComponent<Image>();
            _bg.color = new Color(0.08f, 0.08f, 0.1f, 0.92f);
            _cg = bannerGO.GetComponent<CanvasGroup>();
            _cg.alpha = 0f;   // 创建即隐藏，避免启动首帧闪出深色空条

            var titleGO = new GameObject("Title", typeof(RectTransform), typeof(Text));
            titleGO.transform.SetParent(bannerGO.transform, false);
            Place(titleGO, 16, 52, 16, 6);
            _titleText = titleGO.GetComponent<Text>();
            _titleText.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
            _titleText.fontSize = 24;
            _titleText.fontStyle = FontStyle.Bold;
            _titleText.alignment = TextAnchor.MiddleLeft;

            var nameGO = new GameObject("QuestName", typeof(RectTransform), typeof(Text));
            nameGO.transform.SetParent(bannerGO.transform, false);
            Place(nameGO, 16, 8, 16, 46);
            _bannerText = nameGO.GetComponent<Text>();
            _bannerText.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
            _bannerText.fontSize = 30;
            _bannerText.fontStyle = FontStyle.Bold;
            _bannerText.alignment = TextAnchor.MiddleLeft;
            _bannerText.color = Color.white;
            _bannerText.horizontalOverflow = HorizontalWrapMode.Overflow;
        }

        private static void Place(GameObject go, float left, float bottom, float right, float top)
        {
            var rt = (RectTransform)go.transform;
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = new Vector2(left, bottom);
            rt.offsetMax = new Vector2(-right, -top);
        }
    }
}
