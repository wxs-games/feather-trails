# 07-Visual 技术设计

## 贴地石块与植被风摆

石块以地面碰撞网格的中心与周围四点采样为依据，仅抬高埋得过深的实例，并保留底部埋入量。保留路面踏石及地表贴花的原设计。阻挡石模型和碰撞体由同一实例承载。

每关的 `VegetationWind` 在场景启动时设置植物根部高度、影响范围、幅度和相位。顶点 Shader 按游戏时间与世界位置产生风摆，随离根高度加大，阴影使用同一顶点计算。棕榈仅绑定叶片材质，地表贴花、仙人掌与碰撞保持原状。材质启用 GPU Instancing，Android GPU 帧耗待实测。

## 遗迹守卫特效（R-VIS-007）

领域点亮（R-VIS-009）使用现有贴地网格和地面材质。守卫首次合法落位时，把圆心到守卫的方位传入材质，按沿圆周离该方位的距离计算双向亮边。边界自生成帧起生效，淡色轮廓即时标示边界。点亮进度跟随战斗时钟，默认 0.52 秒，完成后保留满进度，跟随结算隐藏。

`RuinsBossEncounter` 在登场、蓄力和砸击时调用 `RuinsBossVfx`。四张地面网格由地面碰撞采样，复用一个材质并用 `MaterialPropertyBlock` 推进动效。登场与蓄力在守卫脚下播放，红圈与砸击固定在攻击落点。场景配置光点、尘土、火星和碎石粒子。红圈的直径和蓄力时间由原有攻击参数传入。

地面效果跨悬崖边界时，在有效采样点和界外采样点之间细分，裁出贴近可走边缘的三角形。重用网格时先清理上一次的拓扑，确保边缘和开阔地可以连续交替施放。见 [TC-VIS-007](../../test/cases/07-Visual/TC-VIS-007.md)。

重踏额外光效（R-VIS-008）采用 512 × 512、24 FPS、1 秒的纯黑底源片，解码后压至每格 256 × 256，按从左到右、从上到下填入 8 × 4 的图集。运行时使用砸击贴地网格的同一材质，仅砸击阶段采样图集，亮部叠加，黑底不产生可见遮盖。播放时长由场景定义为 1 秒，地面冲击和伤害时序仍按原攻击路径触发。Android 图集设为 ASTC 6×6；见 [TC-VIS-008](../../test/cases/07-Visual/TC-VIS-008.md)。

> 关联：requirements.md、Docs/gdd.md §七、Docs/ldd/wave-survival.md §6  
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-02

---

## 1. 系统总览（本模块）

视觉系统负责相机设置、主角/敌人模型与动画、FX 特效、主色板与场景亮度随波次变化。采用 Built-in 渲染管线（当前项目设置），不使用 URP。

---

## 2. 架构与类图

```
CameraController (MonoBehaviour)
  ├─ 固定俯视相机，跟随主角位置（XZ 平面），Y 轴固定高度
  └─ LateUpdate(): 维持相机位置在主角上方

VFXManager (MonoBehaviour)
  ├─ SpawnFX(string fxName, Vector3 position): 实例化特效预制体
  ├─ fx_dust_run: 移动粉尘特效
  ├─ fx_attack_hit: 攻击命中特效
  ├─ fx_level_up: 升级特效
  ├─ fx_pickup: 拾取特效
  ├─ fx_boss_skill: Boss 技能特效

ColorGradingController (MonoBehaviour)
  ├─ baseColor: Color (明亮黄绿色)
  ├─ waveDarkenFactor: float (每波 +20% 暗度)
  └─ UpdateSceneColor(int waveIndex): 根据波次调整场景环境光
```

---

## 3. 接口定义

```csharp
public interface IVFXPlayer
{
    void Play(string fxName, Vector3 position, Transform parent = null);
    void Stop(string fxName);
}

public interface ISceneColorController
{
    void SetWaveDarkness(float factor); // 0~1，0 为原色，1 为最暗
}
```

---

## 4. 数据流

### 特效播放流程
1. 玩家移动 → MovementController 抛出 OnMoveStarted → VFXManager.Play("fx_dust_run", position)
2. 攻击命中 → CombatController 抛出 OnAttackHit → VFXManager.Play("fx_attack_hit", targetPosition)
3. 升级 → ExperienceController 抛出 OnLevelUp → VFXManager.Play("fx_level_up", playerPosition)
4. 拾取经验球 → ExperienceController 抛出 OnPickup → VFXManager.Play("fx_pickup", pickupPosition)
5. Boss 技能 → Boss 抛出 OnBossSkill → VFXManager.Play("fx_boss_skill", bossPosition)

### 场景亮度变化流程
1. WaveManager 波次切换 → 抛出 OnWaveChanged → ColorGradingController.SetWaveDarkness(factor)
2. factor = 0.2^(waveIndex-1)，每波场景整体暗度增加 20%

---

## 5. 配置项

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| cameraDistance | float | 19 | 相机与主角距离（Y 轴） |
| cameraAngle | float | 55 | 相机俯视角度（度） |
| baseColor | Color | (0.8, 0.9, 0.4) | 明亮黄绿色 |
| darkenPerWave | float | 0.2 | 每波暗度增加比例 |
| fxPoolSize | int | 20 | 特效对象池大小 |

---

## 6. 动画集

| 单位 | 动画状态 | 说明 |
|------|---------|------|
| 玩家（鸭子） | Idle/Run/Attack/Hurt/Die | 核心动作 |
| 小怪 A | Idle/Move/Attack/Hurt/Die | 直线追击 |
| 小怪 B | Idle/Move/Attack/Hurt/Die | 跳跃攻击 |
| 小怪 C | Idle/Move/Attack/Hurt/Die | 远程投掷 |
| Boss | Idle/Move/AttackA/AttackB/Hurt/Die | 3 阶段，不同攻击动画 |

---

## 7. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 特效预制体缺失 | 记录警告，不播放，游戏继续 |
| 主角模型缺失 | 使用胶囊体占位，标记为占位资源 |
| 场景暗度超过 1.0 | 限制在 1.0 以内，不再变暗 |
| Android 真机特效卡顿 | 减少粒子数量，使用简单 billboard 替代 mesh 粒子 |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-02 | 初稿 | 基于 GDD 视觉风格与 LDD 资源需求撰写 |
