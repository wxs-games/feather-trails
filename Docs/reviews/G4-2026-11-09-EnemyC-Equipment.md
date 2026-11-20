# 评审记录：小怪 C 装备低模化（v06test）

## 0. 基本信息

| 字段 | 内容 |
|---|---|
| 评审 ID | `REV-G4-20261109-ENEMYC-EQUIP` |
| 评审类型 | 美术资产 + 技术预研（导出/导入链路） |
| 日期 | 2026-11-09 |
| 主持人 / 记录人 | AI |
| 参与人（角色） | 项目负责人（用户）；AI（建模脚本、烘焙、导出、Unity 验证） |
| 被评审产物 | `Assets/Art/Enemies/EnemyC/OptimizedGorilla_v06test/`（FBX、`Tex/*.png`、`equipment_build_report.json`、`EnemyC_Gorilla_Body.mat`） |
| 评审范围 | 背心 / 腰带 / 双护腕的低模重建、贴图烘焙、Unity 导入与渲染验证。**不含**场景或 prefab 的正式替换接线、动画播放验证、性能实测 |
| 参照基线 | `OptimizedGorilla_v04`（旧装备）、`OptimizedGorilla_v05test`（背心单件测试） |

## 1. 评审目标

1. 四件装备能否在保持贴合的前提下从 v04 的面数降下来并保持可读外观？
2. 导出 → Unity 导入链路是否可用（无报错、贴图与骨骼正确）？
3. 哪些问题必须在正式接入场景前解决？

## 2. 逐项检查

| # | 检查项 | 结果 | 证据/备注 |
|---|---|---|---|
| 1 | 外观与 Art Bible 一致（白猩猩 + 蓝色工装配饰） | 通过 | `Temp/shots/qa_v06full_front.png`、`qa_v06full_threeq.png`；与 `Docs/art/art-bible.md` §4.2 配色一致 |
| 2 | 面数预算 | 通过 | v04 合计 4499 tris → v06 合计 1680 tris（‑63%）：Vest 3000→1000、Belt 900→360、WristbandA 299→160、WristbandB 300→160 |
| 3 | 贴合（腰/腕/肩） | 通过 | 腰带与护腕按拟合参考网格的程序化环带重建；Blender 预览 `Temp/props_work/props_v2/v06_waist.png`、`v06_wrist.png`；Unity 近景 `qa_v06_Belt_front.png`、`qa_v06_WristbandA_front.png` |
| 4 | 贴图 | 通过 | 背心 2048² albedo（纯色牛仔蓝）+ 2048² 法线；腰带/护腕 1024² 各一组；法线烘焙缺失 texel 已填补（`equipment_build_report.json` 中 `normal_left=0`） |
| 5 | 导出链路 | 通过 | Blender 5.1.2 后台导出，FBX 1.637 MB，含 body + rig + 4 件装备，动画 action 全量烘焙 |
| 6 | Unity 导入 | 通过（1 条空警告） | `ImportFBX Warnings:`（无正文），控制台 0 error；各 SMR 三角数与源一致 |
| 7 | 渲染验证 | 通过 | Play 模式实例化 FBX，正面/三视图/背面 + 四件近景，见 `Temp/shots/qa_v06*` |
| 8 | 场景/prefab 接入 | 通过（新场景副本） | `Assets/Scenes/GorillaThrow_v02_equipv06.unity`：替换 `EnemyC_Gorilla` 模型子树（body+rig+4 装备）、重指 `_projectileSpawnPoint` → 新 `hand.R`、Animator 沿用 v03 Avatar/Controller；原 `GorillaThrow_v01` 未改动 |
| 9 | 动画下装备跟随 | 通过（基础验证） | Play 模式实机截图 `Temp/shots/live_scene_t0.png`（投掷预备，手持椰子挂在新手部点）、`live_scene_t1.png`（投掷后回到待机）、`pose_Die_55.png`（倒地：背心随躯干、腰带留胯部、护腕随前臂）；控制台 0 error / 0 warning。Hurt/Move/Throw 的手动采样截图仍显示待机姿态（AI 状态机每帧覆写 Animator），**逐段逐帧穿模未完成** |

## 3. 关键技术结论（供后续复用）

1. **背心暗斑根因**：`props_high.blend` 的 `ScanProp` 材质 Base Color 接到 8192² 扫描图集，该路径指向 Blender 插件目录且已失效；旧烘焙实际取到的是 `Normal_Prototype`（法线图），所以底色出现蓝色斑块。本轮改为「纯色 albedo 直接写入 + 只烘焙法线」后消失。
2. **薄环不能用体素重建**：3.5–6 mm 体素会把护腕/腰带扣拓扑吃掉，减面后破形。改为按拟合参考网格的角向剖面程序化生成环带（腰带 32 段 + 扣板，护腕 20 段），干净且可控。
3. **fit2 身体 UV 已损坏**：`props_work/fit2/fit2.blend` 的身体网格与 `OptimizedGorilla_v03` 同拓扑同 UV 哈希，但贴图对应关系错乱（Blender/Unity 均出现黑色斑块）。实测把 v03 身体挂到同一 rig 上，顶点位置与 fit2 身体**完全一致（最大误差 0.0000 m）**，故导出时换用 v03 身体，几何不变、UV 正确。
4. **不能跨 FBX 换 SkinnedMesh**：把 v06 的 mesh 直接赋给场景里 v04 的 `SkinnedMeshRenderer` 会因 bindpose/渲染器变换不一致而错位（旧装备还会被渲染成破碎状）。正式接入应整体替换模型子树，而不是逐件换 mesh。

## 4. 遗留与下一步（需用户确认）

| # | 事项 | 类型 | 说明 |
|---|---|---|---|
| 1 | ~~场景/prefab 接入 v06~~ | 功能 | **已完成（副本场景）**：`GorillaThrow_v02_equipv06.unity`；原场景 `GorillaThrow_v01` 保持 v04 状态未动，供回退 |
| 2 | v06 默认身体材质 | 资产 | FBX 内嵌材质仍按文件名解析到 `OptimizedGorilla_v02/gorilla_diffuse_2048.png`；导入后需指定 `EnemyC_Gorilla_Body.mat`（副本场景内已指定）。后续可考虑重命名源贴图或改用材质重映射，从根上消除 |
| 3 | 背心底色饱和度 | 美术 | 当前取源贴图中位色（偏浅牛仔蓝）；接入实机后如需更接近 v04 观感可再压暗一档 |
| 4 | 动画跟随与穿模 | 测试 | 已验 Idle/Throw 实机运行与 Die 倒地姿态；受击/移动/投掷的逐段逐帧穿模仍需专用采样（AI 状态机会覆写 Animator，手动 Play 采样不可靠） |
| 5 | 身体网格命名 | 资产 | 导入后身体对象被 Unity 命名为 `EnemyC_Gorilla_LowPoly.001`；不影响骨骼绑定，但建议在 Blender 端确认导出对象名唯一 |

## 5. 决策

| 项 | 内容 |
|---|---|
| 结论 | **通过（限副本场景接入）** |
| 条件 | 后续需补：受击/死亡逐帧穿模检查、背心色调整（如需）、v06 默认材质从根上修复 |
| 范围说明 | 本轮不代表 G4 整体通过，也不代表 WaveSystem / 战斗闭环等系统级验收；原场景 `GorillaThrow_v01` 未改动 |
