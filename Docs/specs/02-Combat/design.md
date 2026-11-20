# 02-Combat 技术设计

> 关联：requirements.md、Docs/gdd.md §三.1、Docs/ldd/wave-survival.md §4  
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-02

---

## 1. 系统总览（本模块）

战斗系统负责主角与敌人之间的攻击、伤害、无敌、死亡逻辑。采用**点击自动攻击**模式：玩家点击某个敌人，主角移动到该敌人附近后自动周期性攻击。

敌人分为三种：小怪 A（直线追击）、小怪 B（跳跃攻击、红色阴影预警）、小怪 C（远程投掷）；Boss 有 3 个阶段技能。

---

## 2. 架构与类图

```
CombatConfig (ScriptableObject)
  ├─ playerDamage: int = 10
  ├─ attackInterval: float = 1.0
  ├─ playerInvincibleDuration: float = 1.0

CombatController (MonoBehaviour, 挂在主角)
  ├─ currentTarget: Enemy
  ├─ attackTimer: float
  ├─ isInvincible: bool
  ├─ invincibleTimer: float
  ├─ Update(): 处理攻击计时器、无敌计时器
  ├─ OnEnemyClicked(Enemy enemy): 设置 currentTarget
  ├─ Attack(): 对 currentTarget 造成 playerDamage 伤害
  ├─ TakeDamage(int amount): 玩家受伤，扣 HP，开启无敌
  └─ Die(): 玩家死亡，触发失败结算

Enemy (MonoBehaviour)
  ├─ enemyType: Enum (A/B/C/Boss)
  ├─ hp: float
  ├─ speed: float
  ├─ attackDamage: int
  ├─ attackInterval: float
  ├─ Update(): 追击玩家、执行攻击逻辑
  ├─ TakeDamage(int amount): 扣血，HP 为 0 时死亡掉落经验球
  └─ Die(): 销毁自身，实例化经验球

Boss (Enemy 继承)
  ├─ phaseThresholds: float[] = {0.7f, 0.4f}
  ├─ currentPhase: int
  ├─ PhaseTransition(): HP 降至阈值时切换阶段，改变攻击模式
```

---

## 3. 接口定义

```csharp
public interface IDamageable
{
    float CurrentHP { get; }
    void TakeDamage(int amount, GameObject instigator);
    bool IsDead { get; }
}

public interface IAttacker
{
    int Damage { get; }
    float AttackInterval { get; }
    void Attack(IDamageable target);
}

public interface IEnemy
{
    EnemyType Type { get; }
    Transform Transform { get; }
}
```

---

## 4. 数据流

### 主角攻击流程
1. 玩家点击敌人 → InputDetector 抛出 OnEnemyClicked → CombatController 设置 currentTarget
2. MovementController 将主角移动到攻击距离（2 单位内）
3. CombatController.Update() 中 attackTimer 到达 attackInterval → 调用 Attack()
4. Attack() 对 currentTarget 调用 TakeDamage(playerDamage)
5. 敌人 HP 为 0 → Enemy.Die() → 实例化经验球 → CombatController 清空 currentTarget

### 玩家受伤流程
1. 敌人接触玩家 → Collision/Overlap 检测 → CombatController.TakeDamage(enemyDamage)
2. 如果 isInvincible 为 false：playerHP -= 1，isInvincible = true，invincibleTimer = 1.0s
3. 如果 playerHP <= 0：CombatController.Die() → 失败结算
4. invincibleTimer 递减，为 0 时 isInvincible = false

### 小怪 B 跳跃攻击
1. 每 3 秒，小怪 B 计算玩家当前位置作为落点
2. 实例化红色阴影预警（持续 1 秒）
3. 1 秒后小怪 B 跳跃到落点，范围伤害 2 点
4. 玩家在阴影内未移开则扣 2 点 HP

---

## 5. 配置项（ScriptableObject）

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| playerDamage | int | 10 | 主角每次攻击伤害 |
| attackInterval | float | 1.0 | 主角攻击间隔（秒） |
| playerInvincibleDuration | float | 1.0 | 玩家受伤无敌时间（秒） |
| attackRange | float | 2.0 | 主角攻击距离 |

| 敌人类型 | HP | 移速 | 攻击伤害 | 攻击间隔 | 特殊能力 |
|----------|----|------|----------|----------|----------|
| 小怪 A | 20 | 3.5 | 1 | 1.0s | 直线追击 |
| 小怪 B | 40 | 3.0 | 2（范围） | 3.0s | 跳跃，红色阴影预警 1s |
| 小怪 C | 60 | 2.5 | 1 | 2.0s | 远程投掷 |
| Boss | 500 | 2.0~3.0 | 阶段差异 | 1.5~2.0s | 3 阶段技能 |

---

## 6. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 点击敌人但敌人已死亡 | 忽略点击，currentTarget 保持不变 |
| 攻击目标移出攻击距离 | 主角自动追击，重新进入攻击距离后继续攻击 |
| 玩家无敌期间受伤 | 忽略伤害，不扣血，不重置无敌计时器 |
| 敌人超出场景边界 | 自动销毁，不计入击杀 |
| Boss 阶段切换 | 播放阶段切换动画，短暂无敌（1 秒），改变攻击模式 |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-02 | 初稿 | 基于 GDD 核心机制与 LDD 战斗规则撰写 |
