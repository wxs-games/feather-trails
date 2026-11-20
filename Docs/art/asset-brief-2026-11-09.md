# 美术资源需求清单与生成提示词

> 生成时间：2026-11-09
> 工程：`E:\desktop\UnityXiangMu\Weixin`（Unity 2022.3 / Built-in / 竖屏 1080×1920）
> 来源：由子智能体 `code2` 只读检索项目文档与资源后整理；风格基线以现有 3D 交付物（干净哑光黏土感低模）为准。
>
> 范围口径：只列当前确实缺失的资源，已有资源不重复列。
> 优先级：**P0** = 缺了玩家无法理解战况 / 手机上读不到 UI；**P1** = 明显影响观感；**P2** = 打磨或条件项。

---

## 1. 已有资源（不要重做）

| 类别 | 已有 | 位置 |
| --- | --- | --- |
| 玩家 | 鸭子模型 + Idle/Run/Die | `Assets/Art/Player/Concept/Player_Goose_Animated_v03.fbx` |
| 小怪 B | 野牛（蓝西装）低模 + 跳跃 | `Assets/Art/Enemies/EnemyB/DirectGameModel_v08/` |
| 小怪 C | 白猩猩 + 蓝背心/腰带 + 5 个动作 | `Assets/Art/Enemies/EnemyC/OptimizedGorilla_v06test/` |
| 椰子 | 900 tris、0.21 m | `Assets/Art/Enemies/EnemyC/EnemyC_Coconut_v01/` |
| 地面/植被 | 草地 tile + 草簇/花/石头 | `Assets/Art/Environment/` |
| 预警圈 | 程序化倒计时圈（LandingWarnFxView） | `Assets/Scripts/Core/LandingWarnFxView.cs` |
| VFX | 尘土/命中/升级/拾取等旧素材 | `Assets/Art/FX/` |

---

## 2. 总表（15 项）

| ID | 优先级 | 名称 | 类别 | 用途 | 规格摘要 |
| --- | --- | --- | --- | --- | --- |
| P0-1 | P0 | EnemyA_Charger 小怪 A 模型 | 角色 | 第 1–4 波主力小怪，替换胶囊占位 | 0.6× 玩家高，900–1500 tris，1024² albedo，4 段动画 |
| P0-2 | P0 | ui_hud_core HUD 核心套件 | UI | HP 心 + 倒计时/波次胶囊 + 顶部安全区 | 2048² 图集，9-slice，1080×1920 |
| P0-3 | P0 | ui_font_main 中文 UI 字体 | UI | 所有 HUD/菜单文字，当前无字体 | OFL 字体 2 字重，TMP 动态 SDF |
| P0-4 | P0 | fx_hit_player 玩家受击反馈 | VFX | 玩家被撞时的唯一反馈 | 0.25 s 粒子 + 全屏红闪 |
| P1-5 | P1 | ui_panel_kit 全屏界面套件 | UI | 主菜单/暂停/设置/结算 | 9-slice 面板/按钮 4 态 |
| P1-6 | P1 | ui_icons 图标集 | UI | HUD、结算、设置 24 个图标 | 24×128²，1024² 图集 |
| P1-7 | P1 | fx_tap_marker 点击落点标记 | 道具/地面 | 点击移动的落点反馈 | 0.9 m 环，0.35 s 淡出 |
| P1-8 | P1 | fx_jump_land 落地冲击 | VFX | 小怪 B 落地伤害的重量感 | 0.3 s 环 + 尘土 |
| P1-9 | P1 | fx_coconut_trail + burst | VFX/道具 | 椰子轨迹与命中破碎 | 拖尾 0.15 s，512² 图集 |
| P1-10 | P1 | env_ground_v03 + 地标组 | 环境 | 地面质感与移动参照 | 1024² 无缝草地 + decal + 地标 |
| P1-11 | P1 | 封面主视觉 + 商店图标 | 宣传 | 作品集/商店门面 | 1080×1920 + 512×512 |
| P2-12 | P2 | EnemyA_Charger_Elite 精英变体 | 角色 | 第 4 波视觉层级 | 复用模型，1.3×，深红 + 黄头巾 |
| P2-13 | P2 | Coconut_Charged 强化椰子 | 道具 | 高难度波次的危险椰子 | 1.35×，红色发光裂纹 |
| P2-14 | P2 | 菜单天空/背景渐变 | 环境/天空 | 仅主菜单与宣传 | 1080×1920 PNG |
| P2-15 | P2·条件 | 可选拾取物 | 道具 | GDD 当前明确不做，恢复拾取系统时才用 | 3 种 × 0.7 m |

