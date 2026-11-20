// ============================================================================
// 【模板】存档系统（注册表式）：只做「文件读写 + 场景延迟恢复 + 版本迁移」，
// 不认识任何业务系统。各系统通过 ISaveParticipant 自己存取。
// 复制到 <工程根>/Assets/Scripts/Core/ 后由 Unity 编译，挂在常驻根对象上。
// ============================================================================
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace GameFramework
{
    /// <summary>
    /// 存档系统。
    ///
    /// 职责边界（刻意做窄）：
    ///   1) 维护参与者注册表
    ///   2) 把各参与者的 JSON 拼成一个文件，原子写入
    ///   3) 读档时先判断场景，必要时延迟到场景加载完再恢复
    ///   4) 版本号校验与迁移
    ///
    /// 不负责：属性/背包/任务具体怎么存——那是参与者自己的事。
    /// </summary>
    public class SaveSystem : MonoBehaviour
    {
        public static SaveSystem Instance { get; private set; }

        /// <summary>当前存档格式版本。结构不兼容变更时 +1。</summary>
        public const int CurrentVersion = 1;

        private const string DefaultFileName = "save.json";

        [Tooltip("存档文件名（位于 Application.persistentDataPath 下）")]
        public string fileName = DefaultFileName;

        [Tooltip("退出游戏前自动存档")]
        public bool autoSaveOnQuit = true;

        /// <summary>
        /// 版本迁移钩子：旧存档 → 当前版本。
        /// 返回 false 表示无法迁移（例如缺少必要字段），此时拒绝读取而不是读出错数据。
        /// 例：file.entries 里补默认段、把老字段改名等。
        /// </summary>
        public static Func<SaveFile, bool> Migrator;

        // 静态注册表：参与者可能在同一帧更早的 OnEnable 里注册，不能依赖 Instance 已创建
        private static readonly List<ISaveParticipant> _participants = new List<ISaveParticipant>();

        /// <summary>读档时若需要先切场景，数据挂在这里，等场景加载完再落地。</summary>
        private SaveFile _pendingRestore;

        public static string SavePath =>
            Path.Combine(Application.persistentDataPath,
                Instance != null ? Instance.fileName : DefaultFileName);

        public static bool HasSave => File.Exists(SavePath);

        /// <summary>参与者是否已注册（调试用）。</summary>
        public static int ParticipantCount => _participants.Count;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStatics()
        {
            // 关闭 Domain Reload 时静态字段不会自动清空，必须手动重置
            _participants.Clear();
            Instance = null;
        }

        // ========== 注册表 ==========

        public static void Register(ISaveParticipant participant)
        {
            if (participant == null) return;
            if (string.IsNullOrEmpty(participant.SaveKey))
            {
                Debug.LogError($"[Save] 参与者 {participant.GetType().Name} 的 SaveKey 为空，已忽略");
                return;
            }
            if (_participants.Contains(participant)) return;
            _participants.Add(participant);
        }

        public static void Unregister(ISaveParticipant participant)
        {
            if (participant != null) _participants.Remove(participant);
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

        void OnEnable()
        {
            SceneManager.sceneLoaded += OnSceneLoaded;
        }

        void OnDisable()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        void OnApplicationQuit()
        {
            if (autoSaveOnQuit) SaveGame();
        }

        private void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (_pendingRestore == null) return;

            // 读档触发的切场景：等场景内各管理器 Start 跑完再应用
            var data = _pendingRestore;
            _pendingRestore = null;
            Apply(data);
        }

        // ========== 存 / 读 ==========

        /// <summary>存档。返回是否成功。</summary>
        public bool SaveGame()
        {
            if (_participants.Count == 0)
                Debug.LogWarning("[Save] 没有任何参与者注册，存档将只包含场景信息");

            var file = new SaveFile
            {
                version = CurrentVersion,
                savedAtIso = DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"),
                sceneName = SceneManager.GetActiveScene().name
            };

            var keys = new HashSet<string>();
            foreach (var participant in _participants)
            {
                if (participant == null) continue;

                string key = participant.SaveKey;
                if (!keys.Add(key))
                {
                    // 重复键会导致读档时后写覆盖先写，必须在存档阶段就暴露
                    Debug.LogError($"[Save] SaveKey 重复：{key}（{participant.GetType().Name}），已跳过");
                    continue;
                }

                try
                {
                    file.entries.Add(new SaveEntry { key = key, json = participant.CaptureJson() });
                }
                catch (Exception e)
                {
                    // 单个参与者失败不能毁掉整份存档，但要明确报错
                    Debug.LogError($"[Save] 参与者 {key} 抓取失败：{e}");
                }
            }

            try
            {
                WriteAtomic(JsonUtility.ToJson(file, true));
                Debug.Log($"[Save] 已存档 → {SavePath}（{file.entries.Count} 段，版本 {file.version}）");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"[Save] 写档失败：{e.Message}");
                return false;
            }
        }

        /// <summary>
        /// 读档。若存档场景与当前不同会先切场景（返回 true 表示已开始恢复流程）。
        /// </summary>
        public bool LoadGame()
        {
            var file = ReadFile();
            if (file == null) return false;

            if (file.version > CurrentVersion)
            {
                // 旧客户端读新档：宁可拒绝，也不要用不认识的字段结构去覆盖
                Debug.LogError($"[Save] 存档版本 {file.version} 高于当前 {CurrentVersion}，拒绝读取");
                return false;
            }

            if (file.version < CurrentVersion)
            {
                if (Migrator == null || !Migrator(file))
                {
                    Debug.LogError($"[Save] 存档版本 {file.version} 无法迁移到 {CurrentVersion}");
                    return false;
                }
                file.version = CurrentVersion;
            }

            if (!string.IsNullOrEmpty(file.sceneName)
                && file.sceneName != SceneManager.GetActiveScene().name
                && Application.CanStreamedLevelBeLoaded(file.sceneName))
            {
                _pendingRestore = file;
                SceneManager.LoadScene(file.sceneName);
                return true;
            }

            Apply(file);
            return true;
        }

        /// <summary>删除存档文件（「重新开始」或调试用）。</summary>
        public void DeleteSave()
        {
            if (File.Exists(SavePath)) File.Delete(SavePath);
            Debug.Log("[Save] 存档已删除");
        }

        // ========== 内部 ==========

        private SaveFile ReadFile()
        {
            if (!File.Exists(SavePath))
            {
                Debug.Log("[Save] 没有存档文件");
                return null;
            }

            try
            {
                var file = JsonUtility.FromJson<SaveFile>(File.ReadAllText(SavePath));
                if (file == null || file.entries == null)
                {
                    Debug.LogError("[Save] 存档解析失败（结构不匹配）");
                    return null;
                }
                Debug.Log($"[Save] 已读取存档（版本 {file.version}，存于 {file.savedAtIso}）");
                return file;
            }
            catch (Exception e)
            {
                Debug.LogError($"[Save] 读档失败：{e.Message}");
                return null;
            }
        }

        private void Apply(SaveFile file)
        {
            var byKey = new Dictionary<string, string>();
            foreach (var entry in file.entries)
            {
                if (entry == null || string.IsNullOrEmpty(entry.key)) continue;
                byKey[entry.key] = entry.json;
            }

            foreach (var participant in _participants)
            {
                if (participant == null) continue;

                if (!byKey.TryGetValue(participant.SaveKey, out var json))
                {
                    // 新增系统首次读老档：没有对应的段是正常的，保持初始状态
                    Debug.Log($"[Save] 参与者 {participant.SaveKey} 无存档段，保持初始状态");
                    continue;
                }

                try
                {
                    participant.RestoreJson(json);
                }
                catch (Exception e)
                {
                    Debug.LogError($"[Save] 参与者 {participant.SaveKey} 恢复失败：{e}");
                }
            }

            Debug.Log("[Save] 读档完成");
        }

        /// <summary>
        /// 先写 .tmp 再替换正式文件：中途断电/被杀进程只会留下临时文件，
        /// 旧存档仍然完整，不会出现「存档写一半打不开」。
        ///
        /// 说明：真正跨平台的原子替换需要平台 API，这里用「写临时 + 删旧 + 改名」
        /// 保证失败时旧档不丢——这是移动端更重要的性质。
        /// </summary>
        private static void WriteAtomic(string json)
        {
            string path = SavePath;
            string dir = Path.GetDirectoryName(path);
            if (!string.IsNullOrEmpty(dir)) Directory.CreateDirectory(dir);

            string tmp = path + ".tmp";
            File.WriteAllText(tmp, json);

            if (File.Exists(path)) File.Delete(path);
            File.Move(tmp, path);
        }
    }
}
