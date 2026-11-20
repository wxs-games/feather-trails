# 游戏制作流程与门禁总索引（Production Pipeline）

> **用途**：把「概念 → GDD → LDD → 规格 → 开发 → 测试 → 上线」这条**设计文档链**升级为**制作闭环**。
> 每个阶段都必须回答四个问题：输入是什么、做完什么、谁签字、什么算通过。
>
> **用法**：新项目开工第一份读本文件；进入任一阶段前读 `stage-gates.md` 对应门禁；
> 缺产物就从 `Docs/templates/` 复制对应模板填写。**不要跳过门禁，也不要用聊天记录代替文档。**
>
> **定位**：本文件是流程地图，不重复 GDD/TDD/specs 的内容，也不替代各 kit 的操作手册。
>
> **来源**：骨架参考 GDC /《Game Production Handbook》的 stage-gate 实践与
> Claude Code Game Studios（Donchitos）的文档分层，按本仓库 Unity 2021.3 + 2D 移动端情况改写。
>
> **版本**：v1.0（模板） | **最后更新**：{{YYYY-MM-DD}}

---

## 0. 一句话结论

**原流程的终点「版本归档」不是终点，而是下一轮的起点。**
闭环 = 设计链 + 制作管理 + 质量门禁 + 发布归档 + 上线后反馈，五段缺一不可。

## 1. 全流程图

```
G0 立项/概念 → G1 原型/预研 → G2 设计定稿 → G3 规格冻结 → G4 垂直切片
   → G5 Alpha → G6 Beta → G7 发布候选 → G8 上线/归档/复盘
                                              │
        ┌────────────── 反馈边（必须存在）──────┘
        ↓
   试玩/数据/复盘 → 下一版 Concept / 变更单 / 风险登记

并行轨道（不是"穿插"，是持续交付）：
  美术：Art Bible → 资源三表 → 生产/导入 → 验收
  音频：Audio Spec → 合成/采购 → 质检 → 混音
  质量：Test Plan → Test Case → 冒烟/回归 → 验收报告
  合规：评级/隐私/许可/本地化 → G6 前必须清空
```

## 2. 阶段表

| Gate | 阶段 | 核心问题 | 主产物 | 通过标准（摘要） | 主责 |
|---|---|---|---|---|---|
| G0 | 立项 / 概念 | 这个游戏一句话说得清吗？值得做吗？ | Concept One-Pager、竞品/用户假设、范围假设 | 核心循环成立、范围可完成、无致命风险 | 制作人 / 设计 |
| G1 | 原型 / 预研 | 核心动词好玩吗？技术做得出来吗？ | 可玩灰盒、Prototype Flow、技术预研结论、风险登记 v1 | 核心循环可玩、技术风险有结论、产能匹配 | 设计 + 程序 |
| G2 | 设计定稿 | 每一关、每个资源都有规格吗？ | GDD v1.0、LDD 全套、Art Bible、Audio Spec、UX 规格、资产预算 | 所有关卡有 LDD、所有资源有规格、验收标准可测 | 设计 / 美术 / 音频 |
| G3 | 规格冻结 | 每条需求都能排期、能测试吗？ | specs 三件套、Test Plan、Test Case、Task List、生产计划 | DoR 全过、每条需求有验收标准与用例、任务可估时 | 程序 / QA / 制作人 |
| G4 | 垂直切片 | 一个完整关卡能端到端跑通吗？ | 可玩切片构建、管线验证、切片测试报告 | 核心循环 + 美术/音频/UI 全流程跑通、性能达标 | 全组 |
| G5 | Alpha | 功能完整了吗？ | 功能完整构建、缺陷台账、回归结果 | 功能完整、无阻塞缺陷、内容开始冻结 | 程序 / QA |
| G6 | Beta | 内容完整、能交付了吗？ | 内容完整构建、本地化、合规清单、商店素材 | 内容冻结、回归通过、合规全过 | 制作人 / QA |
| G7 | 发布候选 | 这版能发吗？出事能退吗？ | RC 构建、发布检查单、Changelog、归档包 | 发布检查单全过、回滚方案就绪 | 制作人 / 发布 |
| G8 | 上线 / 归档 / 复盘 | 学到了什么？下一版做什么？ | 上线版本、归档索引、试玩报告、复盘报告、下一版输入 | 数据/反馈回收、行动项有主有期、下一版输入成文 | 制作人 / 全组 |

