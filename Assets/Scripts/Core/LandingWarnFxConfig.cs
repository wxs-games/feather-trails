using UnityEngine;

namespace CasualPrototype.Core
{
    /// <summary>
    /// 落点预警特效配置（ScriptableObject）。
    /// 对应 Docs/specs/07-Visual R-VIS-005：跳跃落点红色圆形预警，持续 1 秒。
    /// 数值与颜色全部来自配置资产，Inspector 修改无需重新编译。
    /// </summary>
    [CreateAssetMenu(menuName = "CasualPrototype/LandingWarnFxConfig", fileName = "LandingWarnFxConfig")]
    public class LandingWarnFxConfig : ScriptableObject
    {
        [Header("范围与时长")]
        [Tooltip("预警圈半径（米）")]
        [SerializeField]
        private float _radius = 1.5f;

        [Tooltip("预警持续时间（秒）；spec R-VIS-005 定为 1 秒")]
        [Min(0.1f)]
        [SerializeField]
        private float _warnDuration = 1f;

        [Header("颜色")]
        [Tooltip("内部填充色（含透明度）")]
        [SerializeField]
        private Color _fillColor = new Color(1f, 0.15f, 0.1f, 0.55f);

        [Tooltip("外圈描边色（含透明度）")]
        [SerializeField]
        private Color _edgeColor = new Color(1f, 0.4f, 0.2f, 1f);

        [Range(0.01f, 0.5f)]
        [Tooltip("描边相对宽度（占半径比例 0~0.5）")]
        [SerializeField]
        private float _edgeWidth = 0.08f;

        [Header("填充方向")]
        [Tooltip("勾选：填充从满圈向中心收缩（倒计时感）；不勾：填充从中心向外生长")]
        [SerializeField]
        private bool _invertFill = true;

        [Header("行为")]
        [Tooltip("填充进度走完后自动隐藏")]
        [SerializeField]
        private bool _hideWhenComplete = true;

        [Tooltip("贴地偏移（米），避免与地面 Z 冲突")]
        [SerializeField]
        private float _groundOffset = 0.02f;

        public float Radius => _radius;
        public float WarnDuration => _warnDuration;
        public Color FillColor => _fillColor;
        public Color EdgeColor => _edgeColor;
        public float EdgeWidth => _edgeWidth;
        public bool InvertFill => _invertFill;
        public bool HideWhenComplete => _hideWhenComplete;
        public float GroundOffset => _groundOffset;
    }
}