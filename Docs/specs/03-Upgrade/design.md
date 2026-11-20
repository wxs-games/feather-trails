# 03-Upgrade 技术设计

> 关联：requirements.md、Docs/gdd.md §三.2、Docs/ldd/wave-survival.md §4  
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-02

---

## 1. 系统总览（本模块）

升级系统负责经验获取、等级提升、技能选择。采用**经验球拾取 + 全屏暂停选技能**模式：击杀敌人掉落经验球，拾取后经验条增加，达到阈值时游戏暂停并弹出选技能界面，选完继续。

---

## 2. 架构与类图

```
UpgradeConfig (ScriptableObject)
  ├─ baseXPRequired: int = 10
  ├─ xpMultiplier: float = 1.5
  ├─ skillPool: SkillData[] (5 个技能)

SkillData (ScriptableObject)
  ├─ skillId: string
  ├─ skillName: string
  ├─ description: string
  ├─ icon: Sprite
  ├─ Apply(): 技能效果委托

ExperienceController (MonoBehaviour, DontDestroyOnLoad)
  ├─ currentXP: int
  ├─ currentLevel: int
  ├─ xpRequired: int
  ├─ AddXP(int amount): 增加经验，检查升级
  ├─ OnLevelUp(): 游戏暂停，抛出 OnLevelUpRequested

UpgradeUI (MonoBehaviour, 全屏界面)
  ├─ 显示 3 个技能选项卡
  ├─ 玩家点击后应用技能，关闭界面，恢复游戏
```

---

## 3. 接口定义

```csharp
public interface ISkill
{
    string Id { get; }
    string Name { get; }
    string Description { get; }
    Sprite Icon { get; }
    void Apply(GameObject player);
}

public interface IExperienceSystem
{
    int CurrentLevel { get; }
    int CurrentXP { get; }
    int XPRequired { get; }
    event Action OnLevelUp;
    void AddXP(int amount);
}
```

---

## 4. 数据流

1. 敌人死亡 → 实例化经验球（1~3 个）→ 玩家拾取 → ExperienceController.AddXP(amount)
2. currentXP >= xpRequired → currentLevel++，xpRequired = baseXPRequired * (xpMultiplier)^(level-1)
3. Time.timeScale = 0 → UpgradeUI 显示，从 skillPool 随机抽取 3 个不同技能
4. 玩家点击技能 → ISkill.Apply(player) → UpgradeUI 关闭 → Time.timeScale = 1 → 游戏继续

---

## 5. 配置项（ScriptableObject）

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| baseXPRequired | int | 10 | 第 1 级升级所需经验 |
| xpMultiplier | float | 1.5 | 每级经验需求倍数 |

### 5 个技能数据

| 技能 ID | 名称 | 效果 |
|---------|------|------|
| SKL-ATTACK_SPEED | 攻速 | 战斗间隔 × 0.85（攻速 +15%） |
| SKL-ATTACK_RANGE | 攻击范围 | 攻击距离 +1.0 |
| SKL-MOVE_SPEED | 移动速度 | 移动速度 +1.0 |
| SKL-MULTI_SHOT | 多发子弹 | 每次攻击额外发射 1 发 |
| SKL-HEAL | 生命回复 | HP +1（上限 3） |

---

## 6. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 技能池不足 3 个 | 显示所有可用技能（目前 5 个，不存在不足情况） |
| 同一技能重复选取 | 允许叠加（如攻速可多次选，间隔继续 ×0.85） |
| 生命回复时 HP 已满 | 不执行回复，但仍算选完一个技能，界面关闭 |
| 升级时敌人正在攻击 | 游戏已暂停，敌人逻辑不执行，无伤害 |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-02 | 初稿 | 基于 GDD 进阶系统撰写 |
