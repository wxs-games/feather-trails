# 10-Pickup 技术设计

> 关联：requirements.md、Docs/gdd.md §三.2
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-03

---

## 1. 系统总览（本模块）

拾取物模块负责经验球、HP 补给的生成、拾取检测、自动销毁、对象池复用。

从 03-Upgrade（经验系统）和 02-Combat（敌人死亡掉落）中抽出，独立职责：谁生成、怎么拾取、什么时候消失。

---

## 2. 架构与类图

```
PickupConfig (ScriptableObject)
  ├─ xpOrbPrefab: GameObject
  ├─ hpOrbPrefab: GameObject
  ├─ autoDespawnTime: float = 5
  ├─ xpOrbAmount: int = 1
  ├─ hpOrbAmount: int = 1
  ├─ hpDropChance: float = 0.05 (5%)

PickupType (枚举)
  ├─ XP
  ├─ HP

Pickup (MonoBehaviour)
  ├─ _type: PickupType
  ├─ _value: int
  ├─ _despawnTimer: float
  ├─ Update(): 倒计时自毁
  ├─ OnTriggerEnter(Collider other): 玩家接触触发拾取
  └─ Despawn(): 自毁并返回对象池

PickupPool (MonoBehaviour, DontDestroyOnLoad)
  ├─ _xpPool: Queue<GameObject>
  ├─ _hpPool: Queue<GameObject>
  ├─ Spawn(PickupType type, Vector3 position): 从对象池获取或实例化
  ├─ Return(GameObject pickup): 返还对象池
  └─ ClearAll(): 清空所有活跃拾取物

IPickup (接口)
  ├─ PickupType Type { get; }
  ├─ int Value { get; }
  ├─ void Despawn()
```

---

## 3. 接口定义

```csharp
public enum PickupType { XP, HP }

public interface IPickup
{
    PickupType Type { get; }
    int Value { get; }
    void Despawn();
}
```

---

## 4. 数据流

### 经验球流程
1. 敌人死亡 → `WaveManager` 或 `CombatController` 通知 `PickupPool.Spawn(PickupType.XP, deathPosition)`
2. 经验球生成 → `Pickup.Update()` 倒计时 5 秒
3. 玩家接触 → `OnTriggerEnter` → `ExperienceController.AddXP(_value)` → `Pickup.Despawn()`
4. 未拾取超时 → `Pickup.Despawn()` 自毁返回对象池

### HP 补给流程
1. 敌人死亡 → 按 `hpDropChance` 概率判定 → `PickupPool.Spawn(PickupType.HP, deathPosition)`
2. 玩家接触 → `CombatController.Heal(_value)`（HP+1，上限 3） → `Pickup.Despawn()`

---

## 5. 配置项（ScriptableObject）

### PickupConfig

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| xpOrbPrefab | GameObject | - | 经验球预制体 |
| hpOrbPrefab | GameObject | - | HP 补给预制体 |
| autoDespawnTime | float | 5 | 拾取物自动消失时间（秒） |
| xpOrbAmount | int | 1 | 每个经验球经验值 |
| hpOrbAmount | int | 1 | 每个 HP 补给恢复值 |
| hpDropChance | float | 0.05 | HP 补给掉落概率（5%） |

---

## 6. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 拾取物预制体未分配 | `Spawn()` 提前返回，记录警告日志 |
| 对象池为空 | 实例化新对象，后续返还对象池复用 |
| 玩家已满 HP 拾取 HP 补给 | 不执行回复，但拾取物仍销毁 |
| 多个拾取物重叠 | 玩家接触最近的一个，其他保留 |
| 游戏切换场景 | `ClearAll()` 清空所有活跃拾取物 |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-03 | 初稿 | 从 03-Upgrade/02-Combat 中抽出独立拾取物模块 |
