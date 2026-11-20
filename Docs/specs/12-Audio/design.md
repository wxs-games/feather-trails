# 12-Audio 音频策划技术设计

## 第三关遗迹守卫（R-AUD-007）

`RuinsBossVfx` 在 `PlayArrival`、`PlaySlam` 中播放各自绑定的音效。音源以 2D 单次播放，使用现有的 `AudioListener.volume` 总音量。守卫退场时停止播放。两个单声道源文件由原创合成制作，44.1 kHz、16 位，Unity 使用 ADPCM 并预载。

> 关联：requirements.md、Docs/gdd.md §三.6、Docs/audio/audio-spec.md
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-03

---

## 1. 系统总览（本模块）

音频策划模块负责定义音频的总线结构、混音目标、音乐曲目、逐事件音效表、实现约定、命名格式与质检标准，作为音频制作、程序接入、质检验收的唯一真源。

---

## 2. 架构与类图

```
Audio Spec (Docs/audio/audio-spec.md)
  ├─ §2 总线与混音（Master/Music/SFX/Ambience/Voice）
  ├─ §3 音乐（BGM01 主菜单 / BGM02 游戏中 / BGM03 Boss）
  ├─ §4 音效事件表（6 种 SFX + 环境 + BGM）
  ├─ §5 语音（如适用，本项目暂无）
  ├─ §6 实现约定（Unity AudioSource 池 / AudioMixer / PlayOneShot）
  ├─ §7 命名、格式与导入（sfx_*/bgm_*/amb_* 命名规则）
  ├─ §8 质检（削顶/静音/RMS/循环接缝/重复疲劳/事件覆盖）
  └─ §9 验收标准（所有 Event ID 有资源，混音达标，循环无缝）
```

---

## 3. 接口定义（与程序衔接）

音频策划不定义 C# 接口，但定义以下与程序衔接的规范：

| 衔接点 | 规范 | 对应技术模块 |
|--------|------|-------------|
| 播放方式 | AudioSource 对象池 + AudioMixer + PlayOneShot | 所有需要播放音频的模块 |
| 事件调用 | 程序按 Event ID 调用，不按文件名猜 | 02-Combat、03-Upgrade、05-UI、09-EnemyAI、10-Pickup |
| 暂停行为 | `AudioListener.pause` 或 Mixer 快照；UI 音例外（继续播放） | 08-GameManager（暂停/恢复） |
| 切后台 | `OnApplicationPause` 暂停/恢复，避免后台耗电 | 08-GameManager |
| 音量设置 | Music/SFX/UI 分开滑杆，存 PlayerPrefs/存档 | 05-UI、08-GameManager |
| 3D 音 | 2D 游戏默认 2D，需要方位时用 spatial blend | 02-Combat、10-Pickup |

---

## 4. 总线与混音规范

### 4.1 总线结构

```
Master
├─ Music（主菜单/游戏中/Boss BGM）
├─ SFX
│  ├─ Combat（攻击命中/受伤/敌人死亡）
│  ├─ World（移动/拾取）
│  └─ UI（点击/返回）
└─ Ambience（环境音，本项目暂无）
```

### 4.2 混音目标

| 总线 | 目标响度 | 峰值上限 | 备注 |
|------|----------|----------|------|
| Master | -14 LUFS（移动端可 -16） | -1 dBTP | 以平台/参考曲为准 |
| Music | -18 LUFS | -3 dBTP | 循环曲 |
| SFX | -12~-16 LUFS | -1 dBTP | 短促，按事件归一 |
| UI | -18 LUFS | -3 dBTP | 比战斗音轻 |

### 4.3 混音规则

- UI 音与战斗音**分别归一化**，不要统一拉到 1.0
- 同时播放上限：20 个；超出按优先级/距离/冷却淘汰
- 暂停/切后台：Music 压低或暂停，UI 保留；恢复时淡入
- 静音/音量 0 时不能有"漏音"（Mixer 总线下也要静）

---

## 5. 音乐规格（基于 GDD 已确认：3 首 BGM）

| ID | 曲名 | 使用场景 | BPM | 调性 | 时长 | 循环 | 强度层 | 备注 |
|----|------|----------|-----|------|------|------|--------|------|
| BGM01 | 主菜单音乐 | 主菜单界面 | 120 | C 大调 | 60~90s | 是 | — | 轻快欢快 |
| BGM02 | 游戏中音乐 | 第 1~3 波及无限循环 | 128 | C 大调 | 90~120s | 是 | — | 紧张刺激 |
| BGM03 | Boss 音乐 | Boss 出现阶段 | 140 | E 小调 | 60~90s | 是 | 阶段 | 3 阶段可变强度 |

### 循环规范
- 循环曲必须无缝；不要用交叉淡化掩盖接缝
- 多留尾拍，只取前 N 拍做循环；接缝跳变不大于内部典型跳变
- 固定随机种子/版本，保证可回归
- 战斗/探索切换用分段/分层或短过渡，不做硬切

---

## 6. 音效事件表（基于 GDD 已确认：6 种 SFX）

