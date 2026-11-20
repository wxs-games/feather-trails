# 任务系统手册（Quest Handbook）

> **使用方式**：项目需要「接任务 → 推进度 → 完成 → 交付领奖」时，对 AI 说——
> 「读 `<本文件所在目录>\QuestHandbook.md`，按它执行」
> 本文件所在目录即工具包根目录，下文称 `KIT_DIR`。
> 位置约定：`<工程根>/Tools/quest-kit/`，与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
> 不纳入工程 git，由本工作区（可复用资源库）统一版本化。
>
> **这不是管线**：任务管理器 + 数据资产 + 适配层 + 两个可选 UI + 一份手册。

---

## 0. 三十秒判断表

| 症状 | 最可能的根因 | 先查什么 |
|---|---|---|
| 先杀光敌人再接任务，任务永远卡 0/N | 没做历史进度回补 | `BackfillProgressFromHistory` |
| 击杀一次进度 +2 | 静态事件重复订阅 | `OnEnable/OnDisable` 是否成对 |
| 任务完成了但不弹「可交付」 | 完成条件谓词没满足 / 没调用评估 | `IsCompletionReached` 的 `completionConditionId` |
| 交付了但没拿到奖励 | 奖励走的是空钩子 | `QuestHooks.GrantGold/GrantExp` 是否赋值 |
| 读档后任务全变未接 | 存档没存 `QuestsData` / ID 校验把任务全跳过 | `QuestExists` 钩子与存档段 |
| UI 打开时动画不播 | 面板把 `timeScale` 设成 0，动画用了 scaled 时间 | 改用 `unscaledDeltaTime` |
| 任务日志里目标是 `KillEnemy enemy_01` | `displayText` 没填 | 资产上的目标描述字段 |

---

## Step 1 四态模型

```
NotAccepted ──接取──> InProgress ──目标达成──> Completed ──交付──> Delivered
```

| 状态 | 含义 | 谁能进来 |
|---|---|---|
| `NotAccepted` | 未接 | 初始值 |
| `InProgress` | 进行中，进度在累加 | `AcceptQuest()` |
| `Completed` | 已完成、待交付（不是终点） | 目标全达成 + 完成条件为 true |
| `Delivered` | 已交付、奖励已发 | `DeliverQuest()` |

**`Completed` 必须单独存在**：玩家完成目标后往往还要回去找 NPC 交付，
如果把「达成」和「交付」合成一步，剧情上就没有回访环节了。

---

## Step 2 安装与接线

复制到工程：

| 文件 | 目标 |
|---|---|
| `QuestSO.cs` / `QuestSaveData.cs` / `QuestHooks.cs` / `QuestManager.cs` | `Assets/Scripts/Quest/` |
| `QuestBannerUI.cs` / `QuestLogUI.cs`（可选） | `Assets/Scripts/Quest/` |

`QuestManager` 挂到常驻根对象（随 `DontDestroyOnLoad` 存活），在 Inspector 里把任务资产拖进 `quests` 列表。

### 2.1 赋值适配层（必须）

```csharp
void Awake()
{
    QuestHooks.CheckCondition    = DialogManager.CheckCondition;
    QuestHooks.RegisterCondition = DialogManager.RegisterCondition;
    QuestHooks.RegisterAction    = DialogManager.RegisterAction;

    QuestHooks.GrantGold        = n => InventoryManager.Instance.AddGold(n);
    QuestHooks.GrantExp         = n => ExpManager.Instance.GainExperience(n);
    QuestHooks.OnQuestCompleted = q => SoundManager.Instance.PlayQuestComplete();
    QuestHooks.IsGoldItemId     = id => Database.Get<ItemSO>(id)?.isGold ?? false;
    QuestHooks.QuestExists      = id => Database.Get<QuestSO>(id) != null;
}
```

不赋值也能跑：所有钩子默认是空操作（`CheckCondition` 恒 true）。
适合先把任务流程跑通，再接表现与奖励。

### 2.2 转发游戏事件（必须）

任务系统不认识你的敌人/掉落类，需要你转发：

```csharp
// 敌人死亡（在订阅方 Start/OnEnable 里）
EnemyHealth.OnMonsterDefeated += (enemyId, exp)
    => QuestManager.Instance.NotifyMonsterDefeated(enemyId);

// 拾取
Loot.OnItemLooted += (item, qty)
    => QuestManager.Instance.NotifyItemLooted(item.Id, qty);
```

**转发方负责退订**。静态事件重复订阅会让一次击杀计两次，
表现为「要求 3 只，杀 2 只就完成」。

---

## Step 3 目标推进

任务目标目前支持两类：

| 类型 | `targetId` 含义 | 触发来源 |
|---|---|---|
| `KillEnemy` | 敌人稳定 ID | `NotifyMonsterDefeated` |
| `CollectItem` | 道具稳定 ID | `NotifyItemLooted` |

新增类型（如 `ReachLocation`）：

1. `QuestObjectiveType` 加枚举
2. 加一个 `NotifyReachLocation(string zoneId)`（内部调 `AdvanceObjectives`）
3. 在目标达成判定处复用现有逻辑

进度**只增不减、到达 `requiredCount` 即封顶**，不会因为多杀而溢出。

---

## Step 4 接取 / 完成 / 交付

