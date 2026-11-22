using System;
using System.Collections.Generic;
using UnityEngine;
using CasualPrototype.Combat;
using CasualPrototype.EnemyAI;
using CasualPrototype.Core;

namespace CasualPrototype.WaveSystem
{
    /// <summary>
    /// 波次与生存系统控制器（Docs/specs/04-WaveSystem requirements v1.1）。
    /// 职责：
    ///  1. 生存计时，满 <see cref="WaveSystemConfig.SurvivalDuration"/> 秒判定过关（R-WAV-007）；
    ///  2. 按时间自动推进波次，不清场也推进（R-WAV-005）；
    ///  3. 在玩家周围环形随机点生成敌人，并遵守同屏上限（R-WAV-006）；
    ///  4. 订阅玩家死亡事件判定失败（R-WAV-007）；
    ///  5. 通过事件对外广播，UI 只订阅不持有游戏状态（AGENTS.md 系统解耦）。
    /// Update() 内零 GC：无 LINQ、无字符串拼接、无 Instantiate 之外的分配。
    /// </summary>
    public sealed class WaveSystemController : MonoBehaviour
    {
        /// <summary>波次开始：参数为波次号（从 1 开始）。</summary>
        public event Action<int> OnWaveStarted;

        /// <summary>生存计时更新：参数为（已存活秒数, 总时长）。</summary>
        public event Action<float, float> OnTimerChanged;

        /// <summary>存活敌人数变化：参数为当前存活数。</summary>
        public event Action<int> OnEnemyCountChanged;

        /// <summary>过关（生存满 60 秒且未死亡）。</summary>
        public event Action OnSurvived;

        /// <summary>失败（玩家 HP 归零）。</summary>
        public event Action OnDefeated;
        public event Action<int> OnLevelStarted;

        [Header("配置")]
        [Tooltip("波次与生存数值配置（ScriptableObject）")]
        [SerializeField]
        private WaveSystemConfig _config;

        [SerializeField, Min(1)] private int _sceneLevel = 1;
        [SerializeField] private string _nextLevelScene = "Gameplay_Level2";


        [Header("引用")]
        [Tooltip("玩家 Transform；同时用于取玩家身上的 PlayerHealth")]
        [SerializeField]
        private Transform _player;

        [Tooltip("小怪 A 的预制体（直线追击）")]
        [SerializeField]
        private GameObject _enemyAPrefab;

        [Tooltip("小怪 B 的预制体（跳跃攻击）")]
        [SerializeField]
        private GameObject _enemyBPrefab;

        [Tooltip("小怪 C 的预制体（远程投掷）")]
        [SerializeField]
        private GameObject _enemyCPrefab;

        [Tooltip("生成的敌人挂到此父节点下；留空则挂在场景根")]
        [SerializeField]
        private Transform _enemyParent;

        [Header("调试")]
        [Tooltip("是否自动开始生存计时（关闭后需手动调用 BeginSurvival）")]
        [SerializeField]
        private bool _autoStart = true;

        [Tooltip("输出关键节点日志（波次开始、生成、结算）")]
        [SerializeField]
        private bool _logEvents = true;

        [Header("运行时状态（只读）")]
        [SerializeField]
        private float _survivalTimer;

        [SerializeField]
        private int _currentWaveIndex;

        [SerializeField]
        private int _aliveEnemies;

        [SerializeField]
        private bool _isRunning;

        [SerializeField]
        private bool _isResolved;

        private PlayerHealth _playerHealth;
        private float _spawnStaggerTimer;
        private int _pendingA;
        private int _pendingB;
        private int _pendingC;
        private bool _spawnQueueActive;
        private bool _bossDuel;
        private readonly List<GameObject> _spawnedEnemies = new List<GameObject>();
        private readonly List<EnemyAIController> _spawnedAi = new List<EnemyAIController>();
        private readonly List<EnemyHealth> _spawnedHealth = new List<EnemyHealth>();
        private readonly List<EnemyProjectile> _retireProjectileBuffer = new List<EnemyProjectile>();
        private Camera _spawnCamera;
        private int _spawnedCCount;
        private int _currentLevel = 1;
        private int _highestUnlockedLevel = 1;

        /// <summary>是否正在计时。</summary>
        public bool IsRunning => _isRunning;

