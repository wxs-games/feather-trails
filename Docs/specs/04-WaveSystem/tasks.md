# 04-WaveSystem 任务清单

> 关联：requirements.md、design.md  
> 版本：v1.1 | 日期：2026-11-05（v1.0 为 2026-11-02 旧规划，含 Boss/无限循环/300 秒通关，均被 CR-20261104-01 取代）

---

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|----|------|------|------|--------|------|--------|------|----------|------|
| T-WAV-001 | 04-WaveSystem | 创建 WaveConfig 与 WaveData SO 资产 | 功能 | P0 | 4h | | | 第 1~3 波数据配置正确 | 完成（实现为单一 `WaveSystemConfig` SO：`_waves` 内嵌 `WaveEntry{CountA,CountB,CountC}`，4 波数据与 R-WAV-001~004 一致；未拆 WaveConfig+WaveData 两资产，属实现简化）。资产：`Assets/Scripts/Settings/Gameplay_WaveSystemConfig.asset` |
| T-WAV-002 | 04-WaveSystem | 实现 WaveManager，波次触发与清完检测 | 功能 | P0 | 8h | | T-WAV-001, T-COM-003 | 第 1~3 波按顺序触发，清完后 5 秒空档 | 完成（类名 `WaveSystemController`；**「清完检测/5 秒空档」按 CR-20261104-01 废除**，改为每 15 秒按时间自动推进、不清场也推进，见 R-WAV-005）。代码：`Assets/Scripts/WaveSystem/WaveSystemController.cs` |
| T-WAV-003 | 04-WaveSystem | 实现 EnemySpawner，敌人与 Boss 实例化 | 功能 | P0 | 6h | | T-WAV-002 | 敌人从场景边缘出生，Boss 从中央出生 | 完成（生成逻辑并入 `WaveSystemController`：按 0.15 秒间隔逐个生成、玩家周围半径 14m 环形随机点；**Boss 部分取消**（CR）。「场景边缘」细化为环形随机，半径可配） |
| T-WAV-004 | 04-WaveSystem | 实现无限循环，每波 +3 敌人，血量 +20% | 功能 | P1 | 6h | | T-WAV-002 | Boss 死亡后第 4 波 12 个敌人，血量 +20% | ❌ **取消**（CR-20261104-01：玩家不攻击无法清场/击杀 Boss，60 秒生存制取代无限循环；保留为 CR 备选方案 B） |
| T-WAV-005 | 04-WaveSystem | 实现同屏敌人上限 20 只 | 功能 | P2 | 4h | | T-WAV-003 | 敌人数量达到 20 只后新敌人排队 | 代码完成（达到上限时生成请求**丢弃**，R-WAV-006 允许「丢弃或排队」；⚠️ 实测中因水牛落地伤害使敌人减员、存活数未触及 20，上限路径未被实测触发，待压测） |
| T-WAV-006 | 04-WaveSystem | 实现生存 5 分钟通关判定 | 功能 | P0 | 4h | | | 计时器达到 300 秒显示胜利界面 | 完成（**300 秒改为 60 秒**（CR-20261104-01）；满 60 秒触发 `OnSurvived`，实测「生存满 60 秒，判定过关」日志 + HUD「生存成功！」截图） |
| T-WAV-007 | 04-WaveSystem | 编写 TC-WAV-001~007 测试用例并执行 | 测试 | P0 | 4h | | T-WAV-004 | 所有测试用例通过 | 部分完成（Play 实测覆盖：第 1 波 3A、15/30/45 秒三波按构成生成、60 秒胜利、玩家死亡失败——失败与胜利两链路均有日志与截图；⚠️ `Docs/test/` 下正式用例文件未落盘；同屏上限未触发） |
| T-WAV-008 | 04-WaveSystem | 修复第三关遗迹守卫的登场和再次入镜 | 功能 | P1 | 2h | Codex | T-WAV-002 | 第 4 波能在外围遇到守卫，离屏后重新出现，红圈与结算通过回归 | 完成（TC-WAV-008） |
| T-WAV-009 | 04-WaveSystem | 接入守卫首次登场短片 | 功能 | P1 | 2h | Codex | T-WAV-008 | 第 4 波一局播一次，战斗暂停，播完与超时均能恢复 | Unity 编辑器验证（TC-WAV-009） |
| T-WAV-010 | 04-WaveSystem | 形成守卫一对一领域 | 功能与测试 | P1 | 3h | Codex | T-WAV-009 | 无小怪和残留弹幕，边界限制移动，红圈与结算正常 | Unity 编辑器验证（TC-WAV-010） |
| T-WAV-011 | 04-WaveSystem | 强化守卫砸击并增加裂地直线和外环震荡 | 玩法/测试 | P1 | 3h | Codex | T-WAV-010 | 三招依次循环；危险区和扣血规则一致，正确走位可以躲避 | 编辑器通过（TC-WAV-011） |
