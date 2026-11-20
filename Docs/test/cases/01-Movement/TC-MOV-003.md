# 测试用例（Test Case）

## 用例基本信息
| 字段 | 内容 |
|---|---|
| 用例 ID | TC-MOV-003 |
| 标题 | 白盒场景点击后到达目标并进入 Idle |
| 模块/Epic | 01-Movement |
| 需求追溯 | `Docs/specs/01-Movement/requirements.md` R-MOV-003 |
| 优先级 / 类型 | P0 / 功能 |
| 自动化 | 否：Unity 编辑器 Game 视图真实鼠标输入及 MCP 只读检查 |
| 前置条件 | 已保存 Gameplay 场景；玩家、输入、地面碰撞体和相机目标已连接 |
| 测试数据 | Gameplay_CombatConfig 默认值，Unity 2022.3.62f3c1，编辑器 Game 视图 16:9 |
| 作者/日期 | Codex / 2026-11-03 |

## 步骤与预期
| # | 操作 | 预期结果 | 实际结果 | 通过 |
|---|---|---|---|---|
| 1 | 进入 Gameplay 的 Play 模式 | 输入实例存在，玩家订阅点击，相机目标指向玩家 | subscribed=True，target=True，配置均非空 | [x] |
| 2 | 鼠标点击 Game 视图地面 | 输入发出目标，主角向目标移动 | 玩家从原点到 (13.645,0,4.296)；目标相同 | [x] |
| 3 | 等待到达 | 距离目标 ≤0.1 且停止，进入 Idle | 距离 0.000，IsMoving=False，MoveSpeed=0，Idle=True | [x] |
| 4 | 再点击另一地面位置 | 玩家前往新位置并停止 | 到达 (47.945,0,25.930)，目标相同，Idle=True | [x] |

## 预期汇总
主角停止在地面目标附近，停止后播放 Idle。

## 实际结果与证据
| 项 | 内容 |
|---|---|
| 执行日期 / 执行人 | 2026-11-03 / Codex |
| 构建/提交 | Unity 编辑器 Play；本工作区无 Git 仓库 |
| 结果 | 通过（编辑器鼠标、到达与停止专项） |
| 证据 | `Assets/Art/Player/Concept/Gameplay_Whitebox_Acceptance/Gameplay_CurrentGameView.png`；G4 评审 §11 |
| 缺陷 ID | 初始化顺序问题已修复，详见 G4 评审 §11 |

## 备注
- 未测 0.2 秒响应、移动中再次点击、Android 真机触屏或 UI 拦截；不能由本次结果推断 TC-MOV-001/002/006 全通过。
- 竖屏截图是同一场景相机渲染到 1080×1920 的 RenderTexture；编辑器 Game 视图实际为 1070×602。
