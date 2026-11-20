# 11-Art 美术策划技术设计

> 关联：requirements.md、Docs/gdd.md §三.6、Docs/art/art-bible.md
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-03

---

## 1. 系统总览（本模块）

美术策划模块负责定义游戏的视觉规范与资源生产标准，作为美术执行、程序接入、资源验收的唯一真源。

不直接写代码，但定义资源命名、导入设置、包体/内存预算，供程序和美术共同遵循。

---

## 2. 架构与类图

```
Art Bible (Docs/art/art-bible.md)
  ├─ §1 视觉支柱（3 条，用于冲突取舍）
  ├─ §3 色板与光照（主色/辅色/强调/背景/UI 底色）
  ├─ §4 角色规范（Player/Enemy A/B/C/Boss，动画集/Cell/PPU/帧率）
  ├─ §5 场景与道具（Tile 尺寸/模块化/碰撞/视差层/可读性）
  ├─ §6 UI 规范（设计分辨率/缩放模式/安全区/最小点击区/图标/字体/状态）
  ├─ §7 VFX 规范（风格/混合/时长/颜色/同屏上限/移动端降级）
  ├─ §8 命名与目录（Assets/Art/ 下的目录结构与命名规则）
  ├─ §9 Unity 导入设置（Texture Type/PPU/Filter/Compression/Max Size）
  ├─ §10 资产预算（数量/工时/内存预算）
  └─ §12 验收标准（剪影/色板/命名/导入/帧率/UI 触屏）
```

---

## 3. 接口定义（与程序衔接）

美术策划不定义 C# 接口，但定义以下与程序衔接的规范：

| 衔接点 | 规范 | 对应技术模块 |
|--------|------|-------------|
| 资源加载 | Addressables / YooAsset，不使用 Resources.Load() | 所有模块 |
| 主角模型 | 预制体路径 `Assets/Art/Player/Player.prefab` | 01-Movement |
| 敌人模型 | 预制体路径 `Assets/Art/Enemies/Enemy{A,B,C}.prefab` | 02-Combat、09-EnemyAI |
| Boss 模型 | 预制体路径 `Assets/Art/Boss/Boss01.prefab`，3 个阶段材质 | 02-Combat、09-EnemyAI |
| VFX 预制体 | `Assets/Art/FX/fx_*.prefab` | 02-Combat、10-Pickup |
| UI 预制体 | `Assets/Art/UI/ui_*.prefab` | 05-UI |
| 动画事件帧 | 与 `specs/*/requirements.md` 的动画事件帧列一致 | 01-Movement、02-Combat |

---

## 4. 资源清单（基于 GDD 已确认内容）

### 4.1 角色资源

| 资源 | 路径 | 动画集 | 备注 |
|------|------|--------|------|
| Player | `Assets/Art/Player/Player.prefab` | Idle/Run/Die | 穿背带裤的鹅，意象化卡通 |
| Enemy A | `Assets/Art/Enemies/EnemyA.prefab` | Idle/Move/Attack/Hurt/Die | 直线追击 |
| Enemy B | `Assets/Art/Enemies/EnemyB.prefab` | Idle/Move/Jump/Hurt/Die | 跳跃攻击，红色阴影预警 |
| Enemy C | `Assets/Art/Enemies/EnemyC.prefab` | Idle/Move/Throw/Hurt/Die | 远程投掷；外观为会扔椰子的白猩猩（2026-11-05 用户确认） |
| Boss | `Assets/Art/Boss/Boss01.prefab` | Idle/Move/AttackA/AttackB/AttackC/Hurt/Die | 3 阶段，阶段切换有视觉差异 |

### 4.2 VFX 资源