> 详细准入/准出清单见 `stage-gates.md`。Gate 结论只有三种：**通过 / 有条件通过 / 不通过**。

## 3. 三条主线与三条并行轨道

**设计线**：Concept → GDD → LDD → Prototype / UX → Spec
**制作线**：生产计划 → 任务分解 → 开发 → 构建 → 发布
**质量线**：测试计划 → 测试用例 → 冒烟/回归 → 验收 → 发布评审

**并行轨道**（每条都有自己的规格与验收，不要等程序催）：

| 轨道 | 规格产物 | 生产/工具 | 验收 |
|---|---|---|---|
| 美术 | `templates/art-bible.md` | `unity-art-pipeline` 三表 + `README_素材说明.md` | 资源清单完成率、导入参数、包体/内存预算 |
| 音频 | `templates/audio-spec.md` | `unity-audio-synth-kit` 或外部采购 | 事件覆盖率、响度/削顶/循环接缝质检 |
| 合规 | `process/compliance-and-localization.md` | 商店后台、法务确认 | G6 合规清单全过 |
| 本地化 | 同上 + 字符串表 | 翻译/字体/排版 | 文本不溢出、字体覆盖、文化审查 |

## 4. 产物矩阵（唯一真源）

| 产物 | 模板 | 产出阶段 | 更新时机 | 唯一真源 | 维护人 |
|---|---|---|---|---|---|
| 概念一页纸 | `templates/concept-one-pager.md` | G0 | 范围/支柱变化时 | `Docs/concept/` | 设计 |
| GDD | `templates/gdd.md` | G2 | 玩法规则变化时 | `Docs/GDD.md` | 设计 |
| LDD（逐关） | `templates/ldd.md` | G2 | 关卡调整时 | `Docs/ldd/<关卡ID>.md` | 关卡设计 |
| 原型流程 | `templates/prototype-flow.md` | G1~G2 | 流程变化时 | `Docs/ux/prototype-flow.md` | 设计 / UI |
| 界面规格 | `templates/ux-spec.md` | G2 | 动 UI 前 | `Docs/ux/<界面名>.md` | UI / 设计 |
| 美术圣经 | `templates/art-bible.md` | G2 | 风格/资源规范变化时 | `Docs/art/art-bible.md` | 美术 |
| 音频规格 | `templates/audio-spec.md` | G2 | 事件/混音变化时 | `Docs/audio/audio-spec.md` | 音频 |
| 逐功能规格 | `specs/NN-*/requirements.md`、`design.md`、`tasks.md` | G3 | 需求变更时 | `Docs/specs/` | 程序 / 设计 |
| TDD | `TDD.md` | G3 | 架构/技术选型变化时 | `Docs/TDD.md` | 程序 |
| ADR | `adr/0000-template.md` | 随时 | 重大决策时 | `Docs/adr/` | 决策人 |
| 生产计划 | `process/production-plan.md` | G1 起 | 每周/里程碑 | `Docs/process/production-plan.md` | 制作人 |
| 风险登记 | `process/risk-and-change.md` §2 | G1 起 | 每周 | 同上 | 制作人 |
| 评审记录 | `templates/review-record.md` | 每次评审 | 评审当天 | `Docs/reviews/` | 评审主持 |
| 测试计划 | `templates/test-plan.md` | G3 | 范围/环境变化时 | `Docs/test/test-plan.md` | QA |
| 测试用例 | `templates/test-case.md` | G3 起 | 需求变化时 | `Docs/test/cases/` | QA |
| 任务清单 | `templates/task-list.md` | G3 起 | 每日/每周 | `Docs/specs/NN-*/tasks.md` 或 Jira | 制作人 |
| 发布检查单 | `templates/release-checklist.md` | G6~G7 | 每次发版 | `Docs/release/vX.Y.Z/` | 发布 |
| 变更单 | `templates/change-request.md` | 随时 | 变更发生时 | `Docs/changes/` | 提出人 |
| 试玩报告 | `templates/playtest-report.md` | G1/G4/G6 | 每次试玩 | `Docs/playtests/` | 设计 / QA |
| 复盘报告 | `templates/postmortem.md` | G8 | 版本结束后 | `Docs/postmortem/` | 制作人 |

> **唯一真源原则**：同一信息只在一个文件里维护，其他文件用链接引用。
> 例如关卡波次只写在 LDD，GDD 只写"见 `Docs/ldd/L01.md` §4"。

## 5. 门禁怎么执行

每个 Gate 固定三步：

