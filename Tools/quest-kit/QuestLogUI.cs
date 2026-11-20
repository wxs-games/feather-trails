// ============================================================================
// 【模板 · 可选 UI】任务日志面板：列出进行中/可交付任务与目标进度。
// 复制到 <工程根>/Assets/Scripts/Quest/ 后由 Unity 编译。
// 接入点：TogglePressed（开关按键）、BlockedByOtherUI（对话中禁止打开）、
//         CloseOtherPanels（与属性/技能面板互斥）。
// ============================================================================
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace GameFramework
{
    /// <summary>
    /// 任务日志面板：默认用 CanvasGroup 显隐 + 打开时暂停。
    ///
    /// 内容由 QuestManager.GetActiveQuests() 动态生成，任务状态变化时自动刷新。
    /// UI 行是运行时创建的（不依赖预制体）；要换成自己的行预制体，
    /// 替换 CreateEntry 即可，Refresh 逻辑不用动。
    /// </summary>
    public class QuestLogUI : MonoBehaviour
    {
        [Header("引用")]
        [Tooltip("整个面板的 CanvasGroup（控制显隐和射线）")]
        public CanvasGroup panelCanvas;

        [Tooltip("任务条目的父容器（ScrollRect 的 Content，带 VerticalLayoutGroup）")]
        public Transform entryContainer;

        [Tooltip("没有进行中任务时显示的提示")]
        public GameObject emptyHint;

        [Tooltip("文本字体。留空则用内置 Arial（部分中国版 Unity 可能取不到，建议指定）")]
        public Font font;

        [Header("接入点（可留空）")]
        [Tooltip("返回 true 表示本帧按下了开关键")]
        public Func<bool> TogglePressed;

        [Tooltip("返回 true 表示当前有其他 UI 处于独占状态（如对话中），此时禁止打开")]
        public Func<bool> BlockedByOtherUI;

        [Tooltip("打开本面板前调用，用于关掉其他互斥面板")]
        public Action CloseOtherPanels;

        [Header("行为")]
        [Tooltip("打开时是否暂停游戏（Time.timeScale = 0）")]
        public bool pauseGameOnOpen = true;

        private bool _open;
        public bool IsOpen => _open;

        void OnEnable() => QuestManager.OnQuestChanged += HandleQuestChanged;
        void OnDisable() => QuestManager.OnQuestChanged -= HandleQuestChanged;

        void Start()
        {
            if (panelCanvas != null)
            {
                panelCanvas.alpha = 0;
                panelCanvas.blocksRaycasts = false;
                panelCanvas.interactable = false;
            }
            Refresh();
        }

        void Update()
        {
            if (TogglePressed == null || !TogglePressed()) return;
            if (_open) ClosePanel();
            else OpenPanel();
        }

        public void OpenPanel()
        {
            if (BlockedByOtherUI != null && BlockedByOtherUI()) return;

            CloseOtherPanels?.Invoke();

            if (pauseGameOnOpen) Time.timeScale = 0;
            if (panelCanvas != null)
            {
                panelCanvas.alpha = 1;
                panelCanvas.blocksRaycasts = true;
                panelCanvas.interactable = true;
            }
            _open = true;
            Refresh();
        }

        public void ClosePanel()
        {
            if (panelCanvas != null)
            {
                panelCanvas.alpha = 0;
                panelCanvas.blocksRaycasts = false;
                panelCanvas.interactable = false;
            }
            _open = false;
            if (pauseGameOnOpen) Time.timeScale = 1;
        }

        private void HandleQuestChanged(QuestSO quest)
        {
            if (_open) Refresh();
        }

        // ========== 内容生成 ==========

        private void Refresh()
        {
            if (entryContainer == null || QuestManager.Instance == null) return;

            for (int i = entryContainer.childCount - 1; i >= 0; i--)
                Destroy(entryContainer.GetChild(i).gameObject);

            var quests = QuestManager.Instance.GetActiveQuests();
            if (emptyHint != null) emptyHint.SetActive(quests.Count == 0);

            foreach (var quest in quests)
                CreateEntry(quest);
        }

        private void CreateEntry(QuestSO quest)
        {
            var row = new GameObject($"Quest_{quest.questId}",
                typeof(RectTransform), typeof(Image), typeof(LayoutElement));
            row.transform.SetParent(entryContainer, false);

            row.GetComponent<Image>().color = new Color(0.12f, 0.12f, 0.14f, 0.95f);

            var le = row.GetComponent<LayoutElement>();
            le.minHeight = 110;
            le.flexibleWidth = 1;

            var vlg = row.AddComponent<VerticalLayoutGroup>();
            vlg.padding = new RectOffset(12, 12, 8, 8);
            vlg.spacing = 4;
            vlg.childForceExpandWidth = true;
            vlg.childForceExpandHeight = false;

            var state = QuestManager.Instance.GetState(quest.questId);
            string stateText = state == QuestState.Completed ? "（可交付）" : "（进行中）";
            Color stateColor = state == QuestState.Completed
                ? new Color(1f, 0.85f, 0.3f)
                : new Color(0.7f, 0.85f, 1f);

            CreateText(row.transform, quest.title + stateText, 20, FontStyle.Bold, stateColor);
            CreateText(row.transform, quest.description, 15, FontStyle.Normal, new Color(0.8f, 0.8f, 0.8f));

            if (quest.objectives == null) return;

            for (int i = 0; i < quest.objectives.Count; i++)
            {
                var obj = quest.objectives[i];
                if (obj == null) continue;

                int current = Mathf.Min(QuestManager.Instance.GetProgress(quest.questId, i), obj.requiredCount);
                string label = string.IsNullOrEmpty(obj.displayText)
                    ? $"{obj.type} {obj.targetId}"
                    : obj.displayText;
                bool done = current >= obj.requiredCount;

                CreateText(row.transform, $"  • {label}：{current}/{obj.requiredCount}", 15,
                    FontStyle.Normal, done ? new Color(0.45f, 0.85f, 0.45f) : Color.white);
            }
        }

        private void CreateText(Transform parent, string content, int fontSize, FontStyle style, Color color)
        {
            var go = new GameObject("Text", typeof(RectTransform), typeof(Text));
            go.transform.SetParent(parent, false);

            var txt = go.GetComponent<Text>();
            txt.font = font != null ? font : Resources.GetBuiltinResource<Font>("Arial.ttf");
            txt.fontSize = fontSize;
            txt.fontStyle = style;
            txt.color = color;
            txt.text = content;
            txt.horizontalOverflow = HorizontalWrapMode.Wrap;
            txt.verticalOverflow = VerticalWrapMode.Overflow;

            var le = go.AddComponent<LayoutElement>();
            le.flexibleWidth = 1;
        }
    }
}
