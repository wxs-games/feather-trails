# game-database — 资产数据库

让存档只写字符串 ID、读档按 ID 反查回 ScriptableObject 的最小基础设施。

位置：`<工程根>/Tools/game-database/`（与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
**不纳入工程 git**，由本工作区（可复用资源库）统一版本化）

## 目录

| 文件 | 作用 | 复制到 |
|---|---|---|
| `GameDatabaseHandbook.md` | **主手册**：为什么需要、接入、坑、反面清单 | — |
| `IdAsset.cs` | 带稳定 ID 的资产基类 | `Assets/Scripts/Core/` |
| `GameDatabase.cs` | 数据库 + 运行时索引 | `Assets/Scripts/Core/` |
| `GameDatabaseBuilder.cs` | 编辑器自动扫描生成 | `Assets/Scripts/Editor/` |

## 快速开始

```csharp
// 1) 资产继承 IdAsset
public class ItemSO : IdAsset
{
    [SerializeField] private string id;
    public override string Id => id;
}

// 2) 菜单 Tools/Setup/Build Game Database 自动填表

// 3) 存档写 ID，读档反查
data.itemId = slot.item.Id;
var asset = database.Get<ItemSO>(entry.itemId);   // 记得判 null
```

## 核心结论

1. **`JsonUtility` 不能序列化 SO 引用**——存档只能存 ID。
2. **ID 进过存档就不能改**，改名等于老存档丢该项。
3. **空 ID 会污染索引**——生成时直接跳过并警告。
4. **读档反查必须判 null**，旧存档可能引用已删除资产。
