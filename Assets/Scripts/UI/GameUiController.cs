using System.Collections;
using CasualPrototype.WaveSystem;
using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace CasualPrototype.UI
{
    /// <summary>
    /// 主菜单 / 暂停 / 设置 / 结算的流程控制（Docs/specs/05-UI T-UI-003~006）。
    /// 只负责面板显隐、Time.timeScale 与场景重载；不持有战斗数值。
    /// </summary>
    public sealed class GameUiController : MonoBehaviour
    {
        [Header("系统")]
        [Tooltip("波次与生存系统")]
        [SerializeField]
        private WaveSystemController _waveSystem;

        [SerializeField] private LevelIntroView _levelIntro;

        [SerializeField] private bool _homeSceneOnly;
        [SerializeField] private string _homeScene = "Home";
        [SerializeField] private string _loginScene = "BootstrapLoading_v01";
        [SerializeField] private string _firstLevelScene = "Level_01_Grassland";
        [SerializeField] private string _secondLevelScene = "Level_02_Desert";
        [SerializeField] private string _thirdLevelScene = "Level_03_Ruins";

        [Tooltip("HUD 右上角暂停按钮")]
        [SerializeField]
        private Button _pauseButton;

        [Header("面板")]
        [SerializeField]
        private GameObject _mainMenuPanel;

        [SerializeField]
        private GameObject _pausePanel;

        [SerializeField]
        private GameObject _settingsPanel;

        [SerializeField]
        private GameObject _resultPanel;

        [Header("主菜单")]
        [SerializeField]
        private Button _startButton;

        [SerializeField]
        private Button _mainSettingsButton;

        [Tooltip("主界面显示已解锁关卡")]
        [SerializeField] private TMP_Text _homeLevelText;


        [SerializeField]
        private Button _exitButton;

        [Header("暂停")]
        [SerializeField]
        private Button _resumeButton;

        [SerializeField]
        private Button _pauseSettingsButton;

        [SerializeField]
        private Button _pauseMainMenuButton;

        [Header("设置")]
        [SerializeField] private Texture2D _joystickIconAtlas;
        [SerializeField] private VirtualJoystick _layoutJoystick;
        [SerializeField]
        private Slider _volumeSlider;

        [SerializeField]
        private Button _qualityButton;

        [SerializeField]
        private TMP_Text _qualityLabel;

        [SerializeField]
        private Button _settingsBackButton;

        [SerializeField] private Button _switchAccountButton;
        [SerializeField] private Button _settingsExitButton;

        [Header("结算")]
        [SerializeField]
        private TMP_Text _resultTitle;

        [SerializeField]
        private TMP_Text _resultDetail;

        [SerializeField]
        private Button _restartButton;

        [SerializeField]
        private Button _resultMainMenuButton;

        [SerializeField] private Button _resultSettingsButton;

        private GameObject _settingsReturnPanel;
        private static bool _autoStartAfterReload;
        private static bool _returningToMainMenu;

        private void Awake()
        {
            AddListener(_pauseButton, OnPauseClicked);
            AddListener(_startButton, OnStartClicked);
            AddListener(_mainSettingsButton, OnSettingsFromMainMenu);
            AddListener(_exitButton, OnExitClicked);
            AddListener(_resumeButton, OnResumeClicked);
            AddListener(_pauseSettingsButton, OnSettingsFromPause);
            AddListener(_pauseMainMenuButton, OnMainMenuClicked);
            AddListener(_restartButton, OnRestartClicked);
            AddListener(_resultMainMenuButton, OnMainMenuClicked);
            AddListener(_resultSettingsButton, OnSettingsFromResult);
            AddListener(_settingsBackButton, OnSettingsBackClicked);
            AddListener(_switchAccountButton, OnSwitchAccountClicked);
            AddListener(_settingsExitButton, OnExitClicked);
            AddListener(_qualityButton, OnQualityClicked);
            if (_settingsPanel != null && _qualityLabel != null)
                JoystickLayoutSettings.AddEntry((RectTransform)_settingsPanel.transform, _qualityLabel.font,
                    new Vector2(.25f, .79f), new Vector2(.75f, .85f), _joystickIconAtlas, _layoutJoystick);

            int quality = PlayerPrefs.GetInt("ui_quality", QualitySettings.GetQualityLevel());
            if (quality >= 0 && quality < QualitySettings.names.Length)
            {
                QualitySettings.SetQualityLevel(quality, true);
            }

            if (_volumeSlider != null)
            {
                _volumeSlider.minValue = 0f;
                _volumeSlider.maxValue = 1f;
                _volumeSlider.value = PlayerPrefs.GetFloat("ui_volume", AudioListener.volume);
                AudioListener.volume = _volumeSlider.value;
                _volumeSlider.onValueChanged.AddListener(OnVolumeChanged);
            }

            UpdateQualityLabel();
            UpdateHomeLevel();
        }

        private void OnEnable()
        {
            if (_waveSystem != null)
            {
                _waveSystem.OnSurvived += HandleSurvived;
                _waveSystem.OnDefeated += HandleDefeated;
                _waveSystem.OnLevelStarted += HandleLevelStarted;
            }
        }

        private void Start()
        {
            // 所有关卡系统 Awake 完成后再读取持久化进度，避免组件初始化顺序导致显示旧关卡。
            UpdateHomeLevel();
            if (_homeSceneOnly)
            {
                Time.timeScale = 0f;
                ShowOnly(_mainMenuPanel);
                return;
            }
            bool directEditorTest = false;
            bool returningToMainMenu = _returningToMainMenu;
            _returningToMainMenu = false;
#if UNITY_EDITOR
            var editorStart = UnityEditor.SceneManagement.EditorSceneManager.playModeStartScene;
            // 空启动场景表示从当前场景运行；关卡中没有主菜单按钮，必须直接开始关卡。
            directEditorTest = !returningToMainMenu &&
                (editorStart == null || UnityEditor.AssetDatabase.GetAssetPath(editorStart) == SceneManager.GetActiveScene().path);
#endif
            bool requestedAutoStart = CasualPrototype.WaveSystem.LevelSceneFlow.ConsumeAutoStart();
            if (_autoStartAfterReload || requestedAutoStart || directEditorTest)
            {
                _autoStartAfterReload = false;
                ShowOnly(null);
                StartCoroutine(StartLevelAfterIntro());
                return;
            }

            Time.timeScale = 0f;
            ShowOnly(_mainMenuPanel);
        }

        private IEnumerator StartLevelAfterIntro()
        {
            Time.timeScale = 0f;
            if (_levelIntro != null) yield return _levelIntro.Play();
            if (_waveSystem != null) _waveSystem.BeginSurvival();
            Time.timeScale = 1f;
        }

        private void OnDisable()
        {
            if (_waveSystem != null)
            {
                _waveSystem.OnSurvived -= HandleSurvived;
                _waveSystem.OnDefeated -= HandleDefeated;
                _waveSystem.OnLevelStarted -= HandleLevelStarted;
            }
        }

        private void AddListener(Button button, UnityEngine.Events.UnityAction action)
        {
            if (button != null)
            {
                button.onClick.AddListener(action);
            }
        }

        private void ShowOnly(GameObject panel)
        {
            if (_mainMenuPanel != null) _mainMenuPanel.SetActive(panel == _mainMenuPanel);
            if (_pausePanel != null) _pausePanel.SetActive(panel == _pausePanel);
            if (_settingsPanel != null) _settingsPanel.SetActive(panel == _settingsPanel);
            if (_resultPanel != null) _resultPanel.SetActive(panel == _resultPanel);
        }

        private void StartGame()
        {
            if (_homeSceneOnly)
            {
                Time.timeScale = 1f;
                int unlocked = AccountLevelProgress.GetUnlockedLevel();
                string levelScene = unlocked >= 3 ? _thirdLevelScene : unlocked == 2 ? _secondLevelScene : _firstLevelScene;
                LevelSceneFlow.LoadLevel(levelScene);
                return;
            }
            if (_waveSystem == null)
            {
                return;
            }

            ShowOnly(null);
            _waveSystem.BeginFromUnlockedLevel();
            Time.timeScale = 1f;
        }

        private void OnStartClicked()
        {
            StartGame();
        }

        private void HandleLevelStarted(int level) => UpdateHomeLevel();

        private void UpdateHomeLevel()
        {
            if (_homeLevelText == null) return;
            int level = _waveSystem != null ? _waveSystem.HighestUnlockedLevel : AccountLevelProgress.GetUnlockedLevel();
            _homeLevelText.text = level >= 3 ? "第3关 遗迹庭院" : level == 2 ? "第2关 沙漠" : "第1关 草原";
        }

        private void OnPauseClicked()
        {
            if (_waveSystem == null || !_waveSystem.IsRunning || _waveSystem.IsResolved)
            {
                return;
            }

            Time.timeScale = 0f;
            ShowOnly(_pausePanel);
        }

        private void OnResumeClicked()
        {
            ShowOnly(null);
            Time.timeScale = 1f;
        }

        private void OnSettingsFromMainMenu()
        {
            _settingsReturnPanel = _mainMenuPanel;
            Time.timeScale = 0f;
            ShowOnly(_settingsPanel);
        }

        private void OnSettingsFromPause()
        {
            _settingsReturnPanel = _pausePanel;
            Time.timeScale = 0f;
            ShowOnly(_settingsPanel);
        }

        private void OnSettingsFromResult()
        {
            _settingsReturnPanel = _resultPanel;
            Time.timeScale = 0f;
            ShowOnly(_settingsPanel);
        }

        private void OnSettingsBackClicked()
        {
            Time.timeScale = 0f;
            ShowOnly(_settingsReturnPanel != null ? _settingsReturnPanel : _mainMenuPanel);
        }

        private void OnMainMenuClicked()
        {
            _autoStartAfterReload = false;
            _returningToMainMenu = true;
            Time.timeScale = 1f;
            SceneManager.LoadScene(_homeScene);
        }

        private void OnRestartClicked()
        {
            _autoStartAfterReload = true;
            Time.timeScale = 1f;
            SceneManager.LoadScene(SceneManager.GetActiveScene().name);
        }

        private void OnExitClicked()
        {
            PlayerPrefs.Save();
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }

        private void OnSwitchAccountClicked()
        {
            if (!Application.CanStreamedLevelBeLoaded(_loginScene))
            {
                Debug.LogError("[GameUiController] 登录场景未加入构建：" + _loginScene, this);
                return;
            }
            PlayerPrefs.Save();
            AccountLevelProgress.ClearAccount();
            _autoStartAfterReload = false;
            _returningToMainMenu = false;
            Time.timeScale = 1f;
            SceneManager.LoadScene(_loginScene);
        }

        private void HandleSurvived()
        {
            ShowResult(true);
        }

        private void HandleDefeated()
        {
            ShowResult(false);
        }

        private void ShowResult(bool survived)
        {
            Time.timeScale = 0f;

            if (_resultTitle != null)
            {
                _resultTitle.text = survived ? "生存成功！" : "被击倒…";
            }

            if (_resultDetail != null && _waveSystem != null)
            {
                _resultDetail.text = "生存 " + _waveSystem.SurvivalTimer.ToString("0.0") + " 秒 · 第 "
                                     + _waveSystem.CurrentWave + "/" + _waveSystem.TotalWaves + " 波";
            }

            ShowOnly(_resultPanel);
        }

        private void OnVolumeChanged(float value)
        {
            AudioListener.volume = value;
            PlayerPrefs.SetFloat("ui_volume", value);
        }

        private void OnQualityClicked()
        {
            int count = QualitySettings.names.Length;
            if (count == 0)
            {
                return;
            }

            int next = (QualitySettings.GetQualityLevel() + 1) % count;
            QualitySettings.SetQualityLevel(next, true);
            PlayerPrefs.SetInt("ui_quality", next);
            UpdateQualityLabel();
        }

        private void UpdateQualityLabel()
        {
            if (_qualityLabel == null)
            {
                return;
            }

            int level = QualitySettings.GetQualityLevel();
            string[] names = QualitySettings.names;
            _qualityLabel.text = "画质：" + (level >= 0 && level < names.Length ? names[level] : "默认");
        }
    }
}
