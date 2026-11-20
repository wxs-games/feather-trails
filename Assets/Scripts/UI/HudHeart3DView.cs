using CasualPrototype.Combat;
using UnityEngine;
using UnityEngine.UI;

namespace CasualPrototype.UI
{
    /// <summary>
    /// 三渲二 HUD 爱心：用 3D 模型替换 <see cref="HudView"/> 里的 2D 心形 Image。
    /// 位置与尺寸直接跟随现有 UI 锚点，渲染交给只画 HUDPreview 层的专用正交相机。
    /// 只订阅 PlayerHealth 事件，不持有游戏状态（AGENTS.md 系统解耦）。
    /// LateUpdate 内零 GC：复用 Vector3[4]，不创建临时数组或字符串。
    /// </summary>
    public sealed class HudHeart3DView : MonoBehaviour
    {
        [Header("系统引用")]
        [Tooltip("玩家生命值；与 HudView 使用同一个 PlayerHealth")]
        [SerializeField]
        private PlayerHealth _playerHealth;

        [Tooltip("只渲染 HUDPreview 层的专用正交相机")]
        [SerializeField]
        private Camera _hudCamera;

        [Header("资源")]
        [Tooltip("心形预制体（模型 + 满血材质）")]
        [SerializeField]
        private GameObject _heartPrefab;

        [Tooltip("满血材质")]
        [SerializeField]
        private Material _fullMaterial;

        [Tooltip("空血灰化材质")]
        [SerializeField]
        private Material _emptyMaterial;

        [Header("UI 锚点")]
        [Tooltip("沿用 HudView 的心形 Image 作为屏幕位置/尺寸锚点；Image 会被设为全透明")]
        [SerializeField]
        private Image[] _anchors;

        [Header("3D 布局")]
        [Tooltip("心形模型原始高度（米），用于把屏幕像素换算成缩放")]
        [Min(0.001f)]
        [SerializeField]
        private float _modelHeight = 0.2758f;

        [Tooltip("心形到 HUD 相机的距离")]
        [Min(0.1f)]
        [SerializeField]
        private float _distance = 2f;

        [Tooltip("心形相对 HUD 相机的 Y 轴旋转；180 让模型正面朝向相机")]
        [SerializeField]
        private float _yaw = 180f;

        private GameObject[] _hearts;
        private MeshRenderer[] _renderers;
        private readonly Vector3[] _corners = new Vector3[4];
        private int _hudLayer = -1;

        [Header("受伤反馈")]
        [Tooltip("失去的爱心脉冲持续时间（秒）。")]
        [Min(0.01f)] [SerializeField] private float _damagePulseDuration = 0.3f;
        [Tooltip("失去的爱心脉冲时的最大缩放倍数。")]
        [Min(1f)] [SerializeField] private float _damagePulseScale = 1.25f;
        private float _damagePulseRemaining;
        private int _pulseFirst;
        private int _pulseEnd;

        private void Awake()
        {
            InitializeHearts();
        }

        private void OnEnable()
        {
            if (!HeartsReady())
            {
                InitializeHearts();
            }

            if (!enabled || _playerHealth == null)
            {
                return;
            }

            _playerHealth.OnHPChanged += HandleHPChanged;
            _playerHealth.OnDamaged += HandleDamaged;
            HandleHPChanged((int)_playerHealth.CurrentHP, _playerHealth.MaxHP);
        }

        private void InitializeHearts()
        {
            if (HeartsReady())
            {
                return;
            }

            // 组件被重新启用 / 域重载后，清掉可能残留的旧心形再重建
            if (_hearts != null)
            {
                for (int i = 0; i < _hearts.Length; i++)
                {
                    if (_hearts[i] != null)
                    {
                        Destroy(_hearts[i]);
                    }
                }
            }

            _hudLayer = LayerMask.NameToLayer("HUDPreview");
            if (_hudLayer < 0)
            {
                Debug.LogError("[HudHeart3DView] 未找到 HUDPreview 层，3D 爱心无法被 HUD 相机渲染。", this);
                enabled = false;
                return;
            }

            if (_playerHealth == null || _hudCamera == null || _heartPrefab == null
                || _fullMaterial == null || _emptyMaterial == null
                || _anchors == null || _anchors.Length == 0)
            {
                Debug.LogWarning("[HudHeart3DView] 引用未接线完整，3D 爱心不显示。", this);
                enabled = false;
                return;
            }

            int count = _anchors.Length;
            for (int i = 0; i < count; i++)
            {
                if (_anchors[i] == null)
                {
                    Debug.LogWarning("[HudHeart3DView] 锚点缺失，3D 爱心不显示。", this);
                    enabled = false;
                    return;
                }
            }

            _hearts = new GameObject[count];
            _renderers = new MeshRenderer[count];

            for (int i = 0; i < count; i++)
            {
                Image anchor = _anchors[i];
                // HudView 仍会切换 Image.enabled；这里把颜色设为全透明，避免红圈重新出现
                anchor.color = new Color(1f, 1f, 1f, 0f);
                anchor.raycastTarget = false;

                GameObject heart = Instantiate(_heartPrefab, _hudCamera.transform);
                heart.name = "HudHeart3D_" + i;
                heart.transform.localRotation = Quaternion.Euler(0f, _yaw, 0f);
                SetLayerRecursive(heart, _hudLayer);

                _hearts[i] = heart;
                _renderers[i] = heart.GetComponentInChildren<MeshRenderer>();
            }
        }

