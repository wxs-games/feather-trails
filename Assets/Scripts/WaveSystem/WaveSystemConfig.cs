using UnityEngine;

namespace CasualPrototype.WaveSystem
{
    /// <summary>
    /// 波次与生存系统数值配置（ScriptableObject，对应 Docs/specs/04-WaveSystem requirements v1.1）。
    /// 数据驱动：波次构成、生成节奏、时长与同屏上限全部来自本资产，不硬编码在逻辑里（NF-WAV-002）。
    /// 波次按时间自动推进（R-WAV-005），不等待清场。
    /// </summary>
    [CreateAssetMenu(menuName = "CasualPrototype/WaveSystemConfig", fileName = "WaveSystemConfig")]
    public sealed class WaveSystemConfig : ScriptableObject
    {
        /// <summary>单个波次的敌人构成（R-WAV-001~004）。</summary>
        [System.Serializable]
        public struct WaveEntry
        {
            [Tooltip("该波内小怪 A 的数量")]
            [Min(0)]
            public int CountA;

            [Tooltip("该波内小怪 B 的数量")]
            [Min(0)]
            public int CountB;

            [Tooltip("该波内小怪 C 的数量")]
            [Min(0)]
            public int CountC;

            [Tooltip("波次提示，可留空。")]
            public string Hint;

            /// <summary>该波敌人总数。</summary>
            public int Total => CountA + CountB + CountC;
        }

        [Header("生存目标")]
        [Tooltip("过关所需生存时长（秒）；CR-20261104-01 定为 60")]
        [Min(1f)]
        [SerializeField]
        private float _survivalDuration = 60f;

        [Tooltip("通关后使用的下一关配置；留空时进入最终结算。")]
        [SerializeField] private WaveSystemConfig _nextLevelConfig;

        [Header("关卡环境")]
        [Tooltip("本关环境预制体；在玩家进入第二关的位置生成。")]
        [SerializeField] private GameObject _environmentPrefab;
        [Tooltip("本关地面材质；保留原地形碰撞。")]
        [SerializeField] private Material _groundMaterial;
        [Tooltip("进入本关时隐藏的上一关场景根节点。")]
        [SerializeField] private string[] _hideSceneRoots;
        [Tooltip("需要更换材质的地面场景根节点名称。")]
        [SerializeField] private string _groundRootName;

        [Header("波次时序")]
        [Tooltip("每波持续时间（秒）：每满一个间隔自动推进到下一波，不清场也推进（R-WAV-005）")]
        [Min(0.5f)]
        [SerializeField]
        private float _waveInterval = 15f;

        [Tooltip("波次构成：索引 0 = 第 1 波。时长 60 秒 / 间隔 15 秒 = 4 波（R-WAV-001~004）")]
        [SerializeField]
        private WaveEntry[] _waves = new WaveEntry[0];

        [Header("生成设置")]
        [Tooltip("同屏敌人上限；达到后不再生成，超出的生成请求被丢弃（R-WAV-006）")]
        [Min(1)]
        [SerializeField]
        private int _maxConcurrentEnemies = 20;

        [Tooltip("白猩猩的同屏上限；0 表示不单独限制。")]
        [Min(0)] [SerializeField] private int _maxConcurrentC;
        [Tooltip("为白猩猩预留的同屏名额；0 表示不预留。")]
        [Min(0)] [SerializeField] private int _reservedCSlots;
        [Tooltip("优先安排白猩猩；满员时可替换远离玩家且在镜头外的旧猩猩。")]
        [SerializeField] private bool _prioritizeC;
        [Min(0f)] [SerializeField] private float _retireOffscreenDistance = 18f;
        [Tooltip("同一批白猩猩之间的首次投掷延迟差（秒）。")]
        [Min(0f)] [SerializeField] private float _cThrowStagger;

        [Tooltip("同一波内逐个敌人之间的生成间隔（秒），避免同一帧集中刷出")]
        [Min(0f)]
        [SerializeField]
        private float _spawnStagger = 0.15f;

        [Tooltip("在玩家周围环形生成的半径（米）")]
        [Min(1f)]
        [SerializeField]
        private float _spawnRadius = 14f;

        [Tooltip("生成位置相对玩家方向的最小夹角偏移（度）；0 表示可能在玩家正前方生成")]
        [Range(0f, 180f)]
        [SerializeField]
        private float _spawnAngleJitter = 180f;

        public float SurvivalDuration => _survivalDuration;
        public WaveSystemConfig NextLevelConfig => _nextLevelConfig;
        public GameObject EnvironmentPrefab => _environmentPrefab;
        public Material GroundMaterial => _groundMaterial;
        public string[] HideSceneRoots => _hideSceneRoots;
        public string GroundRootName => _groundRootName;
        public float WaveInterval => _waveInterval;
        public int MaxConcurrentEnemies => _maxConcurrentEnemies;
        public int MaxConcurrentC => _maxConcurrentC;
        public int ReservedCSlots => Mathf.Clamp(_reservedCSlots, 0, _maxConcurrentEnemies);
        public bool PrioritizeC => _prioritizeC;
        public float RetireOffscreenDistance => _retireOffscreenDistance;
        public float CThrowStagger => _cThrowStagger;
        public float SpawnStagger => _spawnStagger;
        public float SpawnRadius => _spawnRadius;
        public float SpawnAngleJitter => _spawnAngleJitter;

        /// <summary>配置的波次数量。</summary>
        public int WaveCount => _waves != null ? _waves.Length : 0;

        /// <summary>取指定波次的构成；越界返回空波（不生成敌人）。</summary>
        public WaveEntry GetWave(int index)
        {
            if (_waves == null || index < 0 || index >= _waves.Length)
            {
                return default;
            }
            return _waves[index];
        }

        /// <summary>按生存时长与波次间隔推算的波次总数。</summary>
        public int TotalWaveCount => _waveInterval > 0f ? Mathf.CeilToInt(_survivalDuration / _waveInterval) : 1;

        private void OnValidate()
        {
            // 波次数量应与「时长 / 间隔」自洽，避免配置漏波导致后期无敌人
            if (_waves == null)
            {
                return;
            }

            int expected = TotalWaveCount;
            if (_waves.Length != expected && _waves.Length > 0)
            {
                Debug.LogWarning(
                    "[WaveSystemConfig] 波次数量（" + _waves.Length + "）与 时长/间隔 推算值（" + expected +
                    "）不一致；多出的波次不会播放，缺少的时段将没有敌人。");
            }
        }
    }
}
