# 09-EnemyAI 技术设计

> 关联：requirements.md、Docs/gdd.md §三.1
> 版本：v1.1 | 状态：草稿 | 日期：2026-11-04

---

## 1. 系统总览（本模块）

敌人 AI 模块负责所有敌人（小怪 A/B/C、Boss）的行为决策与执行：追击、跳跃攻击、远程投掷、阶段切换。

从 02-Combat 中抽出，独立职责：Combat 负责伤害与生命值，EnemyAI 负责“行怎么做”。

---

## 2. 架构与类图

```
EnemyAIConfig (ScriptableObject)
  ├─ chaseSpeed: float = 3.5
  ├─ turnSpeed: float = 8
  ├─ chaseStopDistance: float = 2.0   （追击停止，原地准备跳跃）
  ├─ jumpInterval: float = 3.0
  ├─ jumpDistance: float = 2.2        （必须与跳跃动画自带位移一致）
  ├─ jumpRadius: float = 1.5          （与落点预警圈半径一致）
  ├─ jumpDamage: int = 2
  ├─ takeoffTime: float = 0.60        （起跳：显示落点预警圈）
  ├─ landTime: float = 1.333          （落地：结算范围伤害）
  └─ clipLength: float = 1.6          （动作总时长）

EnemyState (枚举)
  ├─ Idle
  ├─ Chasing
  ├─ Jumping
  ├─ Throwing
  ├─ Dead

EnemyAIController (MonoBehaviour, 挂在敌人对象；承担本节 EnemyAI 的设计职责)
  ├─ _enemyType: EnemyType
  ├─ _currentState: EnemyState
  ├─ _target: Transform (玩家)
  ├─ _config: EnemyAIConfig
  ├─ _warnFx: LandingWarnFxView（落点预警特效）
  ├─ Update(): 状态机更新，根据当前状态执行行为
  ├─ SetTarget(Transform target): 设置追击目标
  ├─ BeginJump(): 记录落点、播放跳跃动画
  ├─ ApplyLandingDamage(): 落地范围伤害（OverlapSphereNonAlloc + IDamageable）
  └─ OnThrowProjectile(): 发射远程投射物（T-AI-005 待实现）

BossAI (继承 EnemyAIController，T-AI-006 待实现)
  ├─ _phaseThresholds: float[] = {0.7f, 0.4f}
  ├─ _currentPhase: int
  ├─ PhaseTransition(): HP 降至阈值时切换阶段
  └─ PhaseAttackPattern(): 根据当前阶段选择攻击模式

IEnemyAI (接口)
  ├─ EnemyType Type { get; }
  ├─ EnemyState CurrentState { get; }
  ├─ void SetTarget(Transform target)

模块依赖（2026-11-04 实现）
  ├─ CasualPrototype.Combat：IDamageable / PlayerHealth / EnemyHealth
  └─ CasualPrototype.Core：LandingWarnFxView（落点预警特效）
```

---

## 3. 接口定义

```csharp
public enum EnemyType { A, B, C, Boss }

public enum EnemyState { Idle, Chasing, Jumping, Throwing, Dead }

public interface IEnemyAI
{
    EnemyType Type { get; }
    EnemyState CurrentState { get; }
    void SetTarget(Transform target);
}
```

---

## 4. 数据流

### 小怪 A（直线追击）
1. `Update()` → `CurrentState = Chasing`
2. 每帧计算向量 `target.position - transform.position`
3. `transform.position += direction.normalized * chaseSpeed * Time.deltaTime`
4. 面向玩家方向旋转

### 小怪 B（跳跃攻击，2026-11-04 实装并验证）
1. `Update()` → Chasing 状态：朝玩家追击，距离小于 chaseStopDistance 时原地准备
2. 跳跃计时器 ≥ jumpInterval → `CurrentState = Jumping`，`BeginJump()`
3. `BeginJump()`：落点 = 起跳点 + 朝向玩家 × jumpDistance（2.2m，与动画自带位移一致）；播放跳跃动画（Play "JumpAttack"）
4. 起跳瞬间（takeoffTime = 0.60s）→ 在落点显示填充倒计时预警圈，时长 = 滞空时长（landTime − takeoffTime = 0.733s）
5. 落地瞬间（landTime = 1.333s）→ `ApplyLandingDamage()`：落点半径 jumpRadius 内所有 IDamageable 扣 jumpDamage（2 点）
6. 动作播完（clipLength = 1.6s）→ transform 对齐到落点、关闭动画 → `CurrentState = Chasing`
7. 跳跃期间不移动 transform，模型位移由动画骨骼承担，保证视觉与逻辑落点一致

