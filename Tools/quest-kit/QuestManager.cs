// ============================================================================
// 【模板】任务系统：四态流转、目标进度、历史击杀回补、条件/动作注册、存档导入导出。
// 复制到 <工程根>/Assets/Scripts/Quest/ 后由 Unity 编译（挂到常驻根对象）。
// 外部系统一律经 QuestHooks 接入，本文件不引用任何工程专有类型。
// ============================================================================
using System;
using System.Collections.Generic;
using UnityEngine;

namespace GameFramework
{
    /// <summary>
    /// 任务系统单例（挂常驻根对象）。
    ///
    /// 职责：
    /// - 四状态流转：NotAccepted → InProgress → Completed → Delivered
    /// - 目标进度计数：由外部把「击杀/拾取」事件转发进 NotifyMonsterDefeated / NotifyItemLooted
    /// - 条件/动作注册：向对话或剧情系统注册 quest.* 键（见 RegisterDialogBindings）
    /// - 存档导出/导入
    /// </summary>
    public class QuestManager : MonoBehaviour
    {
        public static QuestManager Instance { get; private set; }

        [Tooltip("本任务线包含的全部任务资产，在 Inspector 里配置")]
        public List<QuestSO> quests = new List<QuestSO>();

        /// <summary>任务状态或进度变化时触发（UI 订阅后整体刷新）。</summary>
        public static event Action<QuestSO> OnQuestChanged;

        // questId → 状态
        private readonly Dictionary<string, QuestState> _states = new Dictionary<string, QuestState>();
        // questId → 每个 objective 的当前进度
        private readonly Dictionary<string, int[]> _progress = new Dictionary<string, int[]>();

        /// <summary>
        /// 本局各 enemyId 的累计击杀数（不区分是否接了对应任务）。
        ///
        /// 【为什么必须有这个，重要】
        /// 进度原本只靠击杀事件累加，而事件只在「任务处于 InProgress」时才计入。
        /// 于是出现经典边界 bug：**玩家在接取任务前就把敌人全杀光了**，
        /// 接取那一刻进度被清零，而此后再无击杀事件，任务永久卡在 0/N，永远无法交付。
        ///
        /// 现在接取时会用这份历史计数回补进度，若目标已达成则在同一次调用里
        /// 直接翻成 Completed，玩家再找 NPC 说话就会命中「已完成」分支直接交付。
        /// 这也顺带覆盖「读档后进度对了但状态没翻」等同类场景。
        /// </summary>
        private static readonly Dictionary<string, int> _killTotals = new Dictionary<string, int>();

        /// <summary>取某 enemyId 本局累计击杀数（无记录返回 0）。存档/调试可用。</summary>
        public static int GetTotalKills(string enemyId)
        {
            if (string.IsNullOrEmpty(enemyId)) return 0;
            return _killTotals.TryGetValue(enemyId, out var n) ? n : 0;
        }

        // ========== 生命周期 ==========

