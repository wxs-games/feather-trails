Shader "Weixin/Environment/Vegetation Wind"
{
    Properties
    {
        _Color ("Color", Color) = (1,1,1,1)
        _MainTex ("Albedo", 2D) = "white" {}
        _Glossiness ("Smoothness", Range(0,1)) = 0
        _Metallic ("Metallic", Range(0,1)) = 0
        _BumpMap ("Normal Map", 2D) = "bump" {}
        _BumpScale ("Normal Strength", Float) = 1
        _OcclusionMap ("Occlusion", 2D) = "white" {}
        _OcclusionStrength ("Occlusion Strength", Range(0,1)) = 1
        [HideInInspector] _WindProfile ("Start Height, Inverse Height, Amplitude, Phase", Vector) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "DisableBatching"="True" }
        CGPROGRAM
        #pragma target 3.0
        #pragma surface surf Standard vertex:WindVertex addshadow fullforwardshadows
        #pragma shader_feature_local _NORMALMAP
        #pragma shader_feature_local _OCCLUSIONMAP

        sampler2D _MainTex;
        sampler2D _OcclusionMap;
        half _OcclusionStrength;
        fixed4 _Color;
        half _Glossiness;
        half _Metallic;
        #ifdef _NORMALMAP
        sampler2D _BumpMap;
        half _BumpScale;
        #endif

        UNITY_INSTANCING_BUFFER_START(Wind)
            UNITY_DEFINE_INSTANCED_PROP(float4, _WindProfile)
        UNITY_INSTANCING_BUFFER_END(Wind)

        struct Input
        {
            float2 uv_MainTex;
        };

        void WindVertex(inout appdata_full v)
        {
            float4 profile = UNITY_ACCESS_INSTANCED_PROP(Wind, _WindProfile);
            float3 world = mul(unity_ObjectToWorld, v.vertex).xyz;
            float height = saturate((world.y - profile.x) * profile.y);
            float time = _Time.y * 2.2;
            float wave = sin(time + profile.w) + .24 * sin(time * 1.73 + profile.w * .63);
            float amount = height * height * wave * profile.z;
            v.vertex.xyz += mul((float3x3)unity_WorldToObject, float3(amount, 0, amount * .47));
        }

        void surf(Input input, inout SurfaceOutputStandard output)
        {
            output.Albedo = tex2D(_MainTex, input.uv_MainTex).rgb * _Color.rgb;
            output.Smoothness = _Glossiness;
            output.Metallic = _Metallic;
            output.Occlusion = 1;
            #ifdef _OCCLUSIONMAP
            output.Occlusion = lerp(1, tex2D(_OcclusionMap, input.uv_MainTex).g, _OcclusionStrength);
            #endif
            #ifdef _NORMALMAP
            output.Normal = UnpackScaleNormal(tex2D(_BumpMap, input.uv_MainTex), _BumpScale);
            #endif
            output.Alpha = 1;
        }
        ENDCG
    }
    FallBack "Standard"
}
