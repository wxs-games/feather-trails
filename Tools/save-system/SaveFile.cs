// ============================================================================
// 【模板】存档文件结构：版本号 + 时间戳 + 场景 + 各参与者各自的 JSON 段。
// 复制到 <工程根>/Assets/Scripts/Core/ 后由 Unity 编译。
// ============================================================================
using System;
using System.Collections.Generic;

namespace GameFramework
{
    /// <summary>一个参与者的存档片段：键 + 它自己的 JSON。</summary>
    [Serializable]
    public class SaveEntry
    {
        public string key;
        public string json;
    }

    /// <summary>
    /// 存档文件根结构。
    ///
    /// 只保留「框架需要知道的字段」，业务字段全部在各 entry.json 里——
    /// 这样加/删业务字段不需要改这个文件，也不会破坏旧存档解析。
    /// </summary>
    [Serializable]
    public class SaveFile
    {
        /// <summary>存档格式版本。结构不兼容变更时 +1，并写一条迁移。</summary>
        public int version;

        /// <summary>存档时间（仅用于展示，不参与逻辑）。</summary>
        public string savedAtIso;

        /// <summary>存档时所在场景，读档时用于判断要不要先切场景。</summary>
        public string sceneName;

        public List<SaveEntry> entries = new List<SaveEntry>();
    }
}
