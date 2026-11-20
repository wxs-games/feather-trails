# touch-kit — 手游触屏适配工具包

给 Unity 手游做触屏操控时的一套可复用经验包：**排查手册 + 诊断组件**。
来自一个类塞尔达 2D 手游的真实排障过程，每条都是踩出来的。

位置：`<工程根>/Tools/touch-kit/`（与 `Tools/art-pipeline/` 同级；**不纳入工程 git**，由本工作区（可复用资源库）统一版本化）

## 目录

| 文件 | 作用 |
|---|---|
| `MobileTouchHandbook.md` | **主手册**。8 步流程 + 速查表 + 反面清单 |
| `TouchDiagnostics.cs` | **诊断组件**。可直接拖进任何 Unity 项目，OnGUI 把关键数字画在屏幕上 |

## 怎么用

**做适配** —— 对 AI 说：

> 读 `<本目录>\MobileTouchHandbook.md`，按它执行。

**查问题** —— 把 `TouchDiagnostics.cs` 复制到目标的 `Assets/` 下，在常驻物体上
加一个 `TouchDiagnostics` 组件，出包后截屏读数字。判定表见
`MobileTouchHandbook.md` 第 5.3 节。

> `TouchDiagnostics.cs` 是给目标工程用的**载荷**，不是本工程的运行时脚本。
> 本工程要用就复制到 `Assets/Scripts/UI/`（Unity 不编译 Assets 外的 .cs），
> 用完删掉，别留在发布会版本里。

## 这套工具包的三条核心结论

1. **「单指正常、多指失灵」几乎一定是 UI InputAction 绑定错**，
   不是 Raycaster / CanvasGroup / Layer。查 `.inputactions` 的 `Point` 和 `Click`。
2. **先证明观测手段有效，再信它的结论**。本项目为此写坏过 3 个诊断件，
   每一次都得出过错误结论。
3. **验收必须同时满足** `moving=Y` + `fingers=2` + `CLICK`，
   单指通过不算修好。