**判定不做**：围栏/障碍（敌人在玩家周围动态生成，没有固定场地）；游戏内天空盒（55° 俯角看不到地平线）。

---

## 3. P0 逐项规格与提示词

### P0-1 · EnemyA_Charger（小怪 A 模型）

- 世界尺寸：高 = 玩家 0.55–0.65×；身体球径约 0.75 m；Pivot 脚底中心，朝向 +Z。
- 预算：900–1500 tris；1 个材质；1024² albedo（纯色块 + 轻微渐变，无扫描噪点）；FBX + PNG。
- 动画：Idle 30 帧循环、Move 20 帧循环、Hurt 10 帧、Die 20 帧 @30fps。
- 竖屏：屏幕高约 110–130 px；眼睛占头宽 ≥ 30%；红色占身体面积 ≥ 60%。
- 风格：圆团 + 两条短粗腿 + 小短角；主色 `#FF5252`，底部 `#C62828`，肚皮 `#FFB4A8`；无毛发、无描边。

**提示词（中文）**
```text
低多边形 3D 卡通小怪，红色圆润团子形身体，两条短粗腿，头顶一对小短角，大圆眼睛，没有手臂，干净哑光黏土材质，纯色块无噪点，柔和顶光，中性浅灰背景，正面四分之三视角，站立 A-pose，单个角色，游戏可用低模，900 到 1500 三角面，单位米，Y 轴向上
```

**提示词（英文）**
```text
low-poly 3D cartoon minion, round chubby red blob body, two stubby legs, two tiny horns on top, big round eyes, no arms, clean matte clay material, flat color blocks without texture noise, soft top light, neutral light-gray background, front three-quarter view, standing A-pose, single character, game-ready low-poly, 900-1500 triangles, meters, Y-up
```

**负面（中文）**：`写实毛发，扫描贴图，噪点，过多细节，高模，人类比例，手臂，武器，描边，复杂背景，多个角色，文字，硬阴影，暗色调`

**负面（英文）**：`realistic fur, scanned texture, noise, excessive detail, high-poly, human proportions, arms, weapons, outline, complex background, multiple characters, text, harsh shadows, dark palette`

**Unity 导入**：Model — Scale 1、Mesh Compression Off、Read/Write Off、Optimize Mesh On、Import Animation On、Rig Generic；贴图 — Default、sRGB 开、Alpha 关、Max 1024、ASTC 6×6、Mip Maps 开。

- 交付记录（2026-11-09）：`Charger_v01/create_charger_v01.py`（Blender 5.1 headless）生成 `EnemyA_Charger_v01.fbx`：996 tris、524 verts、1 材质、4 骨骼；Idle 1.0 s / Move 0.667 s / Hurt 0.333 s / Die 0.667 s @30fps；高 1.895 m、脚底原点、面朝 +Z；1024² `EnemyA_Charger_albedo.png`。Unity 资产：`EnemyA_Charger_mat.mat`、`EnemyA_Charger.controller`、`EnemyA_Charger.prefab`（CapsuleCollider + EnemyHealth maxHP 10 + EnemyAIController type A + EnemyAAnimationDriver）。QA：`Charger_v01/_qa/` 与 `Assets/Screenshots/enemyA_charger_ingame.png`。
- 并行清理（2026-11-09）：WaveSystem（Gameplay + SurvivalDodge）已统一引用 `EnemyA_Charger.prefab`；旧 `EnemyA_Minion.prefab` 与 `EnemyA_Minion_Visual.prefab` 备份到 `_Archive/EnemyA_2026-11-09/` 后删除，实机截图确认单一视觉体。

