using System.Collections;
using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace CasualPrototype.UI
{
    /// <summary>启动场景：显示 Unity 异步加载实际进度，并在场景加载完成后进入主界面。</summary>
    public sealed class RealLoadingScreen : MonoBehaviour
    {
        [SerializeField] private string _nextScene = "Gameplay";
        [SerializeField] private Image _progressFill;
        [SerializeField] private TMP_Text _status;
        [SerializeField] private RawImage _videoImage;
        [SerializeField] private Texture2D _loginBackground;
        [SerializeField] private Sprite _loginPanelSprite;
        [SerializeField] private Sprite _loginButtonSprite;
        [SerializeField] private Sprite _settingsIcon;
        [SerializeField] private Texture2D _joystickIconAtlas;
        [Header("开场漫画")]
        [SerializeField] private Texture2D[] _comicPanels;
        [SerializeField] private float _comicTransitionSeconds = 0.45f;
        [SerializeField] private AudioClip _comicClick;
        [SerializeField, Range(0f, 1f)] private float _comicClickVolume = 0.35f;
        private AudioSource _comicAudio;

        private void Awake()
        {
            // The loading scene uses an overlay canvas but still needs a camera for Game view.
            var cameraObject = new GameObject("LoadingBackgroundCamera");
            cameraObject.transform.SetParent(transform, false);
            var loadingCamera = cameraObject.AddComponent<Camera>();
            loadingCamera.clearFlags = CameraClearFlags.SolidColor;
            loadingCamera.backgroundColor = Color.black;
            loadingCamera.cullingMask = 0;
            loadingCamera.depth = -100f;
            cameraObject.AddComponent<AudioListener>();
            _comicAudio = cameraObject.AddComponent<AudioSource>();
            _comicAudio.playOnAwake = false;
        }

        private IEnumerator Start()
        {
            Time.timeScale = 1f;
            var settings = StartupSettingsOverlay.Create(transform, _status, _settingsIcon, _joystickIconAtlas);
            if (_videoImage != null) _videoImage.enabled = true;
            if (_progressFill != null) _progressFill.fillAmount = 0f;
            string account = null;
            if (!LocalLoginView.TryShow(transform, _status, _loginBackground, _loginPanelSprite, _loginButtonSprite, value => account = value))
            {
                Debug.LogError("[RealLoadingScreen] Login UI could not be created.", this);
                yield break;
            }
            while (account == null) yield return null;
            yield return null;
            if (!Application.CanStreamedLevelBeLoaded(_nextScene))
            {
                if (_status != null) _status.text = "无法加载主界面，请检查构建场景配置";
                Debug.LogError("[RealLoadingScreen] Scene not in build: " + _nextScene, this);
                yield break;
            }
            AsyncOperation operation = SceneManager.LoadSceneAsync(_nextScene, LoadSceneMode.Single);
            if (operation == null)
            {
                if (_status != null) _status.text = "加载失败，请重试";
                yield break;
            }
            operation.allowSceneActivation = false;
            while (operation.progress < 0.9f)
            {
                if (_progressFill != null) _progressFill.fillAmount = Mathf.Clamp01(operation.progress / 0.9f);
                yield return null;
            }
            if (_progressFill != null) _progressFill.fillAmount = 1f;
            bool comicFinished = false;
            string seenKey = "prototype_intro_seen_" + LocalLoginView.AccountKey(account);
            bool showingComic = PlayerPrefs.GetInt(seenKey, 0) == 0 && OpeningComicView.TryShow(transform, _comicPanels, _status,
                _comicTransitionSeconds, PlayComicClick, () => comicFinished = true);
            while (showingComic && !comicFinished) yield return null;
            if (showingComic && comicFinished) { PlayerPrefs.SetInt(seenKey, 1); PlayerPrefs.Save(); }
            while (settings != null && settings.IsOpen) yield return null;
            operation.allowSceneActivation = true;
            while (!operation.isDone)
            {
                yield return null;
            }
        }

        private float PlayComicClick()
        {
            if (_comicClick == null) return 0f;
            _comicAudio.PlayOneShot(_comicClick, _comicClickVolume);
            return _comicClick.length;
        }
    }
}
