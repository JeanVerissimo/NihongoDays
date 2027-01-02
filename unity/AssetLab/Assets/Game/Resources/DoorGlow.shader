// A soft frame of light. The strength at each corner is in the vertex color, and it breathes slowly.
Shader "NihongoDays/DoorGlow"
{
    Properties { _Color ("Color", Color) = (1, 0.6, 0.06, 1) }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "RenderType" = "Transparent" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
            CBUFFER_END

            struct Corner { float4 position : POSITION; half4 color : COLOR; };
            struct Pixel { float4 position : SV_POSITION; half strength : TEXCOORD0; };

            Pixel Vertex(Corner corner)
            {
                Pixel pixel;
                pixel.position = TransformObjectToHClip(corner.position.xyz);
                pixel.strength = corner.color.a;
                return pixel;
            }

            half4 Fragment(Pixel pixel) : SV_Target
            {
                return half4(_Color.rgb, _Color.a * pixel.strength * (0.82 + 0.18 * sin(_Time.y * 2.5)));
            }
            ENDHLSL
        }
    }
}
