// ============================================================================
// 【模板 · 可选适配】把任务系统接入注册表式 SaveSystem。
// 需要同时安装 unity-save-system-kit（依赖 ISaveParticipant / SaveSystem）。
// 复制到 <工程根>/Assets/Scripts/Quest/ 后由 Unity 编译，挂到与 QuestManager 同一常驻对象。
// ============================================================================
using UnityEngine;

namespace GameFramework
{
    /// <summary>
    /// 任务系统的存档参与者：把 QuestManager 的导出/导入包成一份 JSON。
    ///
    /// 这样归档结构由任务系统自己负责，SaveSystem 完全不需要认识 QuestsData。
    /// 其它系统照抄这个模式：SaveKey 唯一 + Capture/Restore 各自实现。
    /// </summary>
    public class QuestSaveParticipant : MonoBehaviour, ISaveParticipant
    {
        public string SaveKey => "quests";

        public string CaptureJson()
        {
            if (QuestManager.Instance == null) return "{}";
            return JsonUtility.ToJson(QuestManager.Instance.ExportSaveData());
        }

        public void RestoreJson(string json)
        {
            if (string.IsNullOrEmpty(json) || QuestManager.Instance == null) return;

            var data = JsonUtility.FromJson<QuestsData>(json);
            if (data == null)
            {
                Debug.LogWarning("[QuestSave] 任务存档段解析失败，跳过");
                return;
            }

            QuestManager.Instance.ImportSaveData(data);
        }

        void OnEnable() => SaveSystem.Register(this);
        void OnDisable() => SaveSystem.Unregister(this);
    }
}