```csharp
// 接取（通常由对话 action 触发）
QuestManager.Instance.AcceptQuest(quest);

// 交付（目标达成后再触发）
QuestManager.Instance.DeliverQuest(quest);
```

- `AcceptQuest`：状态必须为 `NotAccepted`，且 `acceptConditionId` 成立
- `DeliverQuest`：状态必须是 `Completed`，否则警告并返回
- 奖励只在 `DeliverQuest` 发一次，重复调用无效（状态已不是 `Completed`）

### 对话系统联动约定

`QuestManager` 启动时向条件/动作注册表写入这些键：

| 键 | 类型 | 含义 |
|---|---|---|
| `quest.notaccepted.<id>` | 条件 | 未接且接取条件满足 |
| `quest.inprogress.<id>` | 条件 | 进行中且未达成 |
| `quest.completed.<id>` | 条件 | 已完成待交付 |
| `quest.delivered.<id>` | 条件 | 已交付 |
| `quest.accept.<id>` | 动作 | 接取 |
| `quest.deliver.<id>` | 动作 | 交付 |

如果你的对话系统不是「条件/动作 ID 注册表」，直接调 `GetState` / `AcceptQuest` / `DeliverQuest` 即可。

---

## Step 5 存档

```csharp
// 存档
data.quests = QuestManager.Instance.ExportSaveData();

// 读档
QuestManager.Instance.ImportSaveData(data.quests);
```

`JsonUtility` 不能序列化 `Dictionary`，所以导出时转成平行列表：

```
states:     [ {questId, stateValue}, ... ]
progress:   [ {questId, objectiveProgress[]}, ... ]
killTotals: [ {enemyId, count}, ... ]
```

**老存档兼容**：没有 `killTotals` 字段时，导入会用任务进度反推一个下界，
避免读档后接任务无法回补进度。

---

## Step 6 已知坑（全部实际踩过）

### 6.1 先杀光再接任务 → 永久卡 0/N（最重要）

原始实现只在「任务已接取」时才累加击杀。玩家先把敌人清完再接任务：
接取瞬间进度清零，而此后再无击杀事件 → 永远 0/N，任务无法交付。

修法两层：

1. **全局累计击杀数**（`_killTotals`，不区分是否接任务）
2. **接取时回补**（`BackfillProgressFromHistory`），回补后若已达标，
   同一次调用里直接翻 `Completed`，玩家找 NPC 说话即可交付

语义要统一成**累计击杀量**，不能是「接取前击杀量」——
否则「接任务→杀够」和「先杀光→接任务」两条路径会算出不同进度。

### 6.2 一次击杀计两次

静态事件（`OnMonsterDefeated`）在 `OnEnable` 订阅、`OnDisable` 退订。
重复订阅不会报错，只会让每次击杀回调两遍 → 进度翻倍。

### 6.3 完成音/飘字放错时机

放在 `AcceptQuest` 或 `DeliverQuest` 里都会漏掉「先杀光再接任务」这条路径。
正确位置是**状态真正翻成 `Completed` 的那一刻**（`EvaluateCompletion`）。

### 6.4 货币被当成收集目标

`NotifyItemLooted` 默认会把金币也算进 `CollectItem`。
用 `QuestHooks.IsGoldItemId` 过滤，或在转发处就不转发货币。

### 6.5 UI 动画用 scaled 时间

任务接取/交付通常发生在对话中，此时 `timeScale = 0`。
横幅动画必须用 `Time.unscaledDeltaTime`，否则永远停在第一帧。

### 6.6 `Completed` 与 `Delivered` 混用

把「目标达成」直接写成 `Delivered` 会跳过交付环节：
玩家没见到 NPC、奖励也没在剧情节点发，体验上是断的。
除非你的设计就是「达成即结算」，否则保留四态。

---

## Step 7 反面清单

1. 只在「进行中」累加进度，不做历史回补
2. 用敌人 `name`（GameObject 名）当 `targetId`——改名/复制就断
3. 静态事件订阅不退订
4. 完成表现放在接取或交付，而不是状态翻转那一刻
5. 金币不加过滤，混进收集目标
6. 读档不做 ID 校验，删过的任务资产变成幽灵状态
7. UI 动画用 scaled 时间，面板一暂停就不动
8. 把 `Completed` 和 `Delivered` 合并，丢失回访剧情

---

## 附：本工具包的内容

| 文件 | 作用 |
|---|---|
| `QuestHandbook.md` | 本手册 |
| `README.md` | 快速开始 |
| `QuestSO.cs` | 任务资产 + 目标 + 四态枚举 |
| `QuestManager.cs` | 状态流转、进度、回补、存档 |
| `QuestHooks.cs` | 与外部系统的唯一耦合面（默认空实现） |
| `QuestSaveData.cs` | 可序列化的平行列表结构 |
| `QuestBannerUI.cs` | 可选：接取/完成/交付横幅（零依赖、运行时生成 UI） |
| `QuestLogUI.cs` | 可选：任务日志面板（开关/互斥/字体均可注入） |

> 全部是**源码模板**，复制进 `Assets/` 后由 Unity 编译。
> 本包不引用任何工程专有类型，可独立编译；挂上 `QuestManager` 就能空跑四态流转。
