# 05-UI 技术设计

> 关联：requirements.md、Docs/gdd.md §五、Docs/ldd/wave-survival.md §6  
> 版本：v1.2 | 状态：草稿 | 日期：2026-11-09

---

## 1. 系统总览（本模块）

UI 系统负责 HUD 信息显示、全屏界面（主菜单/暂停/设置/结算）、对话框提示。采用 Unity UGUI，Canvas 分层管理。

HP 爱心为 3D 三渲二模型，由专用正交 HUD 相机渲染；其余 HUD 元素仍走 UGUI。不使用第三方 UI 框架，保持轻量。

---

## 2. 架构与类图

```
Canvas (根)
  ├─ HUDCanvas (Screen Space - Overlay)
  │   ├─ HPBar (Slider)
  │   ├─ XPBar (Slider)
  │   ├─ WaveText (TextMeshPro)
  │   ├─ TimerText (TextMeshPro)
  │   └─ TargetText (TextMeshPro)
  ├─ MenuCanvas (Screen Space - Overlay)
  │   ├─ MainMenuPanel (开始/设置/退出)
  │   ├─ PausePanel (继续/设置/主菜单)
  │   ├─ SettingsPanel (音量/画质)
  │   └─ ResultPanel (胜利/失败 + 击杀数 + 等级 + 重新开始)
  └─ DialogCanvas (Screen Space - Overlay)
      └─ DialogPanel (开场/结算文字提示)

HUDController (MonoBehaviour)
  ├─ 更新 HP 条、经验条、波次文本、计时器、目标提示
  ├─ 监听 CombatController.OnHPChanged
  ├─ 监听 ExperienceController.OnXPChanged
  └─ 监听 WaveManager.OnWaveChanged

UIManager (MonoBehaviour, DontDestroyOnLoad)
  ├─ ShowPanel(PanelType): 弹出指定全屏界面
  ├─ HidePanel(PanelType): 隐藏指定界面
  ├─ ShowDialog(string text): 显示对话框文字
  └─ 管理各 Panel 的打开/关闭栈

3D HUD 爱心（v1.1 实际实现）
HudHeartCamera（正交，depth 100，Clear Depth，cullingMask = HUDPreview）
  └─ HudHeart3D_0..2（3D 三渲二心，满血/空血两套材质）
HudHearts3D（HudHeart3DView）
  ├─ 读 Heart1..3 的 RectTransform 作为屏幕位置/尺寸锚点
  ├─ 订阅 PlayerHealth.OnHPChanged
  └─ 按当前 HP 切换 Toon_HudHeart / Toon_HudHeart_Empty
```

---

## 3. 接口定义

```csharp
public interface IHUDView
{
    void UpdateHP(int current, int max);
    void UpdateXP(int current, int required);
    void UpdateWave(int currentWave, int totalWaves);
    void UpdateTimer(float seconds);
    void UpdateTarget(string text);
}

public interface IPanelView
{
    void Show();
    void Hide();
    bool IsVisible { get; }
}
```

---

## 4. 数据流

### HUD 更新流程
1. CombatController 玩家 HP 改变 → 抛出 OnHPChanged → HUDController.UpdateHP()
2. ExperienceController 经验改变 → 抛出 OnXPChanged → HUDController.UpdateXP()
3. WaveManager 波次改变 → 抛出 OnWaveChanged → HUDController.UpdateWave()
4. 计时器每秒递减 → HUDController.UpdateTimer()

### 全屏界面流程
1. 玩家点击暂停 → UIManager.ShowPanel(PausePanel) → Time.timeScale = 0
2. 玩家点击继续 → UIManager.HidePanel(PausePanel) → Time.timeScale = 1
3. 游戏结束 → UIManager.ShowPanel(ResultPanel) → 显示胜利/失败 + 击杀数

---

## 5. 配置项

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| hpBarColor | Color | 红色 | HP 条颜色 |
| xpBarColor | Color | 蓝色 | 经验条颜色 |
| fontSize | int | 24 | UI 文字字号 |
| buttonMinSize | Vector2 | (120, 60) | 按钮最小尺寸（dp） |

---

## 5.1 三渲二 HUD 爱心（v1.1 实际实现）

