// ============================================================================
// 【模板】资产数据库：集中登记可存档 ScriptableObject，供存档系统按 ID 反查。
// 复制到 <工程根>/Assets/Scripts/Core/ 后由 Unity 编译。
// 配套：GameDatabaseBuilder.cs（编辑器自动扫描）、IdAsset.cs（资产基类）。
// ============================================================================
using System.Collections.Generic;
using UnityEngine;

namespace GameFramework
{
    /// <summary>
    /// 资产数据库：一份资产 = 一张「ID → SO」的运行时索引。
    ///
    /// 用法：
    ///   1) 可存档的 SO 继承 IdAsset，实现 Id
    ///   2) 菜单 Tools/Setup/Build Game Database 自动扫描填表
    ///   3) 存档时只写 IdAsset.Id，读档时 GameDatabase.Get&lt;T&gt;(id) 反查
    ///
    /// 索引在运行时重建（不进序列化）：资产在编辑器里赋值，_byId 每次进 Play 重建。
    /// </summary>
    [CreateAssetMenu(fileName = "GameDatabase", menuName = "Game/Database")]
    public class GameDatabase : ScriptableObject
    {
        [Tooltip("由 Tools/Setup/Build Game Database 自动填充，不要手改")]
        public List<IdAsset> assets = new List<IdAsset>();

        private Dictionary<string, IdAsset> _byId;

        /// <summary>建立 ID → 资产索引。重复调用安全（先清空再重建）。</summary>
        public void BuildIndex()
        {
            _byId = new Dictionary<string, IdAsset>();

            foreach (var asset in assets)
            {
                if (asset == null) continue;
                string id = asset.Id;
                if (string.IsNullOrEmpty(id)) continue;   // 空 ID 会污染索引，跳过

                if (_byId.ContainsKey(id))
                {
                    Debug.LogWarning($"[GameDatabase] ID 重复：{id}（{asset.name}），已保留首个", asset);
                    continue;
                }
                _byId.Add(id, asset);
            }
        }

        /// <summary>按 ID 取资产；类型不匹配返回 null。</summary>
        public T Get<T>(string id) where T : IdAsset
        {
            return Get(id) as T;
        }

        /// <summary>按 ID 取资产（基类）。</summary>
        public IdAsset Get(string id)
        {
            if (_byId == null) BuildIndex();
            if (string.IsNullOrEmpty(id)) return null;
            return _byId.TryGetValue(id, out var v) ? v : null;
        }

        /// <summary>ID 是否存在（读档校验用，避免旧存档引用已删除资产）。</summary>
        public bool Contains(string id)
        {
            if (_byId == null) BuildIndex();
            return !string.IsNullOrEmpty(id) && _byId.ContainsKey(id);
        }
    }
}
