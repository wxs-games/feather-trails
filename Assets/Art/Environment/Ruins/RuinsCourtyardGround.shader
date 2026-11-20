Shader "CasualPrototype/RuinsCourtyardGround"
{
    Properties
    {
        _MainTex ("Soil Noise", 2D) = "gray" {}
        _DustColor ("Dry Soil", Color) = (0.74, 0.62, 0.43, 1)
        _ShadeColor ("Packed Soil", Color) = (0.57, 0.47, 0.32, 1)
        _MossColor ("Dry Moss", Color) = (0.45, 0.49, 0.27, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 180

        CGPROGRAM
        #pragma surface surf Standard noforwardadd
        #pragma target 3.0

        sampler2D _MainTex;
        half4 _DustColor;
        half4 _ShadeColor;
        half4 _MossColor;

        struct Input
        {
            float3 worldPos;
        };

        void surf(Input input, inout SurfaceOutputStandard output)
        {
            float2 position = input.worldPos.xz;
            half4 textureSample = tex2D(_MainTex, position * 0.16);
            half coarse = tex2D(_MainTex, position * 0.043 + 0.21).r;
            half border = max(abs(position.x) / 15.3, abs(position.y - 0.5) / 16.7);
            half edgeMoss = smoothstep(0.72, 1.04, border + (coarse - 0.5) * 0.26);
            half growth = smoothstep(0.18, 0.65, 0.62 * coarse + 0.38 * textureSample.r);
            half3 soil = lerp(_ShadeColor.rgb, _DustColor.rgb, saturate(0.66 + (coarse - 0.5) * 0.6 + (textureSample.r - 0.5) * 0.7));

            output.Albedo = lerp(soil, _MossColor.rgb * (0.84 + textureSample.g * 0.28), edgeMoss * growth * 0.88);
            output.Smoothness = 0.10;
            output.Alpha = 1;
        }
        ENDCG
    }
    FallBack "Standard"
}
