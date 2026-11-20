Shader "CasualPrototype/OasisWater"
{
    Properties
    {
        _MainTex ("Water Color", 2D) = "white" {}
        _Glossiness ("Smoothness", Range(0, 1)) = 0.33
        _EmissionColor ("Water Fill", Color) = (0.007, 0.045, 0.046, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 180

        CGPROGRAM
        #pragma surface surf Standard noforwardadd
        #pragma target 3.0

        sampler2D _MainTex;
        half _Glossiness;
        half4 _EmissionColor;

        struct Input
        {
            float2 uv_MainTex;
        };

        void surf(Input input, inout SurfaceOutputStandard output)
        {
            float2 uv = input.uv_MainTex;
            float time = _Time.y;
            float phaseA = dot(uv, float2(14.0, 39.0)) - time * 1.55;
            float phaseB = dot(uv, float2(-21.0, 17.0)) + time * 1.1;
            float rippleA = sin(phaseA);
            float rippleB = sin(phaseB);
            half3 color = tex2D(_MainTex, uv).rgb;
            half shore = smoothstep(0.29, 0.47, length((uv - 0.5) * float2(0.88, 1.0)));
            half shimmer = pow(saturate((rippleA + rippleB) * 0.24 + 0.50), 5);

            output.Albedo = lerp(color * half3(0.78, 0.91, 1.05), color * half3(1.18, 1.12, 0.93), shore);
            output.Normal = normalize(half3(cos(phaseA) * 0.042, cos(phaseB) * 0.057, 1.0));
            output.Emission = _EmissionColor.rgb + shimmer * half3(0.050, 0.095, 0.081);
            output.Smoothness = _Glossiness;
            output.Alpha = 1;
        }
        ENDCG
    }
    FallBack "Standard"
}