        /// <summary>已结算（胜或负）。</summary>
        public bool IsResolved => _isResolved;
        public int CurrentLevel => _currentLevel;
        public int HighestUnlockedLevel => _highestUnlockedLevel;
        public string CurrentWaveHint => _config != null ? _config.GetWave(_currentWaveIndex).Hint : null;

        /// <summary>已生存秒数（封顶到总时长）。</summary>
        public float SurvivalTimer => Mathf.Min(_survivalTimer, _config != null ? _config.SurvivalDuration : 0f);

        /// <summary>当前波次号（从 1 开始；未开始为 0）。</summary>
        public int CurrentWave => _currentWaveIndex + 1;

        /// <summary>配置的总波次数（HUD 显示“第 N 波/总数”用）。</summary>
        public int TotalWaves => _config != null ? _config.WaveCount : 0;

        /// <summary>场上存活敌人数。</summary>
        public int AliveEnemies => _aliveEnemies;

        /// <summary>剩余生存秒数（不小于 0）。</summary>
        public float RemainingTime => Mathf.Max(0f, (_config != null ? _config.SurvivalDuration : 0f) - _survivalTimer);

        private void Awake()
        {
            _spawnCamera = Camera.main;
            _currentLevel = _sceneLevel;
            _highestUnlockedLevel = Mathf.Max(1, AccountLevelProgress.GetUnlockedLevel());
            if (_player != null)
            {
                // 组件引用在 Awake 缓存，不在 Update 里 GetComponent（AGENTS.md 约定）
                _playerHealth = _player.GetComponentInParent<PlayerHealth>();
                var movement = _player.GetComponentInParent<MovementController>();
                if (movement != null)
                    movement.ConfigureEnemyBodyBlocking(CanPlayerCollideWithEnemyBodies, EnemyAIController.ClipPlayerStep);
            }
        }

        private bool CanPlayerCollideWithEnemyBodies() =>
            _playerHealth == null || (!_playerHealth.IsInvincible && !_playerHealth.IsDead);

        private void OnEnable()
        {
            if (_playerHealth != null)
            {
                _playerHealth.OnDied += HandlePlayerDied;
            }
        }

        private void OnDisable()
        {
            if (_playerHealth != null)
            {
                _playerHealth.OnDied -= HandlePlayerDied;
            }
        }

        private void Start()
        {
            int carriedHp = LevelSceneFlow.ConsumeCarriedHp();
            if (carriedHp > 0 && _playerHealth != null) _playerHealth.RestoreForLevelTransition(carriedHp);
            if (_autoStart)
            {
                BeginSurvival();
            }
        }

        /// <summary>开始生存计时并触发第 1 波。</summary>
        public void BeginSurvival()
        {
            if (_config == null)
            {
                Debug.LogError("[WaveSystemController] 未配置 WaveSystemConfig，生存流程无法开始。", this);
                return;
            }

            _bossDuel = false;
            _survivalTimer = 0f;
            _currentWaveIndex = -1;
            _isRunning = true;
            _isResolved = false;

            if (_logEvents)
            {
                Debug.Log("[WaveSystemController] 生存开始，目标 " + _config.SurvivalDuration + " 秒，共 " + _config.WaveCount + " 波");
            }

            // 立即进入第 1 波（0 秒时刻）
            AdvanceWave();
        }

        internal void EnterBossDuel()
        {
            if (_bossDuel) return;

            _bossDuel = true;
            _spawnQueueActive = false;
            _pendingA = _pendingB = _pendingC = 0;
            for (int i = 0; i < _spawnedEnemies.Count; i++)
            {
                if (_spawnedHealth[i] != null) _spawnedHealth[i].OnDied -= HandleEnemyDied;
                GameObject enemy = _spawnedEnemies[i];
                if (enemy == null) continue;
                // Projectiles are pooled under their owning enemy and retire with it.
                enemy.SetActive(false);
                Destroy(enemy);
            }
            _spawnedEnemies.Clear();
            _spawnedAi.Clear();
            _spawnedHealth.Clear();
            _aliveEnemies = 0;
            OnEnemyCountChanged?.Invoke(0);
        }

        /// <summary>从已解锁的最高关开始；未配置第二关时回退到第一关。</summary>
        public void BeginFromUnlockedLevel()
        {
            if (_highestUnlockedLevel > _currentLevel && _config != null && _config.NextLevelConfig != null)
            {
                LevelSceneFlow.LoadLevel(_nextLevelScene);
                return;
            }
            BeginSurvival();
        }

