Shader "CasualPrototype/LandingWarnCircle"
{
    Properties
    {
        _FillColor ("Fill Color", Color) = (1, 0.15, 0.1, 0.55)
        _EdgeColor ("Edge Color", Color) = (1, 0.4, 0.2, 1)
        _EdgeWidth ("Edge Width", Range(0.01, 0.5)) = 0.08
        _Fill ("Fill", Range(0, 1)) = 0
        _InvertFill ("Invert Fill", Float) = 1
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" "PreviewType" = "Plane" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            fixed4 _FillColor;
            fixed4 _EdgeColor;
            fixed _EdgeWidth;
            fixed _Fill;
            fixed _InvertFill;

            struct appdata
            {
                float4 vertex : POSITION;
                float2 uv : TEXCOORD0;
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
            };

            v2f vert(appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = v.uv;
                return o;
            }

            fixed4 frag(v2f i) : SV_Target
            {
                // Quad UV (0..1) → 圆盘径向距离：中心 0，边缘 1，四角 > 1 被裁掉
                float r = distance(i.uv, float2(0.5, 0.5)) * 2.0;
                clip(1.0 - r);

                float level = saturate(_Fill);
                // InvertFill=1：填充从满圈向中心收缩（r >= level 区域亮）
                // InvertFill=0：填充从中心向外生长（r <= level 区域亮）
                float inFill = _InvertFill > 0.5 ? step(level, r) : step(r, level);
                float edge = step(1.0 - _EdgeWidth, r);

                // 范围底色（暗红）→ 填充区亮红 → 外圈描边
                fixed4 col;
                col.rgb = lerp(_FillColor.rgb * 0.45, _FillColor.rgb, inFill);
                col.a = lerp(_FillColor.a * 0.35, _FillColor.a, inFill);
                col.rgb = lerp(col.rgb, _EdgeColor.rgb, edge);
                col.a = lerp(col.a, _EdgeColor.a, edge);
                return col;
            }
            ENDCG
        }
    }
    Fallback Off
}