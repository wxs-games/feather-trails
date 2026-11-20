using UnityEngine;
using CasualPrototype.Combat;

namespace CasualPrototype.WaveSystem
{
    /// <summary>
    /// 生存 HUD（**占位实现**，Docs/specs/05-UI 尚未实现时的过渡方案）。
    /// 使用 OnGUI 直接绘制 HP / 倒计时 / 波次 / 结算文字，不依赖 uGUI 与 Canvas。
    /// 定位：只读数据、只订阅事件，不持有游戏状态（AGENTS.md 系统解耦：UI 只读数据、抛事件）。
    /// 正式 UI 落地后应替换为 05-UI 的 HudView，并删除本组件。
    /// </summary>
    public sealed class SurvivalHud : MonoBehaviour
    {
        [Header("引用")]
        [Tooltip("波次系统控制器；留空则尝试在本对象及其父级上查找")]
        [SerializeField]
        private WaveSystemController _waveSystem;

        [Tooltip("玩家生命值；留空则用波形系统配置的玩家引用")]
        [SerializeField]
        private PlayerHealth _playerHealth;

        [Header("显示")]
        [Tooltip("字号（像素，基于 1080×1920 参考分辨率）")]
        [Min(8)]
        [SerializeField]
        private int _fontSize = 34;

        [Tooltip("屏幕边缘留白")]
        [Min(0f)]
        [SerializeField]
        private float _margin = 24f;

        private GUIStyle _style;
        private GUIStyle _resultStyle;
        private int _cachedFontSize = -1;
        private string _timerLine = "生存倒计时 60.0 秒";
        private string _waveText = "第 1 波";
        private string _hpText = "HP 3/3";
        private string _resultText;
        private float _cachedRemaining = -1f;

        private void Awake()
        {
            if (_waveSystem == null)
            {
                _waveSystem = GetComponentInParent<WaveSystemController>();
            }

            if (_playerHealth == null)
            {
                // 生产代码禁用 FindObjectOfType（AGENTS.md 约定）：验证场景一律用序列化引用接线
                Debug.LogWarning("[SurvivalHud] 未接线 PlayerHealth，HP 将不显示。", this);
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
            float remaining = Mathf.Max(0f, total - elapsed);

            // 只在显示值真的变化时重建字符串，避免每帧分配（热路径零分配）
            if (Mathf.Abs(remaining - _cachedRemaining) >= 0.05f)
            {
                _cachedRemaining = remaining;
                _timerLine = "生存倒计时 " + remaining.ToString("0.0") + " 秒";
            }
        }

        private void HandleWaveStarted(int wave)
        {
            _waveText = "第 " + wave + " 波";
        }

        private void HandleHPChanged(int current, int max)
        {
            _hpText = "HP " + current + "/" + max;
        }

        private void HandleSurvived()
        {
            _resultText = "生存成功！";
        }

        private void HandleDefeated()
        {
            _resultText = "被击倒…";
        }

        private void OnGUI()
        {
            if (_fontSize != _cachedFontSize || _style == null)
            {
                _style = new GUIStyle(GUI.skin.label)
                {
                    fontSize = _fontSize,
                    fontStyle = FontStyle.Bold,
                    normal = { textColor = Color.white }
                };
                _cachedFontSize = _fontSize;
            }

            float y = _margin;
            float lineHeight = _fontSize * 1.4f;
            float width = Screen.width - _margin * 2f;

            GUI.Label(new Rect(_margin, y, width, lineHeight), _timerLine, _style);
            y += lineHeight;
            GUI.Label(new Rect(_margin, y, width, lineHeight), _waveText, _style);
            y += lineHeight;
            GUI.Label(new Rect(_margin, y, width, lineHeight), _hpText, _style);

            if (!string.IsNullOrEmpty(_resultText))
            {
                if (_resultStyle == null || _resultStyle.fontSize != _fontSize * 2)
                {
                    // 缓存结算样式，避免 OnGUI 每帧 new GUIStyle 产生分配
                    _resultStyle = new GUIStyle(_style)
                    {
                        alignment = TextAnchor.MiddleCenter,
                        fontSize = _fontSize * 2
                    };
                }

                y += lineHeight * 1.5f;
                GUI.Label(new Rect(_margin, y, width, lineHeight * 2f), _resultText, _resultStyle);
            }
        }
    }
}