| 资源 | 路径 | 用途 | 备注 |
|------|------|------|------|
| fx_dust_run | `Assets/Art/FX/fx_dust_run.prefab` | 主角移动尘土 | 脚步触发 |
| fx_attack_hit | `Assets/Art/FX/fx_attack_hit.prefab` | 攻击命中 | 与敌人受击同步 |
| fx_level_up | `Assets/Art/FX/fx_level_up.prefab` | 升级特效 | 经验达阈值时触发 |
| fx_pickup | `Assets/Art/FX/fx_pickup.prefab` | 拾取特效 | 经验球/HP 补给拾取 |
| fx_boss_skill | `Assets/Art/FX/fx_boss_skill.prefab` | Boss 技能特效 | Boss 阶段技能释放 |

### 4.3 UI 资源

| 资源 | 路径 | 用途 |
|------|------|------|
| ui_main_menu | `Assets/Art/UI/ui_main_menu.prefab` | 主菜单 |
| ui_hud | `Assets/Art/UI/ui_hud.prefab` | HP 条/经验条/波次/计时器/目标提示 |
| ui_pause | `Assets/Art/UI/ui_pause.prefab` | 暂停菜单 |
| ui_settings | `Assets/Art/UI/ui_settings.prefab` | 设置 |
| ui_settlement | `Assets/Art/UI/ui_settlement.prefab` | 结算（通关/失败） |

---

## 5. 色板规范（基于 GDD 黄绿色主色调）

| 用途 | 色值（示例） | 使用场景 | 禁用场景 |
|------|-------------|----------|----------|
| 主色 | `#A8D04D`（亮黄绿） | 主角、UI 强调色 | 背景大面积 |
| 辅色 | `#2E7D32`（深绿） | 场景草地、敌人弱点 | 角色主体 |
| 强调/危险 | `#FF5252`（危险红） | 敌人攻击范围、受伤闪红 | 背景 |
| 背景暗部 | `#1B5E20` | 场景阴影、远景 | 角色 |
| UI 底色 | `#FFFFFF`（半透明白） | HUD 面板、按钮底色 | 危险提示 |

---

## 6. 与技术模块的依赖关系

| 技术模块 | 依赖的美术资源 | 美术交付节点 |
|---------|--------------|------------|
| 00-Camera | 无（纯相机跟踪） | - |
| 01-Movement | Player 预制体、Idle/Run 动画 | G4 前 |
| 02-Combat | Enemy A/B/C 预制体、Boss 预制体、fx_attack_hit VFX | G4 前 |
| 03-Upgrade | fx_level_up VFX、技能图标 Sprite | G4 前 |
| 04-WaveSystem | 敌人出生特效（可选） | G5 前 |
| 05-UI | 5 个 UI 预制体、字体、图标 | G4 前 |
| 06-Audio | 无（音频独立模块） | - |
| 07-Visual | 场景草地平面、光照设置、后处理 | G4 前 |
| 08-GameManager | 无（纯状态机） | - |
| 09-EnemyAI | Enemy A/B/C 剪影、Boss 阶段视觉 | G4 前 |
| 10-Pickup | 经验球预制体、HP 补给预制体、fx_pickup VFX | G4 前 |

---

## 7. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 美术资源未就绪 | 使用占位资源（胶囊体、默认材质）继续代码开发，G6 前替换 |
| 材质丢失/紫色报错 | 检查导入设置与 Shader 兼容性，Android 真机重测 |
| 包体/内存超预算 | 先砍变体/分辨率，不砍可读性 |
| 命名冲突 | 全局搜索替换并回写 Art Bible §8 |

---

## 8. 验收标准

- [ ] 风格与 3 张参考图一致，无"每张一个画风"
- [ ] 剪影可辨（缩到 50% 仍能认出角色/危险物）
- [ ] 色板/描边/光照方向统一
- [ ] Cell/Pivot/PPU/帧率/命名符合规范
- [ ] 动画事件帧与战斗 Spec 对齐
- [ ] 导入设置正确，无压缩糊/内存超预算
- [ ] 同屏最大数量下帧率达标
- [ ] UI 触屏 ≥ 44×44 px，安全区不遮挡
- [ ] 资源三表状态已回写

---

## 9. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-03 | 初稿 | 基于 GDD §三.6 视觉部分，补齐 G2 美术策划产物 |