**路径**：`Assets/Art/Enemies/EnemyA/Charger_v01/EnemyA_Charger_v01.fbx`、`Tex/EnemyA_Charger_albedo.png`；预制体 `Assets/Prefabs/Enemies/EnemyA_Charger.prefab`

---

### P0-2 · ui_hud_core（HUD 核心套件）

> **2026-11-09 更新**：HP 爱心已改为 3D 三渲二（`Assets/Art/UI/HUD/Heart_v01/`，见 `Docs/specs/05-UI/design.md` §5.1 与 `CR-20261109-01`），并已做 LOD1：1,500 tris/颗 + 512² ASTC 6×6；2D 的 `ui_hud_topbar` / `ui_hud_timer_capsule` / `ui_hud_wave_capsule` / `ui_hud_pause_button` 已生成并接入 Gameplay / SurvivalDodge（见 design §5.2）。下面这条 2D 规格只适用于倒计时/波次胶囊/顶栏，爱心不再走 2D 精灵。

- 规格：1080×1920；HP 心 96×96 ×3（满/空）、倒计时胶囊 480×120、波次胶囊 300×96、顶部安全区条 1080×160；图集 2048² PNG-32；9-slice 边 24 px；全白可染色。
- 竖屏：贴顶部安全区，左右 48 px 边距；元素不小于 44×44 px。
- 风格：白色 80% 半透明圆角底板 + 4 px 深灰描边 + 柔和内阴影；强调 `#A8D04D`，危险 `#FF5252`；扁平，无玻璃拟态。

**提示词（中文）**
```text
手机竖屏游戏 HUD 素材套件，白色半透明圆角胶囊底板，红色爱心生命图标，黄绿色强调色，四像素深灰描边，柔和内阴影，干净扁平卡通 UI，透明背景，正交正面视图，无透视，无文字，所有素材整齐排布在正方形图集网格中，9 比 16 竖屏比例，2048x2048
```

**提示词（英文）**
```text
mobile portrait game HUD asset kit, white translucent rounded capsule panels, red heart health icons, yellow-green accent, 4px dark-gray outline, soft inner shadow, clean flat cartoon UI, transparent background, orthographic front view, no perspective, no text, all assets neatly arranged in a square atlas grid, 9:16 portrait, 2048x2048
```

**负面（中文）**：`玻璃拟态，写实渐变，复杂纹理，投影，3D 立体，文字，水印，杂乱排布，霓虹色，暗黑主题`

**负面（英文）**：`glassmorphism, realistic gradients, complex textures, drop shadows, 3D, text, watermark, cluttered layout, neon, dark theme`

**Unity 导入**：Sprite (2D and UI)、Multiple、Mesh Type **Full Rect**、Alpha Is Transparency 开、Mip Maps 关、Wrap Clamp、Max 2048、PPU 100；9-slice Border 24。

- 交付记录（2026-11-09）：已用 `Tools/ui-hud-kit/generate_hud_kit.py` 程序化生成 `ui_hud_topbar.png`、`ui_hud_timer_capsule.png`、`ui_hud_wave_capsule.png`、`ui_hud_pause_button.png`、`ui_hud_heart_full.png`、`ui_hud_heart_empty.png` 与 `ui_hud_core_atlas.png`（2048²，Sprite Multiple 6 个子图），均为 Sprite、9-slice 24（心形 0）、Alpha Is Transparency 开、Mip Maps 关、Max 2048、PPU 100。
- 接入记录（2026-11-09）：`HudCanvas.prefab` 的 TopBar 与 PauseButton 已替换为新九宫格图，暂停 Label 改为深灰 + Heavy。爱心目前由 3D 三渲二方案 `HudHeart3DView` 接管（2D 心形锚点透明），因此 2D 心形图仅保留在图集中、未接线；倒计时/波次胶囊已生成，当前布局直接叠在 TopBar 上，未额外加底板。
- 视觉验证：`Assets/Screenshots/hud_atlas_v01.png`（Gameplay 实机，顶栏/暂停按钮为新图）。

