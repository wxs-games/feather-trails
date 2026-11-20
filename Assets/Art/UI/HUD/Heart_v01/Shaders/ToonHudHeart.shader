// 三渲二 HUD 爱心：Built-in 管线，色阶漫反射 + 反向外扩描边。
// 用于 HUD 上的 3D 爱心图标；光照方向固定，不依赖场景灯光，保证 HUD 观感稳定。
Shader "CasualPrototype/Toon/HudHeart"
{
    Properties
    {
        [Header(Albedo)]
        _MainTex ("Albedo", 2D) = "white" {}
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _Desaturate ("Desaturate", Range(0, 1)) = 0

        [Header(Toon Lighting)]
        _ShadowColor ("Shadow Tint", Color) = (0.72, 0.62, 0.62, 1)
        _Ambient ("Ambient", Range(0, 1)) = 0.22
        _Steps ("Toon Steps", Range(1, 6)) = 3
        _LightDir ("Light Dir (World)", Vector) = (0.35, 0.55, 0.75, 0)

        [Header(Rim)]
        _RimColor ("Rim Color", Color) = (1, 0.86, 0.9, 1)
        _RimPower ("Rim Power", Range(1, 8)) = 3
        _RimStrength ("Rim Strength", Range(0, 1)) = 0.2

        [Header(Outline)]
        _OutlineColor ("Outline Color", Color) = (0.16, 0.08, 0.08, 1)
        _OutlineWidth ("Outline Width (px)", Range(0, 16)) = 3
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" }

        // 描边：反向外扩，只画背面，形成剪影轮廓
        Pass
        {
            Name "OUTLINE"
            Cull Front
            ZWrite On
            ZTest LEqual

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            float _OutlineWidth;
            float4 _OutlineColor;

            struct appdata
            {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
            };

            v2f vert (appdata v)
            {
                v2f o;
                float4 clipPos = UnityObjectToClipPos(v.vertex);
                float3 viewNormal = mul((float3x3)UNITY_MATRIX_IT_MV, v.normal);
                float2 projNormal = TransformViewToProjection(viewNormal.xy);
                // 按屏幕像素描边，避免 HUD 在不同分辨率下粗细跳变
                float2 dir = normalize(projNormal + float2(1e-5, 1e-5));
                clipPos.xy += dir * (_OutlineWidth * 2.0 / _ScreenParams.y) * clipPos.w;
                o.pos = clipPos;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                return _OutlineColor;
            }
            ENDCG
        }

        // 主体：固定方向的两到三阶卡通光照 + 边缘光
        Pass
        {
            Name "TOON"
            Tags { "LightMode" = "ForwardBase" }
            Cull Back
            ZWrite On
            ZTest LEqual

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            sampler2D _MainTex;
            float4 _MainTex_ST;
            fixed4 _Color;
            fixed4 _ShadowColor;
            fixed4 _RimColor;
            float _Ambient;
            float _Steps;
            float4 _LightDir;
            float _RimPower;
            float _RimStrength;
            float _Desaturate;

            struct appdata
            {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
                float2 uv : TEXCOORD0;
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 worldNormal : TEXCOORD1;
                float3 worldPos : TEXCOORD2;
            };

            v2f vert (appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = TRANSFORM_TEX(v.uv, _MainTex);
                o.worldNormal = UnityObjectToWorldNormal(v.normal);
                o.worldPos = mul(unity_ObjectToWorld, v.vertex).xyz;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float3 n = normalize(i.worldNormal);
                float3 l = normalize(_LightDir.xyz);
                float ndl = saturate(dot(n, l) * 0.5 + 0.5);

                float steps = max(_Steps, 1.0);
                float toon = saturate(floor(ndl * steps) / max(steps - 1.0, 1.0));

                float3 albedo = tex2D(_MainTex, i.uv).rgb * _Color.rgb;
                float gray = dot(albedo, float3(0.299, 0.587, 0.114));
                albedo = lerp(albedo, gray * float3(0.6, 0.6, 0.66), _Desaturate);

                float3 lit = albedo * lerp(_ShadowColor.rgb, float3(1.0, 1.0, 1.0), toon);
                lit += albedo * _Ambient;

                float3 viewDir = normalize(_WorldSpaceCameraPos.xyz - i.worldPos);
                float rim = pow(1.0 - saturate(dot(n, viewDir)), _RimPower) * _RimStrength;
                lit += _RimColor.rgb * rim;

                return fixed4(lit, 1.0);
            }
            ENDCG
        }
    }

    Fallback "Unlit/Texture"
}