        private void Update()
        {
            if (!_isRunning || _isResolved || _config == null || Time.timeScale <= 0f)
            {
                return;
            }

            _survivalTimer += Time.deltaTime;

            OnTimerChanged?.Invoke(SurvivalTimer, _config.SurvivalDuration);

            // 按时间推进波次（R-WAV-005）：不清场也推进
            int targetWave = Mathf.FloorToInt(_survivalTimer / _config.WaveInterval);
            if (targetWave > _currentWaveIndex)
            {
                AdvanceWave();
                if (Time.timeScale <= 0f) return;
            }

            // 生成队列：按 _spawnStagger 逐个放怪，避免同一帧集中刷出
            if (_spawnQueueActive)
            {
                _spawnStaggerTimer -= Time.deltaTime;
                if (_spawnStaggerTimer <= 0f)
                {
                    _spawnStaggerTimer = _config.SpawnStagger;
                    SpawnOneFromQueue();
                }
            }

            // 过关判定（R-WAV-007）：满时长且玩家未死亡
            if (_survivalTimer >= _config.SurvivalDuration)
            {
                ResolveSurvival();
            }
        }

        /// <summary>推进到下一个波次并压入该波的生成队列。</summary>
        private void AdvanceWave()
        {
            _currentWaveIndex++;

            if (_currentWaveIndex >= _config.WaveCount)
            {
                // 配置波次用尽：不再生成新敌人，等待计时归零判定过关
                if (_logEvents)
                {
                    Debug.Log("[WaveSystemController] 配置波次已用尽（" + _config.WaveCount + " 波），等待生存计时结束");
                }
                return;
            }

            if (_bossDuel)
            {
                OnWaveStarted?.Invoke(_currentWaveIndex + 1);
                return;
            }

            WaveSystemConfig.WaveEntry wave = _config.GetWave(_currentWaveIndex);
            _pendingA += wave.CountA;
            _pendingB += wave.CountB;
            _pendingC += wave.CountC;
            _spawnQueueActive = true;
            _spawnStaggerTimer = 0f;

            if (_logEvents)
            {
                Debug.Log("[WaveSystemController] 第 " + (_currentWaveIndex + 1) + " 波开始：A×" + wave.CountA +
                          " B×" + wave.CountB + " C×" + wave.CountC + "（累计待生成 A" + _pendingA + " B" + _pendingB + " C" + _pendingC + "）");
            }

            OnWaveStarted?.Invoke(_currentWaveIndex + 1);
        }

        /// <summary>从队列取一个敌人生成；同屏达到上限时丢弃该请求（R-WAV-006）。</summary>
        private void SpawnOneFromQueue()
        {
            GameObject prefab = null;
            EnemyType type = EnemyType.A;

            if (_config.PrioritizeC && _pendingC > 0 && _enemyCPrefab != null)
            {
                int countC = CountAliveC();
                bool roomForC = _config.MaxConcurrentC <= 0 || countC < _config.MaxConcurrentC;
                if (!roomForC) roomForC = TryRetireOffscreen(EnemyType.C);
                if (roomForC && _aliveEnemies >= _config.MaxConcurrentEnemies)
                    roomForC = TryRetireOffscreenNonC();
                if (roomForC && _aliveEnemies < _config.MaxConcurrentEnemies)
                {
                    _pendingC--;
                    SpawnEnemy(_enemyCPrefab, EnemyType.C);
                    return;
                }
            }

            // 依次优先放 A → B → C；数量为 0 的跳过
            if (_pendingA > 0 && _enemyAPrefab != null)
            {
                _pendingA--;
                prefab = _enemyAPrefab;
                type = EnemyType.A;
            }
            else if (_pendingB > 0 && _enemyBPrefab != null)
            {
                _pendingB--;
                prefab = _enemyBPrefab;
                type = EnemyType.B;
            }
            else if (!_config.PrioritizeC && _pendingC > 0 && _enemyCPrefab != null)
            {
                _pendingC--;
                prefab = _enemyCPrefab;
                type = EnemyType.C;
            }
            else
            {
                _spawnQueueActive = _config.PrioritizeC && _pendingC > 0 && _enemyCPrefab != null;
                return;
            }

            int reserved = _config.PrioritizeC ? Mathf.Max(0, _config.ReservedCSlots - CountAliveC()) : 0;
            if (_aliveEnemies >= _config.MaxConcurrentEnemies - reserved)
            {
                // 上限已满：丢弃本次生成请求，不排队堆积
                if (_logEvents)
                {
                    Debug.Log("[WaveSystemController] 同屏上限 " + _config.MaxConcurrentEnemies + " 已达，放弃生成 " + type);
                }
                return;
            }

            SpawnEnemy(prefab, type);
        }