        private bool HeartsReady()
        {
            if (_hearts == null || _renderers == null || _hearts.Length == 0
                || _hearts.Length != _renderers.Length)
            {
                return false;
            }

            for (int i = 0; i < _hearts.Length; i++)
            {
                if (_hearts[i] == null || _renderers[i] == null)
                {
                    return false;
                }
            }

            return true;
        }

        private void Start()
        {
            if (!HeartsReady())
            {
                InitializeHearts();
            }

            if (!enabled || _playerHealth == null)
            {
                return;
            }

            // Start 时所有 Awake 已完成，可安全读取 PlayerHealth 初始值
            HandleHPChanged((int)_playerHealth.CurrentHP, _playerHealth.MaxHP);
        }

        private void OnDisable()
        {
            if (_playerHealth != null)
            {
                _playerHealth.OnHPChanged -= HandleHPChanged;
                _playerHealth.OnDamaged -= HandleDamaged;
            }
        }

        private void HandleHPChanged(int current, int max)
        {
            if (_hearts == null || _renderers == null)
            {
                return;
            }

            for (int i = 0; i < _hearts.Length; i++)
            {
                if (_renderers[i] != null)
                {
                    _renderers[i].sharedMaterial = i < current ? _fullMaterial : _emptyMaterial;
                }
            }
        }

        private void HandleDamaged(int damage, GameObject instigator)
        {
            bool alreadyPulsing = _damagePulseRemaining > 0f;
            _pulseFirst = Mathf.Max(0, (int)_playerHealth.CurrentHP);
            _pulseEnd = _pulseFirst + damage;
            _damagePulseRemaining = _damagePulseDuration;
            if (!alreadyPulsing && _hearts != null)
            {
                for (int i = _pulseFirst; i < _pulseEnd && i < _hearts.Length; i++)
                    if (_hearts[i] != null) _hearts[i].transform.localScale *= _damagePulseScale;
            }
        }

        private void LateUpdate()
        {
            if (_hudCamera == null || _hearts == null)
            {
                return;
            }

            int screenWidth = Screen.width;
            int screenHeight = Screen.height;
            if (screenWidth <= 0 || screenHeight <= 0)
            {
                return;
            }

            float worldHeight = _hudCamera.orthographicSize * 2f;
            float worldWidth = worldHeight * _hudCamera.aspect;
            float pulse = 1f;
            if (_damagePulseRemaining > 0f)
            {
                _damagePulseRemaining = Mathf.Max(0f, _damagePulseRemaining - Time.unscaledDeltaTime);
                float remaining = _damagePulseRemaining / Mathf.Max(0.01f, _damagePulseDuration);
                pulse += (_damagePulseScale - 1f) * remaining;
            }

            for (int i = 0; i < _hearts.Length; i++)
            {
                Image anchor = _anchors[i];
                if (anchor == null || _hearts[i] == null)
                {
                    continue;
                }

                anchor.rectTransform.GetWorldCorners(_corners);
                Vector2 bottomLeft = RectTransformUtility.WorldToScreenPoint(null, _corners[0]);
                Vector2 topRight = RectTransformUtility.WorldToScreenPoint(null, _corners[2]);
                Vector2 center = (bottomLeft + topRight) * 0.5f;
                float pixelHeight = Mathf.Abs(topRight.y - bottomLeft.y);

                float localX = (center.x / screenWidth - 0.5f) * worldWidth;
                float localY = (center.y / screenHeight - 0.5f) * worldHeight;
                float scale = (pixelHeight / screenHeight) * worldHeight / _modelHeight;
                if (i >= _pulseFirst && i < _pulseEnd) scale *= pulse;

                Transform t = _hearts[i].transform;
                t.localPosition = new Vector3(localX, localY, _distance);
                t.localScale = Vector3.one * scale;
            }
        }

        private static void SetLayerRecursive(GameObject go, int layer)
        {
            go.layer = layer;
            Transform t = go.transform;
            for (int i = 0; i < t.childCount; i++)
            {
                SetLayerRecursive(t.GetChild(i).gameObject, layer);
            }
        }
    }
}
