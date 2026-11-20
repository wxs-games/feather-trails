# quest-kit — 任务系统

四态任务流转 + 目标进度 + 历史击杀回补 + 存档，外部依赖全部走适配层。

位置：`<工程根>/Tools/quest-kit/`（与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
**不纳入工程 git**，由本工作区（可复用资源库）统一版本化）

## 目录

| 文件 | 作用 |
|---|---|
| `QuestHandbook.md` | **主手册**：四态模型、接线、历史击杀回补、坑、反面清单 |
| `QuestSO.cs` | 任务资产 + 目标 + 枚举 |
| `QuestManager.cs` | 状态流转、进度、存档 |
| `QuestHooks.cs` | 适配层（默认空实现，可独立编译） |
| `QuestSaveData.cs` | 存档结构（平行列表） |
| `QuestBannerUI.cs` | 可选：接取/完成/交付横幅 |
| `QuestLogUI.cs` | 可选：任务日志面板 |
| `optional/QuestSaveParticipant.cs` | 可选：接入注册表式 SaveSystem（需先装 `unity-save-system-kit`） |

## 快速开始

```csharp
// 1) 所有文件复制到 Assets/Scripts/Quest/，QuestManager 挂常驻根对象

// 2) 赋值适配层（不赋值也能跑，只是没有奖励/音效/条件）
QuestHooks.GrantGold        = n => InventoryManager.Instance.AddGold(n);
QuestHooks.GrantExp         = n => ExpManager.Instance.GainExperience(n);
QuestHooks.OnQuestCompleted = q => SoundManager.Instance.PlayQuestComplete();
QuestHooks.CheckCondition   = DialogManager.CheckCondition;

// 3) 转发游戏事件
EnemyHealth.OnMonsterDefeated += (id, exp) => QuestManager.Instance.NotifyMonsterDefeated(id);
Loot.OnItemLooted             += (item, qty) => QuestManager.Instance.NotifyItemLooted(item.Id, qty);

// 4) 接取 / 交付
QuestManager.Instance.AcceptQuest(quest);
QuestManager.Instance.DeliverQuest(quest);
```

## 最重要的一条

**先杀光敌人再接任务**会让进度永久卡 0/N——
`_killTotals` 全局累计 + 接取时回补，是唯一能同时满足两条路径的解法。
