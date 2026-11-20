using TMPro;
using UnityEngine;
using UnityEngine.UI;
using CasualPrototype.Combat;
using CasualPrototype.WaveSystem;

namespace CasualPrototype.UI
{
    /// <summary>
    /// 生存 HUD 的 uGUI 视图（Docs/specs/05-UI R-UI-001/004/009）。
    /// 只订阅波次与生命值事件并刷新显示，不持有游戏状态（AGENTS.md 系统解耦）。
    /// </summary>
    public sealed class HudView : MonoBehaviour
    {
        [Header("系统引用")]
        [Tooltip("波次与生存系统")]
        [SerializeField]
        private WaveSystemController _waveSystem;

        [Tooltip("玩家生命值")]
        [SerializeField]
        private PlayerHealth _playerHealth;

        [Header("HUD 文本")]
        [SerializeField]
        private TMP_Text _timerText;

        [SerializeField]
        private TMP_Text _waveText;

        [Tooltip("操作提示；结算时复用为结果文本")]
        [SerializeField]
        private TMP_Text _hintText;

        [Header("生命值图标")]
        [Tooltip("按顺序对应 1~N 点 HP，超出当前 HP 的图标会被隐藏")]
        [SerializeField]
        private Image[] _hearts;

        [Header("扣血反馈")]
        [Tooltip("失去的爱心缩放后消失所需时间（秒）。")]
        [Min(0.01f)] [SerializeField] private float _heartLossDuration = 0.28f;
        [Tooltip("受伤瞬间爱心的最大缩放倍数。")]
        [Min(1f)] [SerializeField] private float _heartLossScale = 1.25f;

        [Header("文案")]
        [SerializeField]
        private string _hint = "点击 / 拖拽移动";

        [SerializeField]
        private string _survived = "生存成功！";

        [SerializeField]
        private string _defeated = "被击倒…";

        [Tooltip("是否把结算文字写到 HintText；有 ResultPanel 时关闭")]
        [SerializeField]
        private bool _showResultInHint = true;

        private int _lastDisplayedSeconds = -1;
        private int _totalWaves;
        private int _displayedHealth = -1;
        private float[] _heartLossRemaining;
        private Vector3[] _heartBaseScales;

        private void Awake()
        {
            int count = _hearts != null ? _hearts.Length : 0;
            _heartLossRemaining = new float[count];
            _heartBaseScales = new Vector3[count];
            for (int i = 0; i < count; i++)
                if (_hearts[i] != null) _heartBaseScales[i] = _hearts[i].rectTransform.localScale;
            if (_hintText != null)
            {
                _hintText.text = _hint;
            }
        }

        private void Update()
        {
            if (_heartLossRemaining == null) return;
            float duration = Mathf.Max(0.01f, _heartLossDuration);
            for (int i = 0; i < _heartLossRemaining.Length; i++)
            {
                if (_heartLossRemaining[i] <= 0f || _hearts[i] == null) continue;
                _heartLossRemaining[i] = Mathf.Max(0f, _heartLossRemaining[i] - Time.unscaledDeltaTime);
                float progress = 1f - _heartLossRemaining[i] / duration;
                float scale = progress < 0.35f
                    ? Mathf.Lerp(1f, _heartLossScale, progress / 0.35f)
                    : Mathf.Lerp(_heartLossScale, 0f, (progress - 0.35f) / 0.65f);
                _hearts[i].rectTransform.localScale = _heartBaseScales[i] * scale;
                if (_heartLossRemaining[i] <= 0f)
                {
                    _hearts[i].enabled = i < _displayedHealth;
                    _hearts[i].rectTransform.localScale = _heartBaseScales[i];
                }
            }
        }

        private void OnEnable()
        {
            if (_waveSystem != null)
            {
                _waveSystem.OnTimerChanged += HandleTimerChanged;
                _waveSystem.OnWaveStarted += HandleWaveStarted;
                _waveSystem.OnSurvived += HandleSurvived;
                _waveSystem.OnDefeated += HandleDefeated;
            }

            if (_playerHealth != null)
            {
                _playerHealth.OnHPChanged += HandleHPChanged;
            }
        }

