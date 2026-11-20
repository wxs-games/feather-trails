// ============================================================================
// 【模板】存档参与者契约：每个有状态的系统自己实现「抓取 / 恢复」。
// 复制到 <工程根>/Assets/Scripts/Core/ 后由 Unity 编译。
// ============================================================================
namespace GameFramework
{
    /// <summary>
    /// 存档参与者。SaveSystem 只负责遍历注册表、写文件、切场景；
    /// 「我有哪些字段要存」由各系统自己回答。
    ///
    /// 为什么用 JSON 字符串而不是 object：
    /// JsonUtility 不能序列化 object / 接口 / Dictionary / ScriptableObject 引用。
    /// 让参与者自己 ToJson/FromJson，序列化类型就完全落在参与者内部，
    /// SaveSystem 不需要认识任何具体数据类型。
    /// </summary>
    public interface ISaveParticipant
    {
        /// <summary>存档内的唯一键（如 "stats" / "inventory" / "quests"）。进过存档不能改。</summary>
        string SaveKey { get; }

        /// <summary>把当前状态序列化成 JSON 字符串。</summary>
        string CaptureJson();

        /// <summary>从 JSON 字符串恢复状态。json 可能为空或来自旧版本，必须容错。</summary>
        void RestoreJson(string json);
    }
}
