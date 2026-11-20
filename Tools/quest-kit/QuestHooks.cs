// ============================================================================
// 【模板】任务系统的接入点（适配层）：把工程相关的系统从这里挂进来。
// 复制到 <工程根>/Assets/Scripts/Quest/ 后由 Unity 编译。
// 默认实现全部是空操作，所以本包可以独立编译、独立测试。
// ============================================================================
using System;

namespace GameFramework
{
    /// <summary>
    /// 任务系统与外部系统的唯一耦合面。
    ///
    /// 接入方式（在游戏启动最早期赋值，例如 GameBootstrap.Awake）：
    /// <code>
    /// QuestHooks.CheckCondition     = DialogManager.CheckCondition;
    /// QuestHooks.RegisterCondition  = DialogManager.RegisterCondition;
    /// QuestHooks.RegisterAction     = DialogManager.RegisterAction;
    /// QuestHooks.GrantGold          = amount => InventoryManager.Instance.AddGold(amount);
    /// QuestHooks.GrantExp           = amount => ExpManager.Instance.GainExperience(amount);
    /// QuestHooks.OnQuestCompleted   = q => SoundManager.Instance.PlayQuestComplete();
    /// QuestHooks.IsGoldItemId       = id => ItemDatabase.IsGold(id);
    /// QuestHooks.QuestExists        = id => Database.GetQuest(id) != null;
    /// </code>
    /// </summary>
    public static class QuestHooks
    {
        /// <summary>查询条件是否成立。留空表示无条件（恒 true）。</summary>
        public static Func<string, bool> CheckCondition = _ => true;

        /// <summary>把条件注册到对话/剧情系统，键名约定见 QuestManager。</summary>
        public static Action<string, Func<bool>> RegisterCondition = (_, __) => { };

        /// <summary>把动作注册到对话/剧情系统（接任务、交付任务）。</summary>
        public static Action<string, Action> RegisterAction = (_, __) => { };

        /// <summary>发金币。</summary>
        public static Action<int> GrantGold = _ => { };

        /// <summary>发经验。</summary>
        public static Action<int> GrantExp = _ => { };

        /// <summary>任务刚翻成 Completed 时的表现回调（音效、飘字等）。</summary>
        public static Action<QuestSO> OnQuestCompleted = _ => { };

        /// <summary>判断某道具 ID 是否为货币（货币不计入收集目标）。</summary>
        public static Func<string, bool> IsGoldItemId = _ => false;

        /// <summary>读档校验：任务 ID 在当前工程是否还存在（默认允许）。</summary>
        public static Func<string, bool> QuestExists = _ => true;
    }
}