1. **准备证据**：产物按模板填完，版本号/日期写清；缺项列成"未完成清单"。
2. **开评审**：30~60 分钟，逐条对照 `stage-gates.md` 的准出清单；只看看得见的产物，不看口头承诺。
3. **写记录**：用 `templates/review-record.md` 记录结论、问题、行动项、签字。

**结论规则**：

- **通过**：准出清单全过，进入下一阶段。
- **有条件通过**：只允许非阻塞项挂条件；必须写清条件、负责人、截止日，并在下一 Gate 前关闭。
- **不通过**：不得进入下一阶段；列出阻塞项，整改后重审。

**单人项目也要写评审记录**：自己评审自己，至少留下"我检查了哪些项、哪些没过、什么时候补"。没有记录的门禁等于没有门禁。

## 6. 裁剪指南

| 项目规模 | 必做 Gate | 可合并 | 可省略 | 说明 |
|---|---|---|---|---|
| 单人 / 毕设 | G0、G2、G3、G5、G7、G8 | G1 用纸面原型；G4 可并入 G5 | 完整 RACI、正式 CCB | 发布检查单、复盘、合规清单不能省 |
| 2~5 人 | G0~G8 全做 | G1/G4 可合并为一次"原型+切片"评审 | 独立音频评审可并入美术评审 | 评审控制在 1 小时内 |
| 10 人以上 | G0~G8 全做 | 无 | 无 | 加 CCB、RACI、独立 QA/发布角色 |

**裁剪不等于删文档**：可以合并评审、缩短模板，但"产物存在、结论可查"必须保留。

## 7. 建议目录结构

```
Docs/
├─ process/                 # 本目录：流程、门禁、计划、风险、发布、复盘
├─ concept/                 # G0 概念一页纸
├─ ldd/                     # 逐关 LDD
├─ art/                     # Art Bible、资源验收
├─ audio/                   # Audio Spec、混音/质检记录
├─ ux/                      # Prototype Flow、逐屏 ux-spec
├─ specs/                   # 01-Framework / 02-... 三件套
├─ test/                    # 测试计划、用例、回归报告
├─ reviews/                 # 各 Gate 评审记录
├─ changes/                 # 变更单
├─ release/                 # 发布检查单、Changelog、归档索引
├─ playtests/               # 试玩报告
├─ postmortem/              # 复盘
├─ adr/                     # 架构决策记录
├─ templates/               # 所有可复制模板
├─ GDD.md
└─ TDD.md
```

## 8. 给智能体的执行顺序

1. 读本文件与 `stage-gates.md`，确认当前处于哪个 Gate。
2. 对照第 4 节产物矩阵，列出"本 Gate 应有但没有"的文件。
3. 缺什么就从 `Docs/templates/` 复制对应模板，**先填骨架再写内容**；不要凭空新建格式。
4. 不替用户做范围/优先级决策；涉及取舍时按 `AGENTS.md` 的选项推荐规范提问。
5. 做完一个阶段，写 `Docs/reviews/G<N>-<日期>.md`，更新生产计划与风险登记。
6. 发版前必须走 `templates/release-checklist.md`；发版后必须写复盘。
7. 不把聊天记录当文档，不把"口头通过"当门禁通过。

## 9. 常见失败模式

| 失败模式 | 表现 | 纠正 |
|---|---|---|
| 文档链断在开发前 | GDD 很漂亮，Spec 没验收标准 | G3 强制 DoR，缺验收标准不许开工 |
| 评审变成汇报 | 只讲进度，不查产物 | 评审只对照准出清单，逐项打勾 |
| 美术/音频后置 | 程序做完才发现资源规格不对 | G2 必须出 Art Bible / Audio Spec，G3 前对齐 |
| 测试后置 | 开发完才写用例 | G3 同步写 Test Case，用例来自验收标准 |
| 发布靠记忆 | 每次发版都漏场景/签名/版本号 | 用发布检查单，归档留证 |
| 上线即结束 | 没有数据/复盘/下一版输入 | G8 强制复盘，行动项必须有主有期 |
| 变更靠聊天 | 需求改了文档没改 | 走变更单，回写 GDD/TDD/specs/计划 |

## 10. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|---|---|---|---|
| v1.0 | {{YYYY-MM-DD}} | 初稿：九阶段门禁 + 产物矩阵 + 裁剪指南 | 把设计文档链升级为制作闭环 |

## 附录 A：文件清单

### 流程文件（`Docs/process/`）

