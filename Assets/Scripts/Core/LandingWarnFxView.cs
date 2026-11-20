using UnityEngine;

namespace CasualPrototype.Core
{
    /// <summary>
    /// 跳跃落点预警特效视图：贴地填充倒计时圈（Quad + LandingWarnCircle shader）。
    /// 由敌人 AI 或演示脚本调用 ShowAt() 开始倒计时，填充进度随时间推进，走完后自动隐藏。
    /// Update 内零 GC：MaterialPropertyBlock 实例复用，shader 属性 ID 全部缓存。
    /// </summary>
    public sealed class LandingWarnFxView : MonoBehaviour
    {
        [Header("配置")]
        [SerializeField]
        private LandingWarnFxConfig _config;

        [Header("显示")]
        [Tooltip("承载预警圈的 MeshRenderer（Quad）")]
        [SerializeField]
        private MeshRenderer _circleRenderer;

        private static readonly int FillId = Shader.PropertyToID("_Fill");
        private static readonly int InvertFillId = Shader.PropertyToID("_InvertFill");
        private static readonly int FillColorId = Shader.PropertyToID("_FillColor");
        private static readonly int EdgeColorId = Shader.PropertyToID("_EdgeColor");
        private static readonly int EdgeWidthId = Shader.PropertyToID("_EdgeWidth");

        private MaterialPropertyBlock _propertyBlock;
        private float _elapsed;
                private float _activeDuration;
private bool _playing;

        /// <summary>预警倒计时是否进行中。</summary>
        public bool IsPlaying => _playing;

        private void Awake()
        {
            _propertyBlock = new MaterialPropertyBlock();
            if (_circleRenderer == null)
            {
                _circleRenderer = GetComponent<MeshRenderer>();
            }
        }

        /// <summary>在指定落点显示预警圈并开始倒计时（fill 0 → 1）。</summary>
        /// <summary>在指定落点显示预警圈并开始倒计时（fill 0 → 1），时长取配置。</summary>
        public void ShowAt(Vector3 landingPosition)
        {
            ShowAt(landingPosition, _config != null ? _config.WarnDuration : 1f);
        }

        /// <summary>在指定落点显示预警圈，并覆盖倒计时时长（用于跳跃动画时序同步）。</summary>
        public void ShowAt(Vector3 landingPosition, float durationOverride)
        {
            ShowAt(landingPosition, durationOverride, _config != null ? _config.Radius : 0f);
        }

        /// <summary>使用攻击判定的半径显示预警，避免预警范围和实际伤害范围不一致。</summary>
        public void ShowAt(Vector3 landingPosition, float durationOverride, float radiusOverride)
        {
            if (_config == null || _circleRenderer == null)
            {
                return;
            }

            var position = landingPosition;
            position.y += _config.GroundOffset;
            transform.position = position;

            float diameter = Mathf.Max(0f, radiusOverride) * 2f;
            // Circle 子物体旋转后位于根节点的 XZ 平面，两个水平轴都必须使用直径。
            transform.localScale = new Vector3(diameter, 1f, diameter);

            ApplyStaticProperties();

            _elapsed = 0f;
            _activeDuration = Mathf.Max(0.01f, durationOverride);
            _playing = true;
            SetFill(0f);
            _circleRenderer.enabled = true;
        }

        /// <summary>立即隐藏预警圈（例如技能被打断）。</summary>
        public void Hide()
        {
            _playing = false;
            if (_circleRenderer != null)
            {
                _circleRenderer.enabled = false;
            }
        }

        private void Update()
        {
            if (!_playing || _config == null)
            {
                return;
            }

            _elapsed += Time.deltaTime;
            float progress = Mathf.Clamp01(_elapsed / _activeDuration);
            SetFill(progress);

            if (progress >= 1f)
            {
                _playing = false;
                if (_config.HideWhenComplete)
                {
                    _circleRenderer.enabled = false;
                }
            }
        }

        private void ApplyStaticProperties()
        {
            _circleRenderer.GetPropertyBlock(_propertyBlock);
            _propertyBlock.SetColor(FillColorId, _config.FillColor);
            _propertyBlock.SetColor(EdgeColorId, _config.EdgeColor);
            _propertyBlock.SetFloat(EdgeWidthId, _config.EdgeWidth);
            _propertyBlock.SetFloat(InvertFillId, _config.InvertFill ? 1f : 0f);
            _circleRenderer.SetPropertyBlock(_propertyBlock);
        }

        private void SetFill(float value)
        {
            _circleRenderer.GetPropertyBlock(_propertyBlock);
            _propertyBlock.SetFloat(FillId, value);
            _circleRenderer.SetPropertyBlock(_propertyBlock);
        }
    }
}
