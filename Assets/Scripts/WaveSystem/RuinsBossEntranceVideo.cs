using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Video;

namespace CasualPrototype.WaveSystem
{
    /// <summary>Plays the full-screen introduction while the battle clock is suspended.</summary>
    public sealed class RuinsBossEntranceVideo : MonoBehaviour
    {
        [SerializeField] private VideoClip _clip;
        [SerializeField, Min(0.1f)] private float _firstFrameTimeout = 2f;
        [SerializeField, Min(0.1f)] private float _playbackGrace = 1.5f;

        private VideoPlayer _player;
        private GameObject _overlay;
        private RawImage _picture;
        private bool _preparing;
        private bool _unavailable;
        private float _remaining;
        private float _previousTimeScale;
        private bool _previousAudioPause;

        public bool IsActive { get; private set; }

        private void Awake()
        {
            if (_clip == null) return;

            var audio = gameObject.AddComponent<AudioSource>();
            audio.playOnAwake = false;
            audio.ignoreListenerPause = true;
            audio.spatialBlend = 0f;

            _player = gameObject.AddComponent<VideoPlayer>();
            _player.playOnAwake = false;
            _player.clip = _clip;
            _player.isLooping = false;
            _player.waitForFirstFrame = true;
            _player.renderMode = VideoRenderMode.APIOnly;
            _player.timeUpdateMode = VideoTimeUpdateMode.UnscaledGameTime;
            _player.audioOutputMode = VideoAudioOutputMode.AudioSource;
            _player.controlledAudioTrackCount = (ushort)Mathf.Min(_clip.audioTrackCount, 1);
            if (_player.controlledAudioTrackCount > 0)
            {
                _player.EnableAudioTrack(0, true);
                _player.SetTargetAudioSource(0, audio);
            }
        }

        private void OnEnable()
        {
            if (_player == null) return;
            _player.prepareCompleted += OnPrepared;
            _player.frameReady += OnFirstFrame;
            _player.loopPointReached += OnFinished;
            _player.errorReceived += OnError;
            Prepare();
        }

        private void OnDisable()
        {
            if (_player == null) return;
            _player.prepareCompleted -= OnPrepared;
            _player.frameReady -= OnFirstFrame;
            _player.loopPointReached -= OnFinished;
            _player.errorReceived -= OnError;
            Cancel();
            if (_preparing)
            {
                _player.Stop();
                _preparing = false;
            }
        }

        public bool TryPlay()
        {
            if (_player == null || _unavailable || !isActiveAndEnabled || IsActive || Time.timeScale <= 0f)
                return false;

            if (_overlay == null) CreateOverlay();
            _picture.color = Color.clear;
            _overlay.SetActive(true);
            _previousTimeScale = Time.timeScale;
            _previousAudioPause = AudioListener.pause;
            IsActive = true;
            _remaining = _firstFrameTimeout;
            Time.timeScale = 0f;
            AudioListener.pause = true;

            if (_player.isPrepared) PlayPrepared();
            else Prepare();
            return IsActive;
        }

        public void Cancel(bool restoreTime = true)
        {
            if (!IsActive) return;

            IsActive = false;
            _preparing = false;
            _player.sendFrameReadyEvents = false;
            _picture.texture = null;
            _overlay.SetActive(false);
            _player.Stop();
            AudioListener.pause = _previousAudioPause;
            if (restoreTime && Time.timeScale == 0f) Time.timeScale = _previousTimeScale;
        }

        private void Update()
        {
            if (!IsActive) return;
            _remaining -= Time.unscaledDeltaTime;
            if (_remaining > 0f) return;

            Debug.LogWarning("[RuinsBossEntranceVideo] Playback timed out. Continuing the wave.", this);
            Cancel();
        }

        private void Prepare()
        {
            if (_unavailable || _preparing || _player.isPrepared) return;
            _preparing = true;
            _player.Prepare();
        }

        private void OnPrepared(VideoPlayer source)
        {
            _preparing = false;
            if (IsActive) PlayPrepared();
        }

        private void PlayPrepared()
        {
            _player.sendFrameReadyEvents = true;
            _player.Play();
        }

        private void OnFirstFrame(VideoPlayer source, long frame)
        {
            if (!IsActive || source.texture == null) return;

            // Block touches during preparation, then reveal only a decoded frame.
            _picture.texture = source.texture;
            _picture.color = Color.white;
            _remaining = (float)_clip.length + _playbackGrace;
            source.sendFrameReadyEvents = false;
        }

        private void OnFinished(VideoPlayer source) => Cancel();

        private void OnError(VideoPlayer source, string message)
        {
            _preparing = false;
            _unavailable = true;
            Debug.LogWarning($"[RuinsBossEntranceVideo] {message}", this);
            Cancel();
        }

        private void CreateOverlay()
        {
            _overlay = new GameObject("Boss Entrance Overlay", typeof(RectTransform), typeof(Canvas), typeof(GraphicRaycaster));
            _overlay.transform.SetParent(transform, false);
            var canvas = _overlay.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 30000;

            var surface = new GameObject("Video", typeof(RectTransform), typeof(RawImage), typeof(AspectRatioFitter));
            surface.transform.SetParent(_overlay.transform, false);
            _picture = surface.GetComponent<RawImage>();
            _picture.raycastTarget = true;
            var fitter = surface.GetComponent<AspectRatioFitter>();
            fitter.aspectRatio = (float)_clip.width / _clip.height;
            fitter.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
        }
    }
}