        private void SpawnEnemy(GameObject prefab, EnemyType type)
        {
            if (!TryGetSpawnPosition(prefab, out Vector3 spawnPosition)) return;
            GameObject instance = Instantiate(prefab, spawnPosition, Quaternion.identity, _enemyParent);
            _spawnedEnemies.Add(instance);
            instance.name = prefab.name + "_" + type;

            _aliveEnemies++;

            // 订阅死亡以维护存活计数；同时接线 AI 的追击目标
            var health = instance.GetComponent<EnemyHealth>();
            if (health != null)
            {
                health.OnDied += HandleEnemyDied;
            }

            var ai = instance.GetComponent<EnemyAIController>();
            _spawnedAi.Add(ai);
            _spawnedHealth.Add(health);
            if (ai != null && _player != null)
            {
                ai.SetTarget(_player);
            }
            if (ai != null && type == EnemyType.C && _config.PrioritizeC)
            {
                ai.SetInitialThrowDelay((_spawnedCCount % Mathf.Max(1, _config.MaxConcurrentC)) * _config.CThrowStagger);
                _spawnedCCount++;
            }

            OnEnemyCountChanged?.Invoke(_aliveEnemies);

            if (_logEvents)
            {
                Debug.Log("[WaveSystemController] 生成 " + type + " 于 " + spawnPosition + "，存活共 " + _aliveEnemies);
            }
        }

        private int CountAliveC()
        {
            int count = 0;
            for (int i = 0; i < _spawnedEnemies.Count; i++)
                if (_spawnedEnemies[i] != null && _spawnedEnemies[i].activeInHierarchy &&
                    _spawnedAi[i] != null && _spawnedAi[i].Type == EnemyType.C &&
                    (_spawnedHealth[i] == null || !_spawnedHealth[i].IsDead)) count++;
            return count;
        }

        private bool TryRetireOffscreenNonC()
        {
            return TryRetireOffscreen(EnemyType.A) || TryRetireOffscreen(EnemyType.B);
        }

        private bool TryRetireOffscreen(EnemyType type)
        {
            if (_spawnCamera == null || _player == null) return false;
            float minimumSquared = _config.RetireOffscreenDistance * _config.RetireOffscreenDistance;
            for (int i = 0; i < _spawnedEnemies.Count; i++)
            {
                GameObject enemy = _spawnedEnemies[i];
                EnemyAIController ai = _spawnedAi[i];
                EnemyHealth health = _spawnedHealth[i];
                if (enemy == null || !enemy.activeInHierarchy || ai == null || ai.Type != type ||
                    (health != null && health.IsDead) ||
                    (enemy.transform.position - _player.position).sqrMagnitude < minimumSquared) continue;
                if (ai.CurrentState == EnemyState.Throwing || ai.CurrentState == EnemyState.Jumping) continue;
                Vector3 viewport = _spawnCamera.WorldToViewportPoint(enemy.transform.position + Vector3.up);
                if (viewport.z > 0f && viewport.x >= -0.15f && viewport.x <= 1.15f && viewport.y >= -0.15f && viewport.y <= 1.15f) continue;
                enemy.GetComponentsInChildren(true, _retireProjectileBuffer);
                bool hasLiveProjectile = false;
                for (int j = 0; j < _retireProjectileBuffer.Count; j++)
                    if (_retireProjectileBuffer[j] != null && _retireProjectileBuffer[j].gameObject.activeInHierarchy)
                    {
                        hasLiveProjectile = true;
                        break;
                    }
                if (hasLiveProjectile) continue;
                if (health != null) health.OnDied -= HandleEnemyDied;
                _spawnedEnemies.RemoveAt(i);
                _spawnedAi.RemoveAt(i);
                _spawnedHealth.RemoveAt(i);
                enemy.SetActive(false);
                Destroy(enemy);
                _aliveEnemies = Mathf.Max(0, _aliveEnemies - 1);
                OnEnemyCountChanged?.Invoke(_aliveEnemies);
                return true;
            }
            return false;
        }

