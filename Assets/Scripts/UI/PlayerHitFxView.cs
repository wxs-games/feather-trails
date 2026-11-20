using UnityEngine;
using UnityEngine.UI;

namespace CasualPrototype.UI
{
    /// <summary>
    /// 玩家受击表现：在玩家位置生成世界粒子，同时播放全屏红闪。
    /// 订阅 PlayerHealth.OnDamaged，只在实际扣血时显示受击反馈。
    /// 对应 Docs/specs/11-Art R-ART-005 与 asset-brief P0-4。
    /// </summary>
    public sealed class PlayerHitFxView : MonoBehaviour
    {
        [Header("References")]
        [Tooltip("玩家生命值；留空时从本物体自动获取")]
        [SerializeField]
        private CasualPrototype.Combat.PlayerHealth _playerHealth;

        [Tooltip("受击粒子预制体（Assets/Art/FX/fx_hit_player.prefab）")]
        [SerializeField]
        private GameObject _hitFxPrefab;

        [Tooltip("全屏红闪贴图（fx_screen_hurt_vignette，Sprite 类型）")]
        [SerializeField]
        private Sprite _vignetteSprite;

        [Header("表现参数")]
        [Tooltip("粒子生成位置相对玩家的高度偏移")]
        [SerializeField]
        private float _fxHeightOffset = 0.15f;

        [Tooltip("粒子向相机方向的前移距离，避免被玩家模型遮挡")]
        [SerializeField]
        private float _fxForwardOffset = 0.9f;

        [Tooltip("渲染相机；留空时在 Awake 取 Camera.main")]
        [SerializeField]
        private Camera _camera;

        [Tooltip("红闪持续时间（秒）")]
        [Min(0.01f)]
        [SerializeField]
        private float _flashDuration = 0.2f;

        [Tooltip("红闪峰值透明度；文档 0.45，绿色场景上偏浑浊，默认 0.3")]
        [Range(0f, 1f)]
        [SerializeField]
        private float _flashAlpha = 0.3f;

        [Tooltip("红闪颜色")]
        [SerializeField]
        private Color _flashColor = new Color(1f, 82f / 255f, 82f / 255f, 1f);

        private Image _flashImage;
        private float _flashTimer;
        [Tooltip("无敌闪烁每次显示或隐藏的间隔（秒）")]
        [Min(0.01f)] [SerializeField] private float _blinkInterval = 0.1f;
        private Renderer[] _bodyRenderers;
        private bool[] _rendererEnabledBeforeBlink;
        private bool _blinking;
        private float _blinkTimer;
        private bool _blinkVisible;

        private void Awake()
        {
            if (_playerHealth == null)
            {
                _playerHealth = GetComponent<CasualPrototype.Combat.PlayerHealth>();
            }

            if (_camera == null)
            {
                _camera = Camera.main;
            }

            var animator = GetComponentInChildren<Animator>(true);
            _bodyRenderers = animator != null ? animator.GetComponentsInChildren<Renderer>(true) : new Renderer[0];
            _rendererEnabledBeforeBlink = new bool[_bodyRenderers.Length];

            BuildFlashOverlay();
        }

        private void OnEnable()
        {
            if (_playerHealth != null)
            {
                _playerHealth.OnDamaged += HandleDamaged;
            }
        }

        private void OnDisable()
        {
            RestoreBodyVisibility();
            if (_playerHealth != null)
            {
                _playerHealth.OnDamaged -= HandleDamaged;
            }
        }

        private void Update()
        {
            UpdateInvincibilityBlink();
            if (_flashTimer <= 0f || _flashImage == null)
            {
                return;
            }

            _flashTimer -= Time.unscaledDeltaTime;
            var color = _flashImage.color;
            color.a = _flashAlpha * Mathf.Clamp01(_flashTimer / _flashDuration);
            _flashImage.color = color;

            if (_flashTimer <= 0f)
            {
                _flashImage.enabled = false;
            }
        }

        private void HandleDamaged(int damage, GameObject instigator)
        {
            SpawnHitFx();
            PlayFlash();
            if (_playerHealth != null && _playerHealth.IsInvincible && !_playerHealth.IsDead)
            {
                _blinking = true;
                _blinkTimer = 0f;
                _blinkVisible = true;
                for (int i = 0; i < _bodyRenderers.Length; i++)
                    _rendererEnabledBeforeBlink[i] = _bodyRenderers[i] != null && _bodyRenderers[i].enabled;
            }
        }

        private void UpdateInvincibilityBlink()
        {
            if (!_blinking) return;
            if (_playerHealth == null || !_playerHealth.IsInvincible || _playerHealth.IsDead)
            {
                RestoreBodyVisibility();
                return;
            }
            _blinkTimer -= Time.deltaTime;
            if (_blinkTimer > 0f) return;
            _blinkTimer = Mathf.Max(0.01f, _blinkInterval);
            _blinkVisible = !_blinkVisible;
            for (int i = 0; i < _bodyRenderers.Length; i++)
                if (_bodyRenderers[i] != null)
                    _bodyRenderers[i].enabled = _blinkVisible && _rendererEnabledBeforeBlink[i];
        }

        private void RestoreBodyVisibility()
        {
            if (!_blinking) return;
            for (int i = 0; i < _bodyRenderers.Length; i++)
                if (_bodyRenderers[i] != null)
                    _bodyRenderers[i].enabled = _rendererEnabledBeforeBlink[i];
            _blinking = false;
        }

        private void SpawnHitFx()
        {
            if (_hitFxPrefab == null)
            {
                return;
            }

            var offset = Vector3.up * _fxHeightOffset;
            if (_camera != null)
            {
                var toCamera = _camera.transform.position - transform.position;
                toCamera.y = 0f;
                if (toCamera.sqrMagnitude > 0.0001f)
                {
                    offset += toCamera.normalized * _fxForwardOffset;
                }
            }

            var position = transform.position + offset;
            var instance = Instantiate(_hitFxPrefab, position, Quaternion.identity);

            // playOnAwake 要到下一帧 Start 才生效；受击当帧显式 Play，避免第一帧空放。
            var systems = instance.GetComponentsInChildren<ParticleSystem>(true);
            for (int i = 0; i < systems.Length; i++)
            {
                systems[i].Play(true);
            }
        }

        private void PlayFlash()
        {
            if (_flashImage == null)
            {
                return;
            }

            _flashTimer = _flashDuration;
            _flashImage.enabled = true;
            var color = _flashColor;
            color.a = _flashAlpha;
            _flashImage.color = color;
        }

        private void BuildFlashOverlay()
        {
            if (_vignetteSprite == null || _flashImage != null)
            {
                return;
            }

            var canvasGo = new GameObject("ScreenHurtFlashCanvas");
            canvasGo.transform.SetParent(transform, false);
            var canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 500;

            var imageGo = new GameObject("Flash");
            imageGo.transform.SetParent(canvasGo.transform, false);
            _flashImage = imageGo.AddComponent<Image>();
            _flashImage.sprite = _vignetteSprite;
            _flashImage.color = new Color(_flashColor.r, _flashColor.g, _flashColor.b, 0f);
            _flashImage.raycastTarget = false;
            _flashImage.enabled = false;

            var rect = _flashImage.rectTransform;
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;
        }
    }
}