**路径**：`Assets/Art/UI/HUD/ui_hud_{heart,timer_capsule,wave_capsule,topbar}.png`、`ui_hud_core_atlas.png`

---

### P0-3 · ui_font_main（中文 UI 字体）

- 规格：思源黑体 SC（Source Han Sans SC，SIL OFL 1.1）Heavy + Regular；TMP 动态 SDF 1024²，Sampling 90，Padding 9；数字等宽；全字符集动态加载（覆盖 3500 常用汉字，无需子集）。
- 字号（1080 基准）：HUD 正文 34–40 px、按钮 40–44 px、结算标题 72–80 px。
- 注意：**字体文件直接下载 OFL 字体，不用 AI 生成**。
- 交付记录（2026-11-09）：已从 npm 镜像 `@fontpkg/source-han-sans-sc` 2.5.0（思源黑体 2.005）下载并导入；Unity 已生成两个 Dynamic TMP Font Asset（Multi Atlas 开），FontEngine 验证 `中/好/0` 字形索引有效。Heavy SHA256 `6374b11b…a985e`，Regular `f1d86111…37256`。
- 接入记录（2026-11-09）：HUD 已从预览场景导出为 `Assets/Prefabs/UI/HudCanvas.prefab`，并合并进构建主场景 `Gameplay.unity`（WaveSystem + PlayerHealth + HudView + EventSystem）；`SurvivalDodge_Verify_v01` 保留为验证场景，旧 OnGUI `SurvivalHud` 已禁用。TMP 默认字体为 Regular，HUD 文案为中文，波次显示“第 N 波/4”。Gameplay 实机跑完整 60 秒验证通过：`第 4 波/4`、`00:00`、`生存成功！`。

**提示词（中文，仅选型参考）**
```text
游戏 UI 字体样张，粗体无衬线中文黑体，圆角端点，字腔开阔，等宽数字，白底黑字，包含常用中文、英文和数字排版示例，干净现代，扁平，无装饰，无描边，横向排版，16 比 9
```

**提示词（英文，仅选型参考）**
```text
game UI typography specimen sheet, bold rounded sans-serif Chinese typeface, open counters, tabular numerals, black text on white, showing Chinese characters with Latin and digits, clean modern, flat, no decoration, no outline, horizontal layout, 16:9
```

**Unity 设置**：已导入 TMP Essential Resources；`ui_font_main_heavy_SDF.asset` / `ui_font_main_regular_SDF.asset` 均为 Dynamic、Multi Atlas Textures 开、1024²、Padding 9、Sampling 90（2026-11-09 已生成）。

**路径**：`Assets/Art/UI/Fonts/SourceHanSansSC-Heavy.otf`、`SourceHanSansSC-Regular.otf`、`OFL.txt`、`ui_font_main_heavy_SDF.asset`、`ui_font_main_regular_SDF.asset`

---

### P0-4 · fx_hit_player（玩家受击反馈）

- 规格：世界粒子 0.25 s、12–16 粒、0.6–0.9 m、`#FF5252` + 白环；屏幕红闪 512² 径向渐变（边缘 alpha 0.45），0.2 s 淡出。
- 竖屏：红闪只压四边 15% 区域，不遮挡中心走位区。
- 风格：卡通星形 + 粗白环，纯色块，无写实烟雾/镜头光晕。

**提示词（中文）**
```text
游戏特效贴图，红色卡通星形爆裂加白色冲击圆环，手绘粗边，扁平色块，干净透明背景，无渐变噪点，居中构图，正方形，256x256，白色可染色版本
```

**提示词（英文）**
```text
game VFX texture, red cartoon starburst with white impact ring, bold hand-painted edges, flat color blocks, clean transparent background, no gradient noise, centered composition, square, 256x256, white tintable version
```

**负面（中文）**：`写实火焰，照片烟雾，细碎粒子，镜头光晕，彩色噪点，黑色背景，文字，多个图形重叠`

**负面（英文）**：`realistic fire, photographic smoke, tiny particles, lens flare, color noise, black background, text, overlapping shapes`