        /// <summary>在玩家周围环形随机点取生成位置（角度随机，半径来自配置）。</summary>
        private bool TryGetSpawnPosition(GameObject prefab, out Vector3 position)
        {
            Vector3 center = _player != null ? _player.position : Vector3.zero;

            // 环形随机：角度在 0~SpawnAngleJitter*2 范围内取随机，避免总是同一侧刷新
            float range = _config.SpawnAngleJitter;
            float initialAngle = UnityEngine.Random.Range(-range, range);
            float radius = EnemyAIController.GetBodyRadius(prefab.GetComponent<CapsuleCollider>());
            const int attempts = 12;
            for (int i = 0; i < attempts; i++)
            {
                float radians = (initialAngle + i * (360f / attempts)) * Mathf.Deg2Rad;
                Vector3 direction = new Vector3(Mathf.Sin(radians), 0f, Mathf.Cos(radians));
                position = center + direction * _config.SpawnRadius;
                if (EnemyAIController.IsBodySpaceFree(gameObject.scene, position, radius)) return true;
            }
            position = default;
            return false;
        }

        private void HandleEnemyDied()
        {
            _aliveEnemies = Mathf.Max(0, _aliveEnemies - 1);
            OnEnemyCountChanged?.Invoke(_aliveEnemies);
        }

        private void HandlePlayerDied()
        {
            if (!_isRunning || _isResolved)
            {
                return;
            }

            _isResolved = true;
            _isRunning = false;
            _spawnQueueActive = false;

            if (_logEvents)
            {
                Debug.Log("[WaveSystemController] 玩家死亡，判定失败（存活 " + SurvivalTimer + " 秒）");
            }

            OnDefeated?.Invoke();
        }

        private void ResolveSurvival()
        {
            if (_config.NextLevelConfig != null)
            {
                if (!UnityEngine.Application.CanStreamedLevelBeLoaded(_nextLevelScene))
                {
                    Debug.LogError("[WaveSystemController] 下一关场景未加入构建：" + _nextLevelScene, this);
                    return;
                }
                int nextLevel = _currentLevel + 1;
                if (_highestUnlockedLevel < nextLevel)
                {
                    _highestUnlockedLevel = nextLevel;
#if UNITY_EDITOR
                    if (!UnityEditor.SessionState.GetBool("CasualPrototype.LevelSceneTest", false))
#endif
                        AccountLevelProgress.SetUnlockedLevel(_highestUnlockedLevel);
                }
                LevelSceneFlow.LoadLevel(_nextLevelScene, _playerHealth != null ? (int)_playerHealth.CurrentHP : -1);
                return;
            }
            _isResolved = true;
            _isRunning = false;
            _spawnQueueActive = false;

            if (_logEvents)
            {
                Debug.Log("[WaveSystemController] 生存满 " + _config.SurvivalDuration + " 秒，判定过关");
            }

            OnSurvived?.Invoke();
        }

        private bool PrepareLevelEnvironment(WaveSystemConfig next)
        {
            if (next.EnvironmentPrefab == null || next.GroundMaterial == null || _player == null) return false;
            var roots = gameObject.scene.GetRootGameObjects();
            var hiddenNames = next.HideSceneRoots;
            Renderer ground = null;
            for (int i = 0; i < roots.Length; i++)
            {
                GameObject root = roots[i];
                if (root.name == next.GroundRootName) ground = root.GetComponent<Renderer>();
            }
            var movement = _player.GetComponentInParent<MovementController>();
            if (ground == null || movement == null) return false;
            GameObject environment = Instantiate(next.EnvironmentPrefab, _player.position, Quaternion.identity);
            movement.SetLevelObstacles(environment.GetComponentsInChildren<Collider>(true));
            ground.sharedMaterial = next.GroundMaterial;
            if (hiddenNames != null)
                for (int i = 0; i < roots.Length; i++)
                    for (int j = 0; j < hiddenNames.Length; j++)
                        if (roots[i].name == hiddenNames[j]) roots[i].SetActive(false);
            return true;
        }
    }
}