### 小怪 C（远程投掷，T-AI-005）
> **外观（2026-11-05 用户确认）**：**会扔椰子的白猩猩**；本体白色，`#2196F3` 蓝色保留为配饰/工装色。视觉规格真源见 `Docs/art/art-bible.md` §4.2。
1. `Update()` → 计时器累加
2. 计时器 ≥ throwInterval → `CurrentState = Throwing`
3. 朝玩家方向发射远程投射物（视觉上为**椰子**）
4. 投射物命中玩家 → 扣 1 HP
5. → `CurrentState = Chasing`

**实现状态（2026-11-05 核实）**：代码已完成并编译通过——`EnemyAIController.BeginThrow/TickThrowing/FireProjectile`、`EnemyProjectile`（SphereCast 零 GC 命中）、`EnemyProjectilePool`（对象池）。⚠️ 仅编辑器内代码就位，**尚无小怪 C 的 prefab 与美术资产**，未做 Play 实测。

### Boss（3 阶段，T-AI-006 待实现）
1. 阶段 1（HP 100%~70%）：直线追击 + 普通攻击
2. 阶段 2（HP 70%~40%）：移速增加，攻击间隔缩短
3. 阶段 3（HP<40%）：范围技能 + 召唤小怪
4. 每阶段切换时短暂无敌 1 秒

---

## 5. 配置项（ScriptableObject）

### EnemyAIConfig

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| chaseSpeed | float | 3.5 | 敌人追击速度（单位/秒） |
| turnSpeed | float | 8 | 转向插值系数 |
| chaseStopDistance | float | 2.0 | 追击停止距离（米） |
| jumpInterval | float | 3.0 | 小怪 B 跳跃间隔（秒） |
| jumpDistance | float | 2.2 | 单次跳跃水平距离（米），必须与动画自带位移一致 |
| jumpRadius | float | 1.5 | 落地范围伤害半径（米），与预警圈半径一致 |
| jumpDamage | int | 2 | 落地范围伤害点数 |
| takeoffTime | float | 0.60 | 起跳时刻（秒，来自 v09 动画曲线分析） |
| landTime | float | 1.333 | 落地时刻（秒，来自 v09 动画曲线分析） |
| clipLength | float | 1.6 | 跳跃动作总时长（秒） |
| throwInterval | float | 2.0 | 小怪 C 投掷间隔（秒，T-AI-005 待实现） |

---

## 6. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 目标（玩家）为 null | 敌人停止追击，保持当前位置 |
| 敌人死亡 | `CurrentState = Dead`，停止所有 AI 逻辑 |
| Boss 阶段切换 | 短暂无敌 1 秒，不响应玩家攻击 |
| 敌人超出场景边界 | 自动销毁，不计入击杀 |
| 同一帧多个状态切换 | 按优先级：Dead > Jumping > Throwing > Chasing |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-03 | 初稿 | 从 02-Combat 中抽出独立敌人 AI 模块 |
| v1.1 | 2026-11-04 | 类名同步为 EnemyAIController；跳跃参数改为与 v09 动画时序对齐（takeoffTime/landTime/clipLength）；新增 chaseStopDistance、jumpDistance、jumpRadius、jumpDamage；小怪 B 数据流按实装更新 | T-AI-001~004 实现并实测通过（见 G4 评审第 31 节），回写真源保持设计与代码一致 |
## 小怪身体间距

追击移动按实体胶囊的水平半径计算连续轨迹，遇到同伴时沿接触处切线选可走方向，并继续做石头检测。波次刷怪会绕刷新环尝试空位。牛头人先锁定无重叠的预警落点并保留空间，触地时碰撞体随落点对齐。

