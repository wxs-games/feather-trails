# 状态机手册（State Machine Handbook）

> **使用方式**：项目里需要「角色/敌人/UI 流程状态切换」时，对 AI 说——
> 「读 `<本文件所在目录>\StateMachineHandbook.md`，按它执行」
> 本文件所在目录即工具包根目录，下文称 `KIT_DIR`。
> 位置约定：`<工程根>/Tools/state-machine/`，与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
> 不纳入工程 git，由本工作区（可复用资源库）统一版本化。
>
> **这不是管线**，也不是完整框架：只有一个 40 行的泛型状态机 + 用法约束。

---

## 0. 什么时候该用它

| 场景 | 用什么 |
|---|---|
| 角色有 Idle/Move/Attack/Hurt/Dead 等互斥状态 | ✅ 本状态机 |
| 敌人有 Patrol/Chase/Attack/Stunned | ✅ 本状态机 |
| UI 面板有 Opening/Idle/Closing | ✅ 本状态机（或简单 bool） |
| 只是「开/关」两态 | ❌ 用 bool，别上状态机 |
| 需要动画混合树 | ❌ 那是 Animator 的职责，不是逻辑状态机 |

一致性判据：**状态之间互斥、同一时刻只有一个**。若两个状态能同时存在，那是「能力/标记」不是状态。

---

## Step 1 安装

复制 `StateMachine.cs` → `<工程根>/Assets/Scripts/StateMachine/`。

零依赖：`using System;` 之外不引用任何东西，也不需要 MonoBehaviour。

---

## Step 2 定义状态与宿主

状态实现 `IState<T>`，`T` 通常是宿主的 MonoBehaviour 类型：

```csharp
public class PlayerIdleState : IState<PlayerController>
{
    public void OnEnter(PlayerController p) { p.anim.Play("Idle"); }
    public void OnUpdate(PlayerController p)
    {
        if (GameInput.Move.sqrMagnitude > 0.01f) p.Fsm.ChangeState(p.MoveState);
        if (GameInput.AttackPressed)             p.Fsm.ChangeState(p.AttackState);
    }
    public void OnExit(PlayerController p) { }
}
```

宿主持有状态机与状态实例：

```csharp
public class PlayerController : MonoBehaviour
{
    public StateMachine<PlayerController> Fsm { get; private set; }
    public PlayerIdleState IdleState { get; private set; }
    public PlayerMoveState MoveState { get; private set; }

    void Awake()
    {
        Fsm = new StateMachine<PlayerController>(this);
        IdleState = new PlayerIdleState();
        MoveState = new PlayerMoveState();
    }

    void Start() => Fsm.ChangeState(IdleState);
    void Update() => Fsm.Tick();
}
```

---

## Step 3 三条硬性约束

### 3.1 状态实例必须无状态（stateless）

状态对象里**不要放会变的字段**（计时器、目标引用、缓冲输入）。
一旦放进去，多个敌人共享同一实例时会互相覆盖——这类 bug 表现为「只有最后攻击的敌人能打中人」。

要放状态数据，两个选择：
- 放宿主的字段（`p.attackTimer`）
- 每个宿主 `new` 一份状态实例（`new AttackState(this)`）

本项目踩过：把 `attackEnterTime` 放在 `AttackState.Instance` 单例里，
多只敌人同时攻击时计时互相覆盖，看门狗提前触发。

### 3.2 不要在 OnEnter 里改状态（重入）

`ChangeState` 内部正在执行 `OnExit → OnEnter`，
若 `OnEnter` 里又调 `ChangeState`，会形成嵌套切换，退出/进入顺序错乱。

需要「进入后立刻转走」时，记一个标记，在下一帧 `OnUpdate` 里切：

```csharp
public void OnEnter(Host h) { _switchNextFrame = true; }
public void OnUpdate(Host h) { if (_switchNextFrame) { _switchNextFrame = false; h.Fsm.ChangeState(...); } }
```

### 3.3 同一状态重复切换要短路

模板已内置：`if (ReferenceEquals(next, currentState)) return;`

没有这行时，每帧 `ChangeState(SameState)` 会每帧触发 `OnExit/OnEnter`：
- 动画被重置到第 0 帧（永远到不了伤害帧）
- 音效每帧重播
- 状态内计时器永远清零

这与 Animator 的 `Can Transition To Self` 是同一类事故，只是发生在逻辑层。

---

## Step 4 与 Animator 的分工

| 层 | 负责 |
|---|---|
| 逻辑状态机（本包） | 能不能动、能不能攻击、无敌帧、冷却 |
| Animator | 播哪段动画、混合、过渡时长 |

**不要用动画事件驱动逻辑状态切换**（例如「伤害帧事件里再切状态」），
动画事件可能因过渡被跳过，逻辑就会卡死。正确方向是逻辑决定状态、状态通知 Animator。

---

## Step 5 已知坑

1. **状态字段共享**：见 3.1，多单位时最隐蔽
2. **OnEnter 重入**：见 3.2
3. **重复进入**：见 3.3
4. **Tick 调用位置混用**：物理相关状态放 `FixedUpdate` 调 `Tick()`，其余放 `Update`；
   两边都调会让状态每帧跑两次
5. **状态机不处理「全局状态」**：受击/死亡这类要打断一切的状态，在宿主里先判断，
   再决定要不要走状态机（或包一层优先级）
6. **切换时机在物理回调里**：`OnTriggerEnter` 里改状态可能与 `FixedUpdate` 顺序冲突，
   建议记标记、下一帧处理

---

## Step 6 反面清单

1. 把「是否无敌 / 是否霸体」做成状态（它们能和 Move 并存，是标记不是状态）
2. 状态里存计时器，多单位共享同一实例
3. 每帧无条件 `ChangeState` 当前状态
4. 用 Animator 的 `Can Transition To Self` + 逻辑状态机双套驱动同一件事
5. 在 `OnEnter` 里递归切状态
6. 把整个游戏流程（登录/主菜单/战斗）塞进一个状态机却不做状态栈

---

## 附：本工具包的内容

| 文件 | 作用 |
|---|---|
| `StateMachineHandbook.md` | 本手册 |
| `README.md` | 快速开始 |
| `StateMachine.cs` | 泛型状态机（`IState<T>` + `StateMachine<T>`，约 40 行） |

> 这是**源码模板**，不是载荷：复制进 `Assets/` 后由 Unity 正常编译。
