Shader "Weixin/Environment/GrassGround_v02"
{
    Properties
    {
        _Color ("Tint", Color) = (1,1,1,1)
        _MainTex ("Albedo", 2D) = "white" {}
        _MacroTex ("Macro Noise", 2D) = "gray" {}
        _MacroScale ("Macro Scale (cycles per UV)", Float) = 0.25
        _MacroStrength ("Macro Strength", Range(0, 0.4)) = 0.1
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 200

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows
        #pragma target 3.0

        sampler2D _MainTex;
        sampler2D _MacroTex;
        float _MacroScale;
        float _MacroStrength;
        fixed4 _Color;

        struct Input
        {
            float2 uv_MainTex;
        };

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex);
            // low-frequency modulation that breaks up the tile repetition
            fixed m = tex2D(_MacroTex, IN.uv_MainTex * _MacroScale).r;
            float mod = 1.0 + (m - 0.5) * 2.0 * _MacroStrength;

            o.Albedo = c.rgb * _Color.rgb * mod;
            o.Metallic = 0.0;
            o.Smoothness = 0.0;
            o.Alpha = 1.0;
        }
        ENDCG
    }

    FallBack "Diffuse"
}
