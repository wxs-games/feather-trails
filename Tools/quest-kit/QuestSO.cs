// ============================================================================
// 【模板】任务数据资产与四态定义。
// 复制到 <工程根>/Assets/Scripts/Quest/ 后由 Unity 编译。
// ============================================================================
using System;
using System.Collections.Generic;
using UnityEngine;

namespace GameFramework
{
    /// <summary>
    /// 任务状态机（四态）：
    /// NotAccepted 未接 → InProgress 进行中 → Completed 已完成(待交付) → Delivered 已交付。
    /// </summary>
    public enum QuestState
    {
        NotAccepted,
        InProgress,
        Completed,
        Delivered
    }

    /// <summary>
    /// 任务目标类型。新增类型时：
    /// 1) 在这里加枚举
    /// 2) 在 QuestManager.AdvanceObjectives 的调用方补一个事件转发
    /// </summary>
    public enum QuestObjectiveType
    {
        KillEnemy,
        CollectItem
    }

    /// <summary>
    /// 单个任务目标。targetId 的含义随 type 变化：
    /// KillEnemy   → 敌人的稳定 ID（如 EnemyHealth.enemyId）
    /// CollectItem → 道具的稳定 ID（如 ItemSO.Id）
    /// </summary>
    [Serializable]
    public class QuestObjective
    {
        [Tooltip("目标类型")]
        public QuestObjectiveType type;

        [Tooltip("KillEnemy 填敌人 ID；CollectItem 填道具 ID")]
        public string targetId;

        [Tooltip("需要的数量")]
        public int requiredCount = 1;

        [Tooltip("任务日志里显示的目标描述，例如：清理火把怪")]
        public string displayText;
    }

    /// <summary>
    /// 任务数据资产。一个资产 = 一个任务。
    ///
    /// 接取/完成条件通过 conditionId 引用外部的条件注册表（Func&lt;bool&gt; 字典），
    /// 由 QuestHooks.CheckCondition / RegisterCondition 接入——
    /// 这样任务系统不依赖具体的对话/剧情实现。
    /// </summary>
    [CreateAssetMenu(fileName = "NewQuest", menuName = "Game/Quest")]
    public class QuestSO : ScriptableObject
    {
        [Header("基础信息")]
        [Tooltip("任务内部标识：全小写英文，全局唯一（如 q_torch_cleanup）。进过存档不能改")]
        public string questId;

        [Tooltip("给玩家看的任务名")]
        public string title;

        [TextArea]
        [Tooltip("任务描述，显示在任务日志里")]
        public string description;

        [Header("条件（对应外部条件注册表的 conditionId，留空=无条件）")]
        [Tooltip("接取条件：满足后才会出现接任务入口")]
        public string acceptConditionId;

        [Tooltip("完成条件：所有目标达成后，若此项也为 true 才算 Completed")]
        public string completionConditionId;

        [Header("目标")]
        [Tooltip("结构化进度目标。留空表示纯条件任务（只靠 completionConditionId 判定）")]
        public List<QuestObjective> objectives = new List<QuestObjective>();

        [Header("奖励（交付时发放）")]
        public int rewardGold;
        public int rewardExp;
    }
}