**Unity 导入**：粒子贴图 Default、Alpha Is Transparency 开、Mip Maps 关、Max 256；红闪 Sprite (2D and UI)、Max 512、PPU 100。

**路径**：`Assets/Art/FX/Textures/fx_hit_player_star.png`、`fx_hit_player_ring.png`、`fx_screen_hurt_vignette.png`

---

## 4. P1 摘要与提示词（精简）

| ID | 关键规格 | 提示词要点 |
| --- | --- | --- |
| P1-5 ui_panel_kit | 面板 900×600（9-slice 32）、大按钮 420×132、4 态；2048² 图集 | 白色半透明圆角面板/按钮，黄绿主按钮，4px 深灰描边，9-slice，扁平卡通 |
| P1-6 ui_icons | 24 个 ×128²，1024² 图集，白色单色 | 白色面性图标 + 4px 描边，圆角端点，心/沙漏/旗帜/暂停/椰子/鸭子头等 |
| P1-7 fx_tap_marker | 0.9 m 环，0.35 s 淡出，256² | 白色圆环 + 四短刻线，粗线扁平，顶视 |
| P1-8 fx_jump_land | 0.3 s，环 0.5→2.2 m + 尘土，256² | 米白尘土圆环 + 软尘团 + 草绿碎屑，卡通扁平 |
| P1-9 fx_coconut_* | 拖尾 0.15 s；命中 0.35 s、3–4 片壳；512² 图集 | 四种椰壳碎片 + 白环 + 尘团，米/棕色，扁平粗边 |
| P1-10 env_ground_v03 | 1024² 无缝草地（tile 4 m）+ 2 decal + 3 组地标（300–800 tris） | 无缝卡通草地，黄绿大色块，柔和斑驳，无高频噪点；地标=大石+草簇+花丛 |
| P1-11 封面 | 1080×1920 + 512×512 | 竖屏主视觉：白鸭绿背带裤居中下，背景虚化白猩猩/蓝西装野牛，飞行椰子，顶部留标题位 |

**P1-10 提示词（中文）**
```text
无缝卡通草地贴图，低多边形手绘感，黄绿色大色块，柔和斑驳，无高频噪点，无明显接缝，顶视，可平铺，1024x1024，明亮白昼
```

**P1-10 提示词（英文）**
```text
seamless cartoon grass texture, low-poly hand-painted look, yellow-green large color patches, soft mottling, no high-frequency noise, no visible seams, top view, tileable, 1024x1024, bright daylight
```

- 交付记录（2026-11-09）：地面部分由并行任务完成并已上屏——`env_ch01_grass_Mat_v02` + `Weixin/Environment/GrassGround_v02` 自定义 shader、1024² `env_ch01_grass_tile_v02_albedo.png`、3 张 decal（白花/黄花/石头）、场景 721 个草/花/石头实例；为避免覆盖，本版**未重做草地**（仍是 v02，不是 v03）。
- 地标补充（2026-11-09）：新增 3 个地标 prefab：`Landmark_Rock_v01`（688 tris：480 tris 程序化巨石 + 1 草簇）、`Landmark_Grass_v01`（750 tris：3 草簇 + 2 小石）、`Landmark_Flower_v01`（670 tris：544 tris 专用花簇 + 2 小石）。草/石使用原始 FBX 网格（Grass 208 tris、Rock 63 tris），**不引用场景静态合批的 Combined Mesh**（首版曾误用，放大后呈碎片，已重建修复）。巨石由 `create_landmark_rock_v01.py` 生成（480 tris、4.0×2.6×2.0 m）；花簇由 `create_landmark_flower_cluster_v01.py` 生成（4 朵花 + 茎叶，544 tris，粉瓣/黄心/深绿叶）。已放置为 Gameplay 的 `Environment_Landmarks`（Rock / Grass / Flower 各 1 组）。QA 截图：`Assets/Screenshots/env_landmarks_editmode.png`。
- 实机验证（2026-11-09）：`Assets/Screenshots/env_landmarks_ingame.png`（修复前实机）与编辑模式最新渲染 `env_landmarks_editmode.png`。巨石与深色草簇清晰；花丛换成专用低模花簇后，粉色花瓣 + 绿色茎叶在编辑模式渲染中清晰可辨，位置 (-4.5, 2.5)。

