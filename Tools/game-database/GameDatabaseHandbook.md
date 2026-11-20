# 资产数据库手册（Game Database Handbook）

> **使用方式**：项目里要做「存档按 ID 反查 ScriptableObject」时，对 AI 说——
> 「读 `<本文件所在目录>\GameDatabaseHandbook.md`，按它执行」
> 本文件所在目录即工具包根目录，下文称 `KIT_DIR`。
> 位置约定：`<工程根>/Tools/game-database/`，与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
> 不纳入工程 git，由本工作区（可复用资源库）统一版本化。
>
> **这不是管线**：两个运行时代码 + 一个编辑器工具 + 一份手册。

---

## 0. 三十秒判断表

| 症状 | 最可能的根因 | 先查什么 |
|---|---|---|
| 读档后背包/技能全是空的 | 存档里存了对象引用，JSON 读回来是 null | 存档字段是不是 `ScriptableObject` 引用 |
| 读档后某一项丢失，其余正常 | 该资产的 ID 被改过 / 为空 | 资产 `Id` 字段 + 数据库是否收录 |
| 控制台报 `ID 重复` | 两个资产用了同一 ID | 数据库 `BuildIndex()` 的警告 |
| 新加的道具读档读不到 | 数据库没重新生成 | 重跑 `Tools/Setup/Build Game Database` |
| 编辑器里正常，打包后读档失败 | 扫描是编辑器菜单做的，资产没进库 | 检查 `GameDatabase.asset` 的列表是否包含它 |
| 空字符串成了键，取到 null | 空壳资产（字段没填完）进了库 | 生成时的「跳过空 ID 资产」警告 |

---

## Step 1 为什么需要这张表

`JsonUtility` **不能序列化 `ScriptableObject` 引用**。存档里写进去的引用，
读回来要么是 `null`，要么是一个没有数据的空壳。

正确做法是两层：

```
存档：只写字符串 ID        {"itemId":"sword_01","quantity":1}
读档：ID → 资产对象         GameDatabase.Get<ItemSO>("sword_01")
```

数据库就是那张「ID → 资产」的表。它在运行时建索引（字典），
**字典本身不进序列化**——资产在编辑器里配好，索引每次进 Play 重建。

---

## Step 2 安装与接入

复制到工程：

| 文件 | 目标 |
|---|---|
| `IdAsset.cs` | `Assets/Scripts/Core/` |
| `GameDatabase.cs` | `Assets/Scripts/Core/` |
| `GameDatabaseBuilder.cs` | `Assets/Scripts/Editor/`（或 `Assets/Editor/`） |

让你的可存档资产继承 `IdAsset`：

```csharp
[CreateAssetMenu(menuName = "Game/Item")]
public class ItemSO : IdAsset
{
    [SerializeField] private string id;
    public override string Id => id;

    public string displayName;
    public int price;
}
```

> ID 用 `[SerializeField] private string id` + 只读属性暴露，
> 比 `public string id` 更安全（防止运行时被误改）。

---

## Step 3 生成数据库

菜单 **Tools/Setup/Build Game Database**：

1. 扫描工程内所有 `ScriptableObject`，筛出 `IdAsset` 子类
2. 跳过 `Id` 为空的资产并打警告
3. 按 ID 排序写入 `Assets/Settings/GameDatabase.asset`
4. 立刻重建索引，方便直接进 Play 验证

**每次新增/删除/改 ID 的 SO 资产后都要重跑一次。**

---

## Step 4 存档与读档

存档（只写 ID）：

```csharp
data.items.Add(new ItemEntry { itemId = slot.item.Id, quantity = slot.quantity });
```

读档（ID 反查）：

```csharp
var asset = database.Get<ItemSO>(entry.itemId);
if (asset == null)
{
    // 旧存档引用了已删除/改名的资产：跳过并警告，不要静默吞掉
    Debug.LogWarning($"[Load] 道具 ID 不存在：{entry.itemId}");
    continue;
}
```

判据：**读档路径上每一处反查都必须处理 null**。
直接 `database.Get<T>(id).someField` 会在玩家删过资产后崩在读取界面。

---

## Step 5 已知坑（实际踩过）

### 5.1 ID 一旦进过存档就不能改

ID 是存档的唯一锚点。改名 = 老存档全部丢失该项。
需要「换显示名」就改 `displayName`，不要动 `Id`。

### 5.2 空 ID 会污染索引

空字符串作为键不会报错，但：
- 第二次遇到空 ID 时触发「重复」警告
- 反查空串永远拿到第一个空壳资产

原项目里因此加了一条生成期过滤：**技能名称为空或 `maxLevel <= 0` 的空壳资产直接跳过**。
模板把这条泛化为「`Id` 为空即跳过」，并保留警告，方便人工清理。

### 5.3 索引必须在运行时重建

把 `Dictionary` 序列化进资产是无效的（Unity 不序列化字典）。
把索引做成 `static` 又要处理 Domain Reload 关闭时的残留。
模板的做法：索引是实例字段，`BuildIndex()` 幂等，取用时惰性重建。

### 5.4 编辑器扫描 ≠ 运行时可见

`GameDatabaseBuilder` 是编辑器菜单，产出的是资产文件。
如果资产没被保存/没进版本管理，打包后列表就是旧的。
所以生成后必须 `SaveAssets` + `Refresh`，并确认 `GameDatabase.asset` 已提交。

---

## Step 6 不想改继承关系怎么办

已有工程里 SO 类型很多、不想加基类时，保留原结构的「三列表」写法也可以：

```csharp
public List<ItemSO> items;
public List<SkillSO> skills;
public List<QuestSO> quests;

public ItemSO GetItem(string id) { /* 字典反查 */ }
```

代价：每加一种资产类型就要加一个列表 + 一个 `GetX` + 改一次生成器。
**新项目建议直接用 `IdAsset` 泛型版**，一种类型都不用改。

---

## Step 7 反面清单

1. 存档里直接存 `ScriptableObject` 引用
2. 把资产 `name`（文件名）当 ID 用——改文件名就断档
3. 允许空 ID 资产入库
4. 两个资产复用同一 ID（复制粘贴资产时最常见）
5. 读档反查不判 null
6. 新增资产后忘记重跑生成菜单，只在编辑器里「看起来正常」
7. 把运行时字典序列化进资产（Unity 不支持）

---

## 附：本工具包的内容

| 文件 | 作用 | 安装位置 |
|---|---|---|
| `GameDatabaseHandbook.md` | 本手册 | — |
| `README.md` | 快速开始 | — |
| `IdAsset.cs` | 可入库资产基类 | `Assets/Scripts/Core/` |
| `GameDatabase.cs` | 数据库与运行时索引 | `Assets/Scripts/Core/` |
| `GameDatabaseBuilder.cs` | 编辑器扫描生成（载荷） | `Assets/Scripts/Editor/` |

> `IdAsset.cs` / `GameDatabase.cs` 是源码模板，复制进 `Assets/` 即编译；
> `GameDatabaseBuilder.cs` 必须在 `Editor` 目录下，否则打包会因引用 `UnityEditor` 报 CS0234。