        private void Start()
        {
            // Start 时所有 Awake 已完成，可安全读取系统初始值
            if (_waveSystem != null)
            {
                _totalWaves = _waveSystem.TotalWaves;
                UpdateWaveText(Mathf.Max(1, _waveSystem.CurrentWave));
                UpdateTimerText(_waveSystem.RemainingTime);
            }

            if (_playerHealth != null)
            {
                HandleHPChanged((int)_playerHealth.CurrentHP, _playerHealth.MaxHP);
            }
        }

        private void OnDisable()
        {
            if (_waveSystem != null)
            {
                _waveSystem.OnTimerChanged -= HandleTimerChanged;
                _waveSystem.OnWaveStarted -= HandleWaveStarted;
                _waveSystem.OnSurvived -= HandleSurvived;
                _waveSystem.OnDefeated -= HandleDefeated;
            }

            if (_playerHealth != null)
            {
                _playerHealth.OnHPChanged -= HandleHPChanged;
            }
        }

        private void HandleTimerChanged(float elapsed, float total)
        {
            UpdateTimerText(Mathf.Max(0f, total - elapsed));
        }

        private void UpdateTimerText(float remaining)
        {
            int seconds = Mathf.CeilToInt(remaining);

            // 只在秒数变化时重建字符串，避免每帧产生 GC
            if (seconds == _lastDisplayedSeconds)
            {
                return;
            }

            _lastDisplayedSeconds = seconds;

            if (_timerText != null)
            {
                _timerText.text = FormatTime(seconds);
            }
        }

        private static string FormatTime(int seconds)
        {
            int minutes = seconds / 60;
            int remainingSeconds = seconds % 60;
            return minutes.ToString("00") + ":" + remainingSeconds.ToString("00");
        }

        private void HandleWaveStarted(int wave)
        {
            UpdateWaveText(wave);
            if (_hintText != null && _waveSystem != null && !string.IsNullOrEmpty(_waveSystem.CurrentWaveHint))
                _hintText.text = _waveSystem.CurrentWaveHint;
        }

        private void UpdateWaveText(int wave)
        {
            if (_waveText == null)
            {
                return;
            }

            if (_waveSystem != null) _totalWaves = _waveSystem.TotalWaves;
            string level = _waveSystem != null ? _waveSystem.CurrentLevel + "关 " : "";
            _waveText.text = _totalWaves > 0
                ? level + wave + "/" + _totalWaves + "波"
                : level + wave + "波";
        }

        private void HandleHPChanged(int current, int max)
        {
            if (_hearts == null)
            {
                return;
            }

            int previous = _displayedHealth;
            _displayedHealth = Mathf.Max(0, current);
            for (int i = 0; i < _hearts.Length; i++)
            {
                if (_hearts[i] != null)
                {
                    if (previous >= 0 && i >= current && i < previous)
                    {
                        _heartLossRemaining[i] = Mathf.Max(0.01f, _heartLossDuration);
                        _hearts[i].enabled = true;
                    }
                    else if (i < current)
                    {
                        _heartLossRemaining[i] = 0f;
                        _hearts[i].rectTransform.localScale = _heartBaseScales[i];
                        _hearts[i].enabled = true;
                    }
                    else if (_heartLossRemaining[i] <= 0f)
                    {
                        _hearts[i].enabled = false;
                    }
                }
            }
        }

        private void HandleSurvived()
        {
            ShowResult(_survived);
        }

        private void HandleDefeated()
        {
            ShowResult(_defeated);
        }

        private void ShowResult(string text)
        {
            if (_hintText == null)
            {
                return;
            }

            if (!_showResultInHint)
            {
                _hintText.text = string.Empty;
                return;
            }

            _hintText.text = text;
            _hintText.color = Color.white;
        }
    }
}
