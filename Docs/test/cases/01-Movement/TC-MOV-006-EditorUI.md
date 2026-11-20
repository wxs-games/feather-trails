# 测试用例（Test Case）

## 用例基本信息
| 字段 | 内容 |
|---|---|
| 用例 ID / 标题 | TC-MOV-006-EditorUI / 鼠标点击 UI 不触发地面移动 |
| 模块 / 需求追溯 | 01-Movement / R-MOV-006 的 UI 拦截子项 |
| 优先级 / 类型 | P0 / 功能 |
| 自动化 | 否：Unity 编辑器 Game 视图真实鼠标点击 |
| 前置条件 | Gameplay 场景，临时附加场景含 Canvas、GraphicRaycaster、Button、EventSystem；玩家停止 |
| 测试数据 | Unity 2022.3.62f3c1，Game 视图 1070×602 |
| 作者 / 日期 | Codex / 2026-11-03 |

## 步骤与预期
| # | 操作 | 预期结果 | 实际结果 | 通过 |
|---|---|---|---|---|
| 1 | 记录玩家位置与目标 | 停止，位置和目标一致 | (-6.3329,0,1.1854)，moving=False | [x] |
| 2 | 真实点击红色临时 UI 按钮 | UI 被命中，地面点击不发出 | 选中 `__MovementValidationButton__`、pointerOverUI=True；输入事件记录无新增 | [x] |
| 3 | 复查玩家 | 目标与位置不变，仍 Idle | 位置和目标均 (-6.3329,0,1.1854)，moving=False，idle=True | [x] |

## 预期汇总
点击 UI 时不向地面发送移动目标。

## 实际结果与证据
| 项 | 内容 |
|---|---|
| 执行日期 / 执行人 | 2026-11-03 / Codex |
| 构建/提交 | Unity 编辑器 Play；本工作区无 Git 仓库 |
| 结果 | 通过（编辑器鼠标 UI 拦截子项） |
| 证据 | `Assets/Art/Player/Concept/Movement_Input_Acceptance/UICheck.txt`、`InputTrace.txt`、`UITest_GameView.png` |
| 缺陷 ID | 无 |

## 备注
临时 UI 位于未保存附加场景，退出 Play 后已关闭；未测试 Android 真机触屏或项目正式 UI，因此不代表 TC-MOV-006 整体通过。
