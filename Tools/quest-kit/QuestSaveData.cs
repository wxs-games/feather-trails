// ============================================================================
// 【模板】任务的存档结构。JsonUtility 不能序列化 Dictionary，
// 所以状态与进度用「平行列表」表达，读档时再转回字典。
// 复制到 <工程根>/Assets/Scripts/Quest/ 后由 Unity 编译。
// ============================================================================
using System;
using System.Collections.Generic;

namespace GameFramework
{
    [Serializable]
    public class KillCountEntry
    {
        public string enemyId;
        public int count;
    }

    [Serializable]
    public class QuestStateEntry
    {
        public string questId;
        public int stateValue;
    }

    [Serializable]
    public class QuestProgressEntry
    {
        public string questId;
        public int[] objectiveProgress;
    }

    [Serializable]
    public class QuestsData
    {
        /// <summary>已接取/进行中/已完成/已交付的任务 ID 列表（便于人工查看存档）。</summary>
        public List<string> activeQuestIds = new List<string>();

        /// <summary>questId → 状态枚举值。</summary>
        public List<QuestStateEntry> states = new List<QuestStateEntry>();

        /// <summary>questId → 该任务各目标的进度数组。</summary>
        public List<QuestProgressEntry> progress = new List<QuestProgressEntry>();

        /// <summary>
        /// enemyId → 本局累计击杀数。
        /// 用于「先杀光再接任务」时回补进度，详见 QuestManager.BackfillProgressFromHistory。
        /// 老存档没有这个字段时为空列表，导入时会用任务进度反推下界。
        /// </summary>
        public List<KillCountEntry> killTotals = new List<KillCountEntry>();
    }
}
