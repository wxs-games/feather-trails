Shader "CasualPrototype/Ruins Boss Ground FX"
{
    Properties
    {
        _Stage ("Stage", Float) = 0
        _Progress ("Progress", Range(0, 1)) = 0
        [HideInInspector] _DomainStartTurn ("Domain Start Turn", Float) = 0
        [HideInInspector] _StrikeMask ("Strike Footprint", Vector) = (0, 0, 0, 0)
        [NoScaleOffset] _SlamFrames ("Slam Light Frames (8 × 4)", 2D) = "black" {}
        [NoScaleOffset] _LaneFrames ("Lane Spike Frames (8 × 4)", 2D) = "black" {}
    }
    SubShader
    {
        Tags { "Queue" = "Transparent+5" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            Offset -1, -1

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            float _Stage;
            float _Progress;
            float _DomainStartTurn;
            float4 _StrikeMask;
            sampler2D _SlamFrames;
            float4 _SlamFrames_TexelSize;
            sampler2D _LaneFrames;
            float4 _LaneFrames_TexelSize;

            struct Attributes
            {
                float4 position : POSITION;
                float2 uv : TEXCOORD0;
            };

            struct Varyings
            {
                float4 position : SV_POSITION;
                float2 uv : TEXCOORD0;
            };

            Varyings vert(Attributes input)
            {
                Varyings output;
                output.position = UnityObjectToClipPos(input.position);
                output.uv = input.uv;
                return output;
            }

            float band(float radius, float center, float width)
            {
                return 1.0 - smoothstep(width, width + 0.015, abs(radius - center));
            }

            half3 SampleSlamLight(float2 uv, float time)
            {
                // The 24 frames of the one-second clip are packed left to right, top to bottom.
                float frame = min(floor(time * 24.0), 23.0);
                float2 cell = float2(fmod(frame, 8.0), 3.0 - floor(frame / 8.0));
                float2 size = float2(1.0 / 8.0, 1.0 / 4.0);
                float2 inset = 0.5 * _SlamFrames_TexelSize.xy;
                float2 atlasUV = cell * size + lerp(inset, size - inset, uv);
                return tex2D(_SlamFrames, atlasUV).rgb;
            }

            half4 frag(Varyings input) : SV_Target
            {
                float2 p = input.uv * 2.0 - 1.0;
                float r = length(p);
                clip(1.0 - r);
                float t = saturate(_Progress);
                float angle = atan2(p.y, p.x);
                float turn = angle / 6.2831853 + 0.5;

                // The same normalized disk, stripe and ring define gameplay hits on the CPU.
                bool lane = _StrikeMask.w > 0.0;
                bool outerRing = !lane && _StrikeMask.z > 0.0;
                if (_Stage > 1.5 && _Stage < 3.5 && (lane || outerRing))
                {
                    float across = dot(p, _StrikeMask.xy) - _StrikeMask.z;
                    float depth = lane ? abs(across) / _StrikeMask.w : (r - _StrikeMask.z) / (1.0 - _StrikeMask.z);
                    clip(depth);
                    clip(1.0 - depth);

                    if (_Stage < 2.5)
                    {
                        float nearEdge = lane ? 1.0 - depth : min(depth, 1.0 - depth);
                        float rim = 1.0 - smoothstep(0.027, 0.065, nearEdge);
                        float along = dot(p, float2(-_StrikeMask.y, _StrikeMask.x));
                        float pattern = lane ? along * 7.0 - across * 4.0 : turn * 27.0 - depth;
                        float accents = smoothstep(0.78, 0.94, frac(pattern));
                        float countdown = band(depth, 1.0 - t, 0.018);
                        float flash = saturate(rim + countdown * 0.64 + accents * 0.18);
                        float3 danger = lerp(float3(0.75, 0.04, 0.015), float3(1.0, 0.31, 0.12), flash);
                        return half4(danger, saturate(0.30 + t * 0.18 + rim * 0.72 + countdown * 0.35 + accents * 0.17));
                    }

                    if (lane)
                    {
                        float2 direction = float2(_StrikeMask.y, -_StrikeMask.x);
                        float chord = sqrt(max(0.001, 1.0 - _StrikeMask.z * _StrikeMask.z));
                        float2 laneUV = float2(0.5 + dot(p, direction) / (2.0 * chord), 0.5 + across / (2.0 * _StrikeMask.w));
                        float frame = min(floor(t * 24.0), 23.0);
                        float2 tile = float2(fmod(frame, 8.0), 3.0 - floor(frame / 8.0));
                        float2 size = float2(0.125, 0.25);
                        float2 inset = 0.5 * _LaneFrames_TexelSize.xy;
                        return tex2D(_LaneFrames, tile * size + lerp(inset, size - inset, saturate(laneUV)));
                    }

                    float wave = band(depth, 1.0 - saturate(t * 3.5), 0.078);
                    float fade = 1.0 - smoothstep(0.08, 0.55, t);
                    float3 impact = lerp(float3(0.66, 0.13, 0.04), float3(1.0, 0.74, 0.35), saturate(wave + fade * 0.55));
                    return half4(impact, fade * (0.44 + wave * 0.54));
                }

                if (_Stage < 0.5)
                {
                    float fade = 1.0 - smoothstep(0.40, 1.0, t);
                    float sweep = band(r, lerp(0.25, 0.94, saturate(t * 2.3)), 0.036);
                    float etching = band(r, 0.76, 0.013) + band(r, 0.49, 0.013);
                    float range = smoothstep(0.57, 0.61, r) * (1.0 - smoothstep(0.79, 0.82, r));
                    float runes = (1.0 - smoothstep(0.075, 0.15, abs(frac(turn * 12.0) - 0.5))) * range;
                    float glow = (1.0 - smoothstep(0.0, 0.83, r)) * 0.28;
                    float3 teal = float3(0.04, 0.72, 0.52);
                    float3 gold = float3(1.0, 0.72, 0.27);
                    return half4(lerp(teal, gold, saturate(runes * 0.85 + sweep * 0.18)),
                        saturate(glow + etching * 0.64 + sweep * 0.83 + runes * 0.83) * fade);
                }

                if (_Stage < 1.5)
                {
                    float sweep = band(r, lerp(0.9, 0.24, t), 0.025);
                    float arcs = smoothstep(0.34, 0.71, sin(angle * 3.0 - t * 11.0) * 0.5 + 0.5);
                    float rim = band(r, 0.83, 0.022) * arcs;
                    float glow = (1.0 - smoothstep(0.0, 0.82, r)) * (0.16 + t * 0.28);
                    return half4(lerp(float3(0.38, 0.08, 0.63), float3(0.97, 0.55, 0.98),
                        saturate(sweep * 0.64 + rim * 0.65)), saturate(glow + sweep * 0.8 + rim * 0.85));
                }

                if (_Stage < 2.5)
                {
                    float rim = smoothstep(0.92, 0.96, r);
                    float accents = step(0.82, frac(turn * 12.0)) * band(r, 0.86, 0.035);
                    float fill = 1.0 - smoothstep(t - 0.012, t + 0.012, r);
                    float countdown = band(r, max(0.02, t), 0.017) * (1.0 - rim);
                    float3 danger = lerp(float3(0.60, 0.025, 0.012), float3(1.0, 0.18, 0.045), fill);
                    float3 rimColor = lerp(float3(1.0, 0.16, 0.08), float3(1.0, 0.47, 0.18), smoothstep(0.75, 1.0, t));
                    float3 color = lerp(danger, rimColor, saturate(rim + accents * 0.71 + countdown * 0.62));
                    return half4(color, saturate(0.16 + fill * 0.33 + rim * 0.84 + accents * 0.28 + countdown * 0.43));
                }

                if (_Stage > 3.5)
                {
                    float edge = smoothstep(0.967, 0.993, r);
                    float fringe = smoothstep(0.87, 0.98, r);
                    float teeth = smoothstep(0.77, 0.91, frac(turn * 32.0));
                    float marks = teeth * smoothstep(0.93, 0.969, r);
                    float pulse = 0.89 + 0.11 * sin(turn * 25.13274 - _Time.y * 2.8);
                    float3 tint = lerp(float3(0.27, 0.13, 0.71), float3(0.35, 0.97, 1.0), saturate(edge + marks * 0.6));
                    float distanceFromStart = abs(frac(turn - _DomainStartTurn + 0.5) - 0.5) * 2.0;
                    float sweep = lerp(0.035, 1.05, smoothstep(0.0, 0.93, t));
                    float lit = 1.0 - smoothstep(sweep - 0.035, sweep + 0.028, distanceFromStart);
                    float tip = 1.0 - smoothstep(0.01, 0.10, abs(distanceFromStart - sweep));
                    tip *= smoothstep(0.0, 0.10, t) * (1.0 - smoothstep(0.80, 1.0, t));
                    // Keep a faint outline readable from the instant the movement boundary goes live.
                    float guide = smoothstep(0.981, 0.996, r) * 0.44;
                    float edgeAlpha = saturate(edge * 0.92 + marks * 0.66 + fringe * 0.4) * pulse;
                    float flare = smoothstep(0.90, 0.99, r) * tip;
                    float3 color = lerp(tint, float3(0.84, 1.0, 1.0), flare);
                    return half4(color, saturate(lerp(guide, edgeAlpha, lit) + flare * 0.60));
                }

                // The brief ground shock retains its cadence as the light plays for one second.
                float lightTime = t;
                t = saturate(t * 1.25);
                float waveTime = saturate(t * 2.8);
                float waveRadius = lerp(0.20, 0.98, 1.0 - (1.0 - waveTime) * (1.0 - waveTime));
                float shock = band(r, waveRadius, lerp(0.085, 0.025, waveTime)) * (1.0 - waveTime);
                float flash = (1.0 - smoothstep(0.0, 0.68, r)) * (1.0 - smoothstep(0.0, 0.32, t));
                float ray = abs(frac(turn * 9.0 + 0.13 * sin(r * 30.0)) - 0.5);
                float cracks = (1.0 - smoothstep(0.021, 0.075, ray)) *
                    smoothstep(0.14, 0.27, r) * (1.0 - smoothstep(0.67, 0.92, r));
                cracks *= 1.0 - smoothstep(0.2, 1.0, t);
                float3 hot = lerp(float3(1.0, 0.25, 0.07), float3(1.0, 0.88, 0.48), saturate(shock * 2.0 + flash));
                float3 color = lerp(float3(0.23, 0.07, 0.18), hot, saturate(shock * 2.2 + flash + (1.0 - t) * cracks));
                float groundAlpha = saturate(shock * 1.8 + flash * 0.74 + cracks * 0.81) * (1.0 - smoothstep(0.965, 1.0, r));
                half3 light = SampleSlamLight(input.uv, lightTime);
                half lightAlpha = max(light.r, max(light.g, light.b));
                float visibleGround = groundAlpha * (1.0 - lightAlpha);
                float alpha = lightAlpha + visibleGround;
                return half4((light + color * visibleGround) / max(0.001, alpha), alpha);
            }
            ENDCG
        }
    }
    Fallback Off
}
