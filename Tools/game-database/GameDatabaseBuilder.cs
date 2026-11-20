// ============================================================================
// 【载荷】编辑器工具：扫描工程内所有 IdAsset 子类，自动填充 GameDatabase.asset。
// 复制到 <工程根>/Assets/Scripts/Editor/（或 Assets/Editor/）后由 Unity 编译。
// 留在 Tools/ 下不参与编译。
// ============================================================================
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace GameFramework.EditorTools
{
    /// <summary>
    /// 菜单 Tools/Setup/Build Game Database：扫描工程内全部 IdAsset 资产，
    /// 生成或更新 GameDatabase.asset。新增/删除 SO 资产后重跑一次。
    ///
    /// 为什么不手动拖：资产一多必漏；漏了的资产在存档里读回来就是 null，
    /// 而这类缺失往往到玩家读档时才暴露。
    /// </summary>
    public static class GameDatabaseBuilder
    {
        private const string DatabasePath = "Assets/Settings/GameDatabase.asset";

        [MenuItem("Tools/Setup/Build Game Database")]
        public static void Build()
        {
            var db = AssetDatabase.LoadAssetAtPath<GameDatabase>(DatabasePath);
            if (db == null)
            {
                EnsureFolder("Assets/Settings");
                db = ScriptableObject.CreateInstance<GameDatabase>();
                AssetDatabase.CreateAsset(db, DatabasePath);
                Debug.Log("[GameDatabaseBuilder] 已创建 GameDatabase 资产");
            }

            db.assets = FindAllIdAssets();
            EditorUtility.SetDirty(db);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();

            // 用内存中的最新内容建索引，方便立刻进 Play 验证
            db.BuildIndex();

            Debug.Log($"[GameDatabaseBuilder] 完成：共 {db.assets.Count} 个可入库资产");
        }

        /// <summary>
        /// 扫描所有 ScriptableObject 再按 IdAsset 过滤。
        /// 不用 "t:IdAsset" 是因为抽象基类的类型过滤在不同 Unity 版本行为不完全一致。
        /// </summary>
        private static List<IdAsset> FindAllIdAssets()
        {
            var guids = AssetDatabase.FindAssets("t:ScriptableObject");
            var list = new List<IdAsset>(guids.Length);

            foreach (var guid in guids)
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                var asset = AssetDatabase.LoadAssetAtPath<ScriptableObject>(path) as IdAsset;
                if (asset == null) continue;

                // 过滤空 ID：这类资产进了库会以空串为键污染索引，读档反查拿到 null。
                // 典型来源：建表期残留的空壳资产（字段没填完）。
                if (string.IsNullOrWhiteSpace(asset.Id))
                {
                    Debug.LogWarning($"[GameDatabaseBuilder] 跳过空 ID 资产：{path}", asset);
                    continue;
                }

                list.Add(asset);
            }

            list.Sort((a, b) => string.Compare(a.Id, b.Id, System.StringComparison.Ordinal));
            return list;
        }

        private static void EnsureFolder(string path)
        {
            if (AssetDatabase.IsValidFolder(path)) return;

            var parts = path.Split('/');
            var current = parts[0];
            for (int i = 1; i < parts.Length; i++)
            {
                var next = $"{current}/{parts[i]}";
                if (!AssetDatabase.IsValidFolder(next))
                    AssetDatabase.CreateFolder(current, parts[i]);
                current = next;
            }
        }
    }
}
