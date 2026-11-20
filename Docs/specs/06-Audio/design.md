# 06-Audio 技术设计

> 关联：requirements.md、Docs/gdd.md §六、Docs/ldd/wave-survival.md §6  
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-02

---

## 1. 系统总览（本模块）

音频系统负责 BGM（主菜单/游戏中/Boss）和音效（移动/攻击命中/升级/拾取/受伤/敌人死亡/UI 点击）以及环境音（风声、鸟鸣）。支持 BGM/音效分开音量控制。

音频来源：优先使用工具箱 `audio-synth` 程序化合成（零素材生成 8-bit 风格），若不满足再补充轻量音频剪辑。

---

## 2. 架构与类图

```
AudioManager (MonoBehaviour, DontDestroyOnLoad)
  ├─ bgmSource: AudioSource (循环播放)
  ├─ sfxSource: AudioSource (一次性播放)
  ├─ envSource: AudioSource (环境音循环)
  ├─ bgmVolume: float (0~1)
  ├─ sfxVolume: float (0~1)
  ├─ PlayBGM(AudioClip clip): 播放 BGM，循环
  ├─ PlaySFX(AudioClip clip): 播放一次性音效
  ├─ PlayEnv(AudioClip clip): 播放环境音，循环
  ├─ SetBGMVolume(float v): 设置 BGM 音量
  └─ SetSFXVolume(float v): 设置音效音量

BGMClip (Enum): MainMenu / InGame / Boss
SFXClip (Enum): Move / AttackHit / LevelUp / Pickup / Hurt / EnemyDie / UIClick
```

---

## 3. 接口定义

```csharp
public interface IAudioManager
{
    void PlayBGM(BGMClip clip);
    void PlaySFX(SFXClip clip);
    void PlayEnv(AudioClip clip);
    void SetBGMVolume(float volume);
    void SetSFXVolume(float volume);
    void StopBGM();
    void PauseBGM();
    void ResumeBGM();
}
```

---

## 4. 数据流

### BGM 流程
1. 进入主菜单 → AudioManager.PlayBGM(MainMenu) → bgmSource.loop = true → 播放
2. 进入游戏 → AudioManager.PlayBGM(InGame) → 替换当前 BGM
3. Boss 出现 → AudioManager.PlayBGM(Boss) → 替换当前 BGM
4. Boss 死亡 → 可选：恢复 InGame BGM 或继续 Boss BGM

### 音效流程
1. 玩家移动 → CombatController 抛出事件 → AudioManager.PlaySFX(Move)
2. 攻击命中 → CombatController 抛出事件 → AudioManager.PlaySFX(AttackHit)
3. 升级 → ExperienceController 抛出事件 → AudioManager.PlaySFX(LevelUp)
4. 拾取经验球 → ExperienceController 抛出事件 → AudioManager.PlaySFX(Pickup)
5. 玩家受伤 → CombatController 抛出事件 → AudioManager.PlaySFX(Hurt)
6. 敌人死亡 → Enemy.Die() 抛出事件 → AudioManager.PlaySFX(EnemyDie)
7. UI 点击 → UIManager 抛出事件 → AudioManager.PlaySFX(UIClick)

---

## 5. 配置项

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| bgmVolume | float | 0.7 | BGM 默认音量 |
| sfxVolume | float | 0.8 | 音效默认音量 |
| envVolume | float | 0.5 | 环境音默认音量 |

---

## 6. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 音频剪辑缺失 | 记录警告，不播放，游戏继续 |
| 切换场景时 BGM 不应重启 | DontDestroyOnLoad，跨场景保持 |
| 游戏暂停时 BGM | 可选择暂停 BGM 或继续播放（建议继续） |
| Android 来电 | OnApplicationFocus(false) 暂停所有音频，恢复后继续 |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-02 | 初稿 | 基于 GDD 音效与音乐撰写 |
