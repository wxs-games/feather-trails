# 08-GameManager 技术设计

> 关联：requirements.md、Docs/gdd.md §三.4
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-03

---

## 1. 系统总览（本模块）

游戏状态机模块负责协调整个游戏的流程状态转换：主菜单 → 游戏中 → 暂停/升级选技能 → 失败/通关结算 → 主菜单。

不直接处理战斗、波次、UI 具体逻辑，只负责状态转换和协调其他模块（通过事件/接口）。

---

## 2. 架构与类图

```
GameConfig (ScriptableObject)
  ├─ sessionDurationMin: float = 3
  ├─ sessionDurationMax: float = 5
  ├─ waveCountToWin: int = 3

GameState (枚举)
  ├─ MainMenu
  ├─ Playing
  ├─ Paused
  ├─ LevelUp
  ├─ GameOver
  ├─ Victory

GameManager (MonoBehaviour, DontDestroyOnLoad)
  ├─ _currentState: GameState
  ├─ _sessionTimer: float
  ├─ _isPaused: bool
  ├─ StartGame(): 进入 Playing，重置计时器
  ├─ Pause(): 进入 Paused，Time.timeScale = 0
  ├─ Resume(): 回到 Playing，Time.timeScale = 1
  ├─ RequestLevelUp(): 进入 LevelUp，Time.timeScale = 0
  ├─ OnLevelUpCompleted(): 回到 Playing，Time.timeScale = 1
  ├─ OnPlayerDied(): 进入 GameOver，显示失败结算
  ├─ OnSessionTimeReached(): 进入 Victory，显示通关结算
  └─ Update(): 仅在 Playing 状态下递增 _sessionTimer

IGameManager (接口)
  ├─ GameState CurrentState { get; }
  ├─ float SessionTime { get; }
  ├─ void StartGame()
  ├─ void Pause()
  ├─ void Resume()
  ├─ void RequestLevelUp()
  ├─ void OnLevelUpCompleted()
  ├─ void OnPlayerDied()
```

---

## 3. 接口定义

```csharp
public enum GameState
{
    MainMenu,
    Playing,
    Paused,
    LevelUp,
    GameOver,
    Victory
}

public interface IGameManager
{
    GameState CurrentState { get; }
    float SessionTime { get; }
    event Action<GameState> OnStateChanged;
    void StartGame();
    void Pause();
    void Resume();
    void RequestLevelUp();
    void OnLevelUpCompleted();
    void OnPlayerDied();
    void OnSessionTimeReached();
}
```

---

## 4. 数据流

1. 主菜单 → 点击开始 → `StartGame()` → `CurrentState = Playing`，`_sessionTimer = 0`
2. Playing → 经验达阈值 → `RequestLevelUp()` → `CurrentState = LevelUp`，`Time.timeScale = 0`
3. LevelUp → 选完技能 → `OnLevelUpCompleted()` → `CurrentState = Playing`，`Time.timeScale = 1`
4. Playing → 玩家 HP=0 → `OnPlayerDied()` → `CurrentState = GameOver`，显示失败结算
5. Playing → `_sessionTimer >= sessionDuration` → `OnSessionTimeReached()` → `CurrentState = Victory`，显示通关结算
6. 任意状态 → 点击暂停 → `Pause()` → `CurrentState = Paused`，`Time.timeScale = 0`
7. Paused → 点击继续 → `Resume()` → 回到前一状态，`Time.timeScale = 1`

---

## 5. 配置项（ScriptableObject）

### GameConfig

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| sessionDurationMin | float | 3 | 单局最短时长（分钟） |
| sessionDurationMax | float | 5 | 单局最长时长（分钟） |
| waveCountToWin | int | 3 | 通关所需波次数 |

---

## 6. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 重复调用 StartGame | 忽略，若已在 Playing 状态 |
| LevelUp 期间玩家死亡 | 先处理死亡，CurrentState = GameOver，忽略未完成的 LevelUp |
| 暂停期间波次结束 | 波次事件在 Paused 状态下不触发，恢复后继续 |
| 多个状态同时请求 | 按优先级：GameOver/Victory > LevelUp > Paused > Playing |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-03 | 初稿 | 从 Combat/WaveSystem/UI 中抽出独立游戏状态机模块 |