| 文件 | 用途 |
|---|---|
| `README.md` | 流程总索引、G0~G8 阶段表、产物矩阵、裁剪指南 |
| `stage-gates.md` | 各 Gate 准入/准出、DoR/DoD、评审类型、结论规则 |
| `production-plan.md` | 范围基线、WBS、里程碑、产能、RACI、资产预算、看板 |
| `risk-and-change.md` | 风险登记、评分、复核节奏、变更分级与回写矩阵 |
| `release-and-archive.md` | 版本号、构建清单、归档目录、Changelog、回滚/热修 |
| `liveops-and-retro.md` | 上线指标、反馈分类、试玩、复盘、下一版输入 |
| `compliance-and-localization.md` | 评级、隐私、许可、商店、本地化、无障碍 |

### 模板文件（`Docs/templates/`）

| 文件 | 用途 | 产出阶段 |
|---|---|---|
| `concept-one-pager.md` | HDD / 概念一页纸 | G0 |
| `gdd.md` | GDD 通用模板（实例写 `Docs/GDD.md`） | G2 |
| `prototype-flow.md` | Figma/纸面原型流程与试玩任务 | G1~G2 |
| `ldd.md` | 逐关战斗、节奏、波次、遭遇 | G2 |
| `art-bible.md` | 视觉支柱、色板、角色/场景/UI/VFX、预算 | G2 |
| `audio-spec.md` | 总线、音乐、逐事件音效、质检 | G2 |
| `ux-spec.md` | 逐屏界面规格（已有，本次补上游链接） | G2 |
| `review-record.md` | 设计/美术/音频/技术/测试/发布/复盘评审记录 | 每次评审 |
| `test-plan.md` | 测试策略、环境、进出标准、回归、缺陷分级 | G3 |
| `test-case.md` | 单条用例（前置/步骤/预期/证据） | G3 起 |
| `task-list.md` | 工单字段、看板、Jira/Trello 映射、DoR/DoD | G3 起 |
| `release-checklist.md` | 构建/内容/QA/合规/归档/回滚检查单 | G6~G7 |
| `playtest-report.md` | 试玩目标、任务、观察、发现、行动项 | G1/G4/G6 |
| `postmortem.md` | 目标 vs 实际、根因、行动项、下一版输入 | G8 |
| `change-request.md` | 变更等级、影响分析、决策、回写、回滚 | 随时 |

> 共 7 份流程文件 + 15 份模板（含原有 `ux-spec.md` 与新增 `gdd.md`）。新增项目按 `process/README.md` §4 的产物矩阵取用，不要求一次性全填。

## 附录 B：与原流程的对应关系

| 原流程环节 | 新位置 | 说明 |
|---|---|---|
| HDD / Concept Doc | G0 + `templates/concept-one-pager.md` | 统一为一页纸概念；HDD 若指高层设计，可扩写 §3~§6 |
| GDD | G2 + `GDD.md` | 保留为全局玩法真源 |
| LDD | G2 + `templates/ldd.md` | 逐关/逐章节细化战斗、节奏、波次 |
| Figma 原型 | G1~G2 + `templates/prototype-flow.md` + `ux-spec.md` | 流程图 + 可点击原型 + 逐屏规格 |
| Art Spec | G2 + `templates/art-bible.md` + `unity-art-pipeline` 三表 | 风格/规格决策 + 生产工具 |
| Audio Spec | G2 + `templates/audio-spec.md` + `unity-audio-synth-kit` | 设计规格 + 合成/质检 |
| Spec | G3 + `specs/NN-*` 三件套 | EARS 需求 + 设计 + 任务 |
| 评审环节 | 每个 Gate + `templates/review-record.md` | 设计/美术/音频/技术预研/测试/发布/复盘 |
| TDD | G3 + `TDD.md` | 技术方案，先于开发 |
| Task 任务分解 | G3 + `templates/task-list.md` | 工单字段 + Jira/Trello 映射 |
| 开发实现 | G4~G5 | 垂直切片 → Alpha |
| Test Case | G3 + `templates/test-case.md` | **提前到开发前**，由验收标准生成 |
| QA / 回归 / 验收 | G5~G6 + `templates/test-plan.md` | 测试计划、回归集、缺陷分级 |
| 上线 / 版本归档 | G7~G8 + `process/release-and-archive.md` | 发布检查单、构建清单、归档、回滚 |
| （原流程缺失）上线后反馈 | G8 + `process/liveops-and-retro.md` | 补上闭环的反馈边 |
