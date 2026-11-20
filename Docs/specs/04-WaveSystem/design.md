# 04-WaveSystem 技术设计

## 守卫领域（R-WAV-010）

守卫技能（R-WAV-011）由 `RuinsBossEncounter` 循环调度，常规恢复间隔 1.35 秒。预判砸击以当前移动目标和实测速度预测 0.52 秒的移动量，寻找域内非障碍落点，半径 2.55，前摇 0.86 秒。裂地直线将领域圆盘与一条通过出招时玩家位置的带状面相交，半宽 1.85，前摇 0.8 秒。外环震荡以领域圆心为中心，安全半径 4.4，前摇 1.15 秒。三招出预警即锁定，`RuinsBossStrike` 把同一归一化范围交给 CPU 命中与贴地材质。攻击各扣 1 点，领域和结算继续按 45～60 秒流程驱动。

短片结束后调用 `EnterBossDuel`，立刻停用已生成小怪并清空后续生成队列。小怪子节点上的对象池飞弹随之失效。第一次找到守卫合法落位时，两者位置中点作为固定领域圆心，实际半径由 `RuinsBossEncounter` 的场景配置提供。`MovementController` 用水平圆截取每帧位移、点击目标、击退和瞬移射线，地面与碰撞保持原检测。守卫重新落位也检查领域与脚下空间。`RuinsBossVfx` 复用贴地裁切网格与青紫色边界着色；攻击红圈仍由独立的攻击半径驱动。结算或关卡离开时撤除移动限制和边界表现。

## 遗迹守卫登场视频（R-WAV-009）

第三关的 `RuinsBossEncounter` 收到第 4 波事件后，请求 `RuinsBossEntranceVideo` 播放场景绑定的 `VideoClip`。播放控制器提前准备视频，在持有暂停期间用非缩放时钟播放。透明全屏层先拦截操作，首个解码画面到达后显示视频。结束回调和非缩放超时都通过同一条释放路径恢复时间、音频和操作。波次生成队列和生存计时随战斗暂停。演出结束后守卫按原来的玩家附近落位规则登场并进入常规攻击间隔；同局再次入镜沿用场内符阵。重新开始生存时，第 1 波事件重置播放标记。

## 遗迹守卫登场（R-WAV-008）

第三关的 `RuinsBossEncounter` 订阅波次事件，在第 4 波以玩家位置、移动方向和跟随相机筛选登场点。候选点复用 `MovementController` 的地面和障碍检测，并优先保证 Boss 整个模型入镜。没有可用点时按配置间隔重试。出招间歇根据模型包围盒判断 Boss 是否已离开镜头，离开时再次筛选落脚位置。攻击前摇继续由原有落点红圈和动画驱动。

> 关联：requirements.md、Docs/gdd.md §三.3、Docs/ldd/wave-survival.md §4  
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-02

---

## 1. 系统总览（本模块）

波次系统负责敌人刷新、波次管理、难度递增、Boss 出现。采用**波次表驱动**模式：每波敌人组成、数量、出生方式、间隔来自配置，Boss 死亡后进入无限循环。

---

## 2. 架构与类图

```
WaveConfig (ScriptableObject)
  ├─ waveDefinitions: WaveData[]
  ├─ spawnInterval: float = 5.0
  ├─ maxConcurrentEnemies: int = 20

WaveData (ScriptableObject)
  ├─ waveIndex: int
  ├─ enemySpawns: EnemySpawn[] (类型、数量、出生延迟)
  ├─ bossSpawn: BossSpawn (可选)

WaveManager (MonoBehaviour, DontDestroyOnLoad)
  ├─ currentWaveIndex: int
  ├─ enemiesAlive: int
  ├─ waveTimer: float
  ├─ isWaveActive: bool
  ├─ StartNextWave(): 生成下一波敌人
  ├─ OnEnemyDied(): enemiesAlive--，检查波次是否清完
  ├─ OnBossDied(): 进入无限循环模式
  └─ Update(): 处理波次计时器、敌人出生

EnemySpawner (MonoBehaviour)
  ├─ Spawn(EnemyType type, Vector3 position): 实例化敌人预制体
  ├─ SpawnBoss(): 实例化 Boss，播放登场动画
```

---

## 3. 接口定义

```csharp
public interface IWaveSystem
{
    int CurrentWave { get; }
    int EnemiesAlive { get; }
    bool IsWaveActive { get; }
    event Action<int> OnWaveStarted;
    event Action<int> OnWaveCompleted;
    event Action OnBossDied;
    void StartNextWave();
}

public interface IEnemySpawner
{
    GameObject SpawnEnemy(EnemyType type, Vector3 position);
    GameObject SpawnBoss(Vector3 position);
}
```

---

## 4. 数据流

### 正常波次流程
1. 游戏开始 → WaveManager 启动第 1 波计时器（30 秒或移动≥3 次触发）
2. 计时器到达 → EnemySpawner 按 waveDefinitions 生成敌人 → isWaveActive = true
3. 敌人死亡 → WaveManager.OnEnemyDied() → enemiesAlive--
4. enemiesAlive == 0 → 波次清完 → waveTimer = 5 秒空档 → StartNextWave()
5. 第 3 波 Boss 死亡 → WaveManager.OnBossDied() → 进入无限循环

### 无限循环流程
1. Boss 死亡后 → currentWaveIndex++，enemyCount = 前一波 + 3，hpMultiplier = 1.2^(waveIndex-3)
2. 按新的数量和血量生成敌人
3. 重复步� 2-4 的正常流程

---

## 5. 配置项（ScriptableObject）

### WaveConfig
| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| spawnInterval | float | 5.0 | 波次间隔空档（秒） |
| maxConcurrentEnemies | int | 20 | 场景内最大同时存在敌人数 |

### WaveData（每波）
| 字段 | 类型 | 示例值 | 说明 |
|------|------|---------|------|
| waveIndex | int | 1 | 波次编号 |
| enemySpawns | EnemySpawn[] | 见下表 | 该波敌人出生列表 |

### EnemySpawn
| 字段 | 类型 | 示例 | 说明 |
|------|------|-------|------|
| enemyType | EnemyType | A | 敌人类型 |
| count | int | 5 | 数量 |
| spawnDelay | float | 1.0 | 间隔出生延迟（秒） |

### 波次数据表

| 波次 | 小怪 A | 小怪 B | 小怪 C | Boss | 间隔 |
|------|--------|--------|--------|------|------|
| 第 1 波 | 5 | 0 | 0 | 0 | 1 秒依次出生 |
| 第 2 波 | 5 | 3 | 0 | 0 | A 间隔 1 秒，B 间隔 2 秒 |
| 第 3 波 | 3 | 3 | 2 | 1 | 小怪边缘出生，Boss 中央出生 |
| 第 4 波+ | 递增 +3 | - | - | - | 无限循环 |

---

## 6. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 场景内敌人达到 20 只 | 新敌人排队，不一次性全部刷出 |
| Boss 阶段切换 | Boss 短暂无敌 1 秒，不计入 enemiesAlive |
| 波次间隔玩家死亡 | 计时器停止，显示失败结算 |
| 无限循环血量溢出 | 血量用 float 存储，不设上限 |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-02 | 初稿 | 基于 GDD 难度与节奏与 LDD 波次表撰写 |