        void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(this);   // 只销毁重复组件，不动 GameObject
                return;
            }
            Instance = this;
            DontDestroyOnLoad(gameObject);
        }

        void Start()
        {
            // Awake 里若是重复实例会被 Destroy(this)，那种情况不能继续注册
            if (Instance != this) return;

            foreach (var quest in quests)
            {
                if (quest == null || string.IsNullOrEmpty(quest.questId)) continue;
                if (!_states.ContainsKey(quest.questId))
                    _states[quest.questId] = QuestState.NotAccepted;
                RegisterDialogBindings(quest);
            }
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        // ========== 条件/动作注册 ==========
        //
        // 约定（写进对话选项的 conditionId / actionId）：
        //   条件：quest.notaccepted.<questId> / quest.inprogress.<questId>
        //        quest.completed.<questId>   / quest.delivered.<questId>
        //   动作：quest.accept.<questId>    / quest.deliver.<questId>
        //
        // 如果你的对话系统不是「条件/动作 ID 注册表」形式，
        // 也可以直接调用 AcceptQuest / DeliverQuest / GetState。

        private void RegisterDialogBindings(QuestSO quest)
        {
            string id = quest.questId;

            QuestHooks.RegisterCondition($"quest.notaccepted.{id}",
                () => GetState(id) == QuestState.NotAccepted
                      && QuestHooks.CheckCondition(quest.acceptConditionId));
            QuestHooks.RegisterCondition($"quest.inprogress.{id}",
                () => GetState(id) == QuestState.InProgress && !IsCompletionReached(quest));
            QuestHooks.RegisterCondition($"quest.completed.{id}",
                () => GetState(id) == QuestState.Completed);
            QuestHooks.RegisterCondition($"quest.delivered.{id}",
                () => GetState(id) == QuestState.Delivered);

            QuestHooks.RegisterAction($"quest.accept.{id}", () => AcceptQuest(quest));
            QuestHooks.RegisterAction($"quest.deliver.{id}", () => DeliverQuest(quest));
        }

        // ========== 状态查询 ==========

        public QuestState GetState(string questId)
        {
            return _states.TryGetValue(questId, out var s) ? s : QuestState.NotAccepted;
        }

        /// <summary>某任务某目标的当前进度（未接取/无目标时返回 0）。</summary>
        public int GetProgress(string questId, int objectiveIndex)
        {
            if (!_progress.TryGetValue(questId, out var arr)) return 0;
            if (objectiveIndex < 0 || objectiveIndex >= arr.Length) return 0;
            return arr[objectiveIndex];
        }

        /// <summary>日志面板用：进行中或已完成待交付的任务。</summary>
        public List<QuestSO> GetActiveQuests()
        {
            var list = new List<QuestSO>();
            foreach (var quest in quests)
            {
                if (quest == null) continue;
                var state = GetState(quest.questId);
                if (state == QuestState.InProgress || state == QuestState.Completed)
                    list.Add(quest);
            }
            return list;
        }

        // ========== 接取 / 交付 ==========

        /// <summary>接取任务：未接 + 接取条件满足才生效。</summary>
        public void AcceptQuest(QuestSO quest)
        {
            if (quest == null) return;
            if (GetState(quest.questId) != QuestState.NotAccepted) return;
            if (!QuestHooks.CheckCondition(quest.acceptConditionId))
            {
                Debug.LogWarning($"[Quest] 任务 {quest.questId} 接取条件不满足");
                return;
            }

            _states[quest.questId] = QuestState.InProgress;
            _progress[quest.questId] = new int[quest.objectives != null ? quest.objectives.Count : 0];

            // 回补接取之前就已经发生的击杀进度（见 _killTotals 注释）
            BackfillProgressFromHistory(quest);
            EvaluateCompletion(quest);

            NotifyChanged(quest);
        }

        /// <summary>
        /// 用历史击杀数初始化 KillEnemy 型目标的进度。
        ///
        /// 语义约定：**累计击杀量**（而不是「接取前击杀量」）——
        /// 这样「接任务 → 杀够 → 交付」和「先杀光 → 接任务直接完成」两条路径
        /// 结果一致，不会出现同一存档两种进度的不一致状态。
        /// 已达上限的按 requiredCount 截断，不会溢出。
        /// </summary>
        private void BackfillProgressFromHistory(QuestSO quest)
        {
            if (quest.objectives == null || quest.objectives.Count == 0) return;
            if (!_progress.TryGetValue(quest.questId, out var arr)) return;

            for (int i = 0; i < arr.Length && i < quest.objectives.Count; i++)
            {
                var obj = quest.objectives[i];
                if (obj == null || obj.type != QuestObjectiveType.KillEnemy) continue;
                if (string.IsNullOrEmpty(obj.targetId)) continue;

                int total = GetTotalKills(obj.targetId);
                arr[i] = Mathf.Clamp(total, 0, obj.requiredCount);
            }
        }

        /// <summary>交付任务：目标全部达成 + 完成条件满足 → 发奖励 → Delivered。</summary>
        public void DeliverQuest(QuestSO quest)
        {
            if (quest == null) return;

            // 纯条件任务可能还没经过事件评估，先尝试翻状态
            if (GetState(quest.questId) == QuestState.InProgress)
                EvaluateCompletion(quest);

            if (GetState(quest.questId) != QuestState.Completed)
            {
                Debug.LogWarning($"[Quest] 任务 {quest.questId} 尚未完成，无法交付");
                return;
            }

            if (quest.rewardGold > 0) QuestHooks.GrantGold(quest.rewardGold);
            if (quest.rewardExp > 0) QuestHooks.GrantExp(quest.rewardExp);

            _states[quest.questId] = QuestState.Delivered;
            NotifyChanged(quest);
        }

        // ========== 进度事件（由外部系统转发） ==========

        /// <summary>
        /// 敌人被击杀时由外部调用。例：EnemyHealth.OnMonsterDefeated +=
        /// (id, exp) => QuestManager.Instance.NotifyMonsterDefeated(id);
        /// </summary>
        public void NotifyMonsterDefeated(string enemyId)
        {
            if (string.IsNullOrEmpty(enemyId)) return;

            // 先记全局累计，供以后接取任务时回补进度
            _killTotals.TryGetValue(enemyId, out var cur);
            _killTotals[enemyId] = cur + 1;

            AdvanceObjectives(QuestObjectiveType.KillEnemy, enemyId, 1);
        }

        /// <summary>
        /// 拾取道具时由外部调用。货币不计入收集目标（由 QuestHooks.IsGoldItemId 判断）。
        /// </summary>
        public void NotifyItemLooted(string itemId, int quantity)
        {
            if (string.IsNullOrEmpty(itemId)) return;
            if (QuestHooks.IsGoldItemId(itemId)) return;
            AdvanceObjectives(QuestObjectiveType.CollectItem, itemId, quantity);
        }

        /// <summary>所有进行中的任务，推进匹配类型/目标 ID 的目标计数。</summary>
        private void AdvanceObjectives(QuestObjectiveType type, string targetId, int amount)
        {
            if (string.IsNullOrEmpty(targetId)) return;

            foreach (var quest in quests)
            {
                if (quest == null || GetState(quest.questId) != QuestState.InProgress) continue;
                if (!_progress.TryGetValue(quest.questId, out var arr)) continue;
                if (quest.objectives == null) continue;

                bool changed = false;
                for (int i = 0; i < arr.Length && i < quest.objectives.Count; i++)
                {
                    var obj = quest.objectives[i];
                    if (obj == null || obj.type != type || obj.targetId != targetId) continue;
                    if (arr[i] >= obj.requiredCount) continue; // 已满不再加
                    arr[i] = Mathf.Min(obj.requiredCount, arr[i] + amount);
                    changed = true;
                }

                if (changed)
                {
                    EvaluateCompletion(quest);
                    NotifyChanged(quest);
                }
            }
        }

        /// <summary>目标全部达成且完成条件谓词为 true → InProgress 翻 Completed。</summary>
        private void EvaluateCompletion(QuestSO quest)
        {
            if (GetState(quest.questId) != QuestState.InProgress) return;
            if (!IsCompletionReached(quest)) return;

            _states[quest.questId] = QuestState.Completed;
            // 完成表现放在状态真正翻转的这一刻，而不是接取或交付：
            // 「先杀光再接任务」也会在这里触发一次，玩家能立刻知道「这事成了」
            QuestHooks.OnQuestCompleted(quest);
            NotifyChanged(quest);
        }

        /// <summary>完成条件：所有目标计数达标（纯条件任务无目标则跳过）且完成条件谓词为 true。</summary>
        public bool IsCompletionReached(QuestSO quest)
        {
            if (quest == null) return false;

            if (quest.objectives != null && quest.objectives.Count > 0
                && _progress.TryGetValue(quest.questId, out var arr))
            {
                for (int i = 0; i < quest.objectives.Count; i++)
                {
                    int current = i < arr.Length ? arr[i] : 0;
                    if (current < quest.objectives[i].requiredCount) return false;
                }
            }

            return QuestHooks.CheckCondition(quest.completionConditionId);
        }

        // ========== 存档导出 / 导入 ==========

        /// <summary>导出任务状态与进度（存档系统调用）。</summary>
        public QuestsData ExportSaveData()
        {
            var data = new QuestsData();

            foreach (var quest in quests)
            {
                if (quest == null) continue;
                if (GetState(quest.questId) != QuestState.NotAccepted)
                    data.activeQuestIds.Add(quest.questId);
            }

            foreach (var kv in _states)
                data.states.Add(new QuestStateEntry { questId = kv.Key, stateValue = (int)kv.Value });

            foreach (var kv in _progress)
                data.progress.Add(new QuestProgressEntry { questId = kv.Key, objectiveProgress = kv.Value });

            foreach (var kv in _killTotals)
                data.killTotals.Add(new KillCountEntry { enemyId = kv.Key, count = kv.Value });

            return data;
        }

        /// <summary>导入任务状态与进度（存档系统调用）。</summary>
        public void ImportSaveData(QuestsData data)
        {
            if (data == null) return;

            _states.Clear();
            _progress.Clear();

            // 先全部置回未接，保证配置里新增的任务也有默认状态
            foreach (var quest in quests)
            {
                if (quest == null || string.IsNullOrEmpty(quest.questId)) continue;
                _states[quest.questId] = QuestState.NotAccepted;
            }

            foreach (var entry in data.states)
            {
                if (entry == null || string.IsNullOrEmpty(entry.questId)) continue;
                if (!QuestHooks.QuestExists(entry.questId))
                {
                    Debug.LogWarning($"[Quest] 存档中的任务 ID 不存在，已跳过：{entry.questId}");
                    continue;
                }
                _states[entry.questId] = (QuestState)entry.stateValue;
            }

            foreach (var entry in data.progress)
            {
                if (entry == null || string.IsNullOrEmpty(entry.questId)) continue;
                _progress[entry.questId] = entry.objectiveProgress ?? new int[0];
            }

            // 恢复累计击杀数：老存档没有这个字段，此时用任务进度反推一个下界，
            // 避免读档后接任务无法回补。
            if (data.killTotals != null && data.killTotals.Count > 0)
            {
                _killTotals.Clear();
                foreach (var entry in data.killTotals)
                {
                    if (entry == null || string.IsNullOrEmpty(entry.enemyId)) continue;
                    _killTotals[entry.enemyId] = entry.count;
                }
            }
            else
            {
                foreach (var quest in quests)
                {
                    if (quest == null || quest.objectives == null) continue;
                    if (!_progress.TryGetValue(quest.questId, out var arr)) continue;
                    for (int i = 0; i < arr.Length && i < quest.objectives.Count; i++)
                    {
                        var obj = quest.objectives[i];
                        if (obj == null || obj.type != QuestObjectiveType.KillEnemy) continue;
                        if (string.IsNullOrEmpty(obj.targetId)) continue;
                        int cur;
                        _killTotals.TryGetValue(obj.targetId, out cur);
                        if (arr[i] > cur) _killTotals[obj.targetId] = arr[i];
                    }
                }
            }

            // 通知 UI 全量刷新
            foreach (var quest in quests)
                if (quest != null) NotifyChanged(quest);
        }

        /// <summary>「新游戏」用：清空全部状态与历史击杀。</summary>
        public void ResetAll()
        {
            _states.Clear();
            _progress.Clear();
            _killTotals.Clear();

            foreach (var quest in quests)
            {
                if (quest == null || string.IsNullOrEmpty(quest.questId)) continue;
                _states[quest.questId] = QuestState.NotAccepted;
                NotifyChanged(quest);
            }
        }

        private void NotifyChanged(QuestSO quest)
        {
            OnQuestChanged?.Invoke(quest);
        }
    }
}
