# state-machine — 泛型状态机

一个 40 行的泛型状态机：`IState<T>` + `StateMachine<T>`。零 Unity 依赖，纯 C#。

位置：`<工程根>/Tools/state-machine/`（与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
**不纳入工程 git**，由本工作区（可复用资源库）统一版本化）

## 目录

| 文件 | 作用 |
|---|---|
| `StateMachineHandbook.md` | **主手册**：何时用、三条硬性约束、与 Animator 分工、已知坑 |
| `StateMachine.cs` | 状态机本体（复制到 `Assets/Scripts/StateMachine/`） |

## 快速开始

```csharp
// 1) 定义状态
public class IdleState : IState<PlayerController>
{
    public void OnEnter(PlayerController p) => p.anim.Play("Idle");
    public void OnUpdate(PlayerController p)
    {
        if (p.MoveInput.sqrMagnitude > 0.01f) p.Fsm.ChangeState(p.MoveState);
    }
    public void OnExit(PlayerController p) { }
}

// 2) 宿主里持有并驱动
void Awake()  { Fsm = new StateMachine<PlayerController>(this); }
void Start()  { Fsm.ChangeState(IdleState); }
void Update() { Fsm.Tick(); }
```

## 三条硬性约束

1. **状态实例必须无状态**——字段放宿主，否则多单位共享会互相覆盖。
2. **不要在 `OnEnter` 里改状态**——会重入，退出/进入顺序错乱。
3. **同一状态重复切换要短路**——模板已内置，否则动画每帧重置到第 0 帧。