---

## 5. P2 摘要

| ID | 规格 | 要点 |
| --- | --- | --- |
| P2-12 精英小怪 | 复用 P0-1，1.25–1.3×，深红 + 黄头巾 + 白疤 | 只换色与配饰，禁止“另一种生物” |
| P2-13 强化椰子 | 0.28–0.30 m，深褐 + 红色发光裂纹 | 300–600 tris，emissive，移动端 GI None |
| P2-14 菜单背景 | 1080×1920，天空→草地渐变 + 扁平云 | 仅菜单/宣传，不做游戏内天空盒 |
| P2-15 拾取物 | 护盾/加速/回复，0.7 m，300–500 tris | **GDD 当前不做**，条件项 |

---

## 6. 通用约定

### 6.1 命名与路径

| 类型 | 规则 | 示例 |
| --- | --- | --- |
| 角色模型 | `Assets/Art/Enemies/Enemy{X}/{版本}/Enemy{X}_{名}.fbx` | `EnemyA/Charger_v01/EnemyA_Charger_v01.fbx` |
| 角色贴图 | 同目录 `Tex/{名}_albedo.png` | `EnemyA_Charger_albedo.png` |
| 预制体 | `Assets/Prefabs/Enemies/{名}.prefab` | `EnemyA_Charger.prefab` |
| VFX | `Assets/Art/FX/fx_{效果}.prefab` + `Textures/` | `fx_hit_player.prefab` |
| UI | `Assets/Art/UI/{HUD\|Common\|Icons\|Menu\|Fonts}/ui_{界面}_{元素}.png` | `ui_hud_timer_capsule.png` |
| 环境 | `Assets/Art/Environment/{Ground\|Props}/env_ch01_{物件}.png` | `env_ch01_grass_albedo_v03.png` |
| 宣传 | `Assets/Art/Promo/` | `keyart_portrait_1080x1920.png` |

### 6.2 导入预设

| 用途 | Texture Type | sRGB | Alpha Is Transparency | Mip Maps | Wrap | Max Size |
| --- | --- | --- | --- | --- | --- | --- |
| 3D albedo | Default | 开 | 关 | 开 | Repeat | 1024 |
| 法线 | Normal map | 关 | 关 | 开 | Clamp | 1024 |
| UI 精灵 | Sprite (2D and UI) | 开 | 开 | 关 | Clamp | 2048 |
| 粒子贴图 | Default | 开 | 开 | 关 | Clamp | 256–512 |
| 地面 tile | Default | 开 | 关 | 开 | **Repeat** | 1024 |

### 6.3 验收口径

- P0/P1 资源按 **10% 屏高（约 200 px）** 缩略检查：能认出剪影、颜色分类、危险/可交互属性。
- 角色 1 个材质、≤ 3000 tris；同屏 20 敌人不低于 30 FPS。
- 中文 UI 在 1080×1920、18:9、20:9 三种比例下不被安全区裁切。
- 新资源不要延续扫描噪点，统一“干净哑光黏土感”。

---

## 7. 生成顺序建议（最快看起来完整）

| 顺序 | 做什么 | 理由 |
| --- | --- | --- |
| 1 | P0-2 HUD + P0-3 字体 | 每帧可见，做完立刻从“调试版”变“游戏” |
| 2 | P0-1 小怪 A 模型 | 第 1 波就出现，胶囊占位是最大视觉漏洞 |
| 3 | P1-10 地面 + 地标 | 占屏 90% 的绿地目前是灰白盒 |
| 4 | P0-4 受击反馈 + P1-7 点击标记 | 两个小件，决定“挨打有没有感觉、点击有没有响应” |
| 5 | P1-11 封面主视觉 | 实机稳定后再出，返工最少 |

> 若只做 3 个：HUD + 字体 → 小怪 A → 地面/地标。