- 组件：`Assets/Scripts/UI/HudHeart3DView.cs`（`CasualPrototype.UI`）。
- 预制体：`Assets/Prefabs/UI/HudHeart_Toon_v01.prefab`；LOD1 模型 `Assets/Art/UI/HUD/Heart_v01/ui_hud_heart_v01_lod1.fbx`（1,500 tris，0.278 m 高；高模 5,176 tris 保留为源）。
- 材质：`Toon_HudHeart_v01.mat`（满血）、`Toon_HudHeart_Empty_v01.mat`（空血灰化）；Shader `CasualPrototype/Toon/HudHeart`（Built-in，3 阶色阶 + 按像素描边 + 边缘光）。
- 贴图：`ui_hud_heart_v01_albedo_512.png`（512²，ASTC 6×6；高模 2048² 源图保留）。UV 覆盖近全图，不能按 1/9 裁切，因此采用整图降采样。
- 布局：复用 `HudView._hearts` 的 3 个 `Image` 作为屏幕锚点；`LateUpdate` 读 `GetWorldCorners` 换算到 HUD 相机局部坐标，心形高度按锚点像素高度换算。Image 在运行时设为全透明，`HudView` 仍负责它的 `enabled` 切换。
- 相机：`HudHeartCamera` 位于原点、正交 size 1、depth 100、`ClearFlags.Depth`、`cullingMask = 1 << HUDPreview`；主相机 cullingMask 剔除 `HUDPreview`（Gameplay 为 -257）。
- 状态：订阅 `PlayerHealth.OnHPChanged`；`i < current` 用满血材质，否则空血材质。HP 归零时 3 颗全灰。
- 性能：LOD1 单颗 1,500 tris × 3 = 4,500 tris；512² ASTC 6×6。高模 5,176 tris / 2048² 仅作源文件保留，不参与运行时。
- 重建：`OnEnable` / `Start` 检查 `_hearts`；域重载或组件重新启用后自动重建 3D 心形，并把 Heart1~3 Image 重新设为透明，避免红圈占位复现。
- 场景：`Gameplay.unity`、`SurvivalDodge_Verify_v01.unity` 均已接线；Gameplay 已实测 HP 3→2→1→0。

---

## 5.2 2D HUD 顶栏 / 胶囊 / 暂停（v1.2 实际实现）

- 精灵：`Assets/Art/UI/HUD/ui_hud_topbar.png`（1080×160，9-slice 24）、`ui_hud_timer_capsule.png`（480×120，9-slice 24）、`ui_hud_wave_capsule.png`（300×96，9-slice 24，底部绿线）、`ui_hud_pause_button.png`（96×96，9-slice 24）；全部 `Image.Type.Sliced`。
- 布局（1080×1920 基准，SafeArea 内）：
  - TopBar：1000×160，顶部居中，白色 alpha 0.88。
  - TimerCapsule：480×120，左上 (56, 1900)；TimerText 420×110，字号 72，居中，`#383838`。
  - WaveCapsule：280×96，中心偏右 (692, 1888)；WaveText 280×80，字号 48，居中，`#383838`。
  - PauseButton：96×96，右上 (1010, 1890)，Label "II" 深灰。
  - HP 行：HPBar 上移到 y=1730（顶栏下 30 px）；Heart1~3 88×88，3D 爱心跟随锚点。
- 实现：`Assets/Scripts/Editor/HudLayoutSetup.cs`，菜单 `Tools/HUD/Apply 2D HUD Layout`；对 Gameplay / SurvivalDodge 各执行一次并保存。
- 注意：TimerText/WaveText 在 `HudCanvas.prefab` 实例内，不能改父级；胶囊作为 TopBar 的子物体插到文字之前；TMP 颜色/对齐需 `EditorUtility.SetDirty` 才写入场景覆盖。
- 验收：Gameplay 实测 3 满心（`Assets/Screenshots/hud_final_v01.png`）与 2 满 1 空（`hud_full_v03.png`）。

---

## 6. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 多个全屏界面同时弹出 | 按栈顺序，最顶层可见，下层被遮挡 |
| 设置界面修改音量 | 立即生效，不需要重启 |
| 结算界面点击重新开始 | 重新加载当前场景，重置所有状态 |
| Android 返回键 | 游戏中按返回暂停，主菜单按返回退出应用 |
| HUD 相机丢失 / `HUDPreview` 层缺失 | 3D 爱心不渲染；`HudHeart3DView` 在 Awake/OnEnable 报错并禁用。此时 2D Image 已透明，需要按 CR-20261109-01 §7 回滚 |
| 主相机未剔除 `HUDPreview` | 3D 爱心会被主相机重复渲染；接线时必须保证主相机 cullingMask 不含 Layer 8 |
| 分辨率/安全区变化 | 心形位置与尺寸每帧从 UI 锚点重算，自动跟随 CanvasScaler / SafeAreaFitter |
| TimerText / WaveText 在 HudCanvas 预制体实例内 | 不能改父级；胶囊作为 TopBar 子物体插到文字之前，文字颜色/对齐用 `EditorUtility.SetDirty` 写入场景覆盖 |
| HudHeart3DView 被重新启用 / 域重载 | OnEnable / Start 检查并重建 3D 心形，重新隐藏 Heart1~3 Image |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-02 | 初稿 | 基于 GDD 界面规划撰写 |
| v1.1 | 2026-11-09 | 新增 §5.1 三渲二 HUD 爱心、HUD 相机/层、HudHeart3DView | CR-20261109-01，用户要求三渲二 |
| v1.2 | 2026-11-09 | 新增 §5.2 2D 顶栏/胶囊/暂停；补 OnEnable 重建与预制体实例注意事项 | P0-2 HUD 其余元素落地 |