| Event ID | 触发 | 资源名 | 总线 | 响度 | 循环 | 变体 | 优先级 | 冷却 | 空间化 | 备注 |
|----------|------|--------|------|------|------|------|--------|------|--------|------|
| `sfx.player.move` | 玩家移动 | `sfx_player_move.wav` | SFX/World | -16 LUFS | 否 | 3 | 中 | 0.1s | 2D | 脚步声，高频需冷却 |
| `sfx.attack.hit` | 攻击命中 | `sfx_attack_hit.wav` | SFX/Combat | -14 LUFS | 否 | 3 | 高 | 0.05s | 2D | 与 FX 同步 |
| `sfx.level.up` | 升级 | `sfx_level_up.wav` | SFX/Combat | -14 LUFS | 否 | 2 | 高 | 1.0s | 2D | 经验达阈值时触发 |
| `sfx.pickup` | 拾取 | `sfx_pickup.wav` | SFX/World | -14 LUFS | 否 | 2 | 中 | 0.2s | 2D | 经验球/HP 补给拾取 |
| `sfx.player.hurt` | 受伤 | `sfx_player_hurt.wav` | SFX/Combat | -14 LUFS | 否 | 2 | 高 | 0.5s | 2D | 不盖过语音 |
| `sfx.enemy.die` | 敌人死亡 | `sfx_enemy_die.wav` | SFX/Combat | -14 LUFS | 否 | 2 | 中 | 0.3s | 2D | |
| `sfx.ui.click` | UI 点击 | `sfx_ui_click.wav` | SFX/UI | -18 LUFS | 否 | 2 | 低 | 0.05s | 2D | |
| `sfx.ui.back` | 返回 | `sfx_ui_back.wav` | SFX/UI | -18 LUFS | 否 | 1 | 低 | 0.1s | 2D | |
| `bgm.menu` | 主菜单音乐 | `bgm_menu.wav` | Music | -18 LUFS | 是 | — | — | — | 2D | 循环 |
| `bgm.gameplay` | 游戏中音乐 | `bgm_gameplay.wav` | Music | -18 LUFS | 是 | — | — | — | 2D | 循环 |
| `bgm.boss` | Boss 音乐 | `bgm_boss.wav` | Music | -18 LUFS | 是 | — | — | — | 2D | 循环，3 阶段 |

### 音效规则
- 至少覆盖：移动、攻击命中、升级、拾取、受伤、死亡、UI 点击/返回、关卡 BGM
- 事件表为空 = 音频还没设计，不是"程序自己找"
- 同一事件多文件随机，避免机关枪重复
- 高频事件（脚步/命中）必须设冷却

---

## 7. 实现约定（Unity）

| 项 | 约定 |
|----|------|
| 播放方式 | AudioSource 对象池 + AudioMixer + PlayOneShot |
| 池大小 | 20，超出按优先级淘汰 |
| Mixer | `Master/Music/SFX/Ambience/Voice` 快照 |
| 暂停 | `AudioListener.pause` 或 Mixer 快照；UI 音例外 |
| 切后台 | `OnApplicationPause` 暂停/恢复，避免后台耗电 |
| 3D 音 | 2D 游戏默认 2D；需要方位时用 spatial blend |
| 遮挡 | 无（2D 游戏） |
| 随机变体 | 同事件多文件随机，避免机关枪重复 |
| 冷却 | 高频事件（脚步/命中）必须设冷却 |
| 音量设置 | Music/SFX/UI 分开滑杆，存 PlayerPrefs/存档 |

---

## 8. 命名、格式与导入

| 项 | 规则 |
|----|------|
| 命名 | `sfx_{类别}_{动作}.wav`、`bgm_{场景}.wav`、`amb_{场景}.wav` |
| 源格式 | 44.1 kHz / 16-bit / WAV |
| 单声道/立体声 | SFX 单声道；BGM 立体声 |
| 循环 | BGM 设 Loop；SFX 不循环 |
| Unity Load Type | 短 SFX `Decompress On Load`；长 BGM `Streaming` |
| Compression | 移动端 Vorbis，按内存/质量权衡 |
| 预加载 | 关键 UI/战斗音预加载，避免首次卡顿 |

---

## 9. 质检标准

| 项 | 工具/方法 | 通过标准 |
|----|----------|----------|
| 削顶 | 波形检查 | 峰值 ≤ 0 dBFS，最好 ≤ -1 dBTP |
| 静音/空白 | 波形/时长 | 无意外长静音 |
| RMS/响度 | 检查工具 | 在目标区间 |
| DC 偏移 | 检查工具 | 接近 0 |
| 循环接缝 | 波形对比 | 拼接跳变 ≤ 内部典型跳变 |
| 重复疲劳 | 试听 10 次 | 不刺耳、不烦 |
| 事件覆盖 | 对照本表 | 所有 Event ID 有资源 |
| 混音 | 实机试听 | UI 不盖战斗、危险提示清楚 |

---

## 10. 验收标准

- [ ] 第 6 节所有 Event ID 有资源且已接入
- [ ] 总线/混音目标达标，实机无爆音/削顶
- [ ] BGM 循环无缝
- [ ] 高频事件有变体 + 冷却，无明显重复疲劳
- [ ] 暂停/切后台/静音行为正确
- [ ] 音量设置可持久化
- [ ] 命名/导入设置符合规范
- [ ] 授权/来源已记录（采购/外包/开源）

---

## 11. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-03 | 初稿 | 基于 GDD §三.6 音频部分，补齐 G2 音频策划产物 |
