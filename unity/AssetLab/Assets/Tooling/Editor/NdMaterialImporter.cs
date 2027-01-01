using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.AssetImporters;
using UnityEngine;
using UnityEngine.Rendering;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>
    /// Builds a URP Lit material from the .ndmat file that Blender exports.
    /// Blender stays the only place where a shared material is edited.
    /// </summary>
    [ScriptedImporter(3, "ndmat")]
    public sealed class NdMaterialImporter : ScriptedImporter
    {
        const string ShaderPath = "Packages/com.unity.render-pipelines.universal/Shaders/Lit.shader";

        [Serializable]
        sealed class Description
        {
            public float[] baseColor;
            public float metallic;
            public float smoothness;
            public float[] emission;
            public string baseMap;
            public string normalMap;
            public string maskMap;
            public string emissionMap;
            public float opacity = 1f; // Blender writes this only for see-through materials.

            public IEnumerable<string> TexturePaths()
            {
                foreach (var name in new[] { baseMap, normalMap, maskMap, emissionMap })
                    if (!string.IsNullOrEmpty(name)) yield return TexturePath(name);
            }
        }

        static string TexturePath(string name) => $"{ArtImportRules.Root}Textures/{name}.png";

        static Description Read(string path) => JsonUtility.FromJson<Description>(File.ReadAllText(path));

        // Unity imports these first. Without it, a fresh clone can reach the
        // material before the shader exists and the import fails.
        static string[] GatherDependenciesFromSourceFile(string path)
        {
            var paths = new List<string> { ShaderPath };
            paths.AddRange(Read(path).TexturePaths());
            return paths.ToArray();
        }

        public override void OnImportAsset(AssetImportContext context)
        {
            var description = Read(context.assetPath);
            var shader = Load<Shader>(context, ShaderPath);
            if (shader == null) return;

            var material = new Material(shader) { enableInstancing = true };
            material.SetColor("_BaseColor", ToColor(description.baseColor).gamma);
            material.SetFloat("_Metallic", description.metallic);
            material.SetFloat("_Smoothness", description.smoothness);
            SetTexture(context, material, description.baseMap, "_BaseMap", null);
            SetTexture(context, material, description.normalMap, "_BumpMap", "_NORMALMAP");
            if (SetTexture(context, material, description.maskMap, "_MetallicGlossMap", "_METALLICSPECGLOSSMAP"))
            {
                SetTexture(context, material, description.maskMap, "_OcclusionMap", "_OCCLUSIONMAP");
                material.SetFloat("_Smoothness", 1f); // The mask alpha holds the value.
            }

            var emission = ToColor(description.emission);
            if (emission.maxColorComponent > 0f)
            {
                material.EnableKeyword("_EMISSION");
#if UNITY_6000_7_OR_NEWER
                // Since 6.7 a surface only glows on screen with its own flag.
                material.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmission
                    | MaterialGlobalIlluminationFlags.RealtimeDirectEmission;
#else
                material.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmissive;
#endif
                material.SetColor("_EmissionColor", emission.gamma);
                SetTexture(context, material, description.emissionMap, "_EmissionMap", null);
            }

            if (description.opacity < 1f) MakeTransparent(material, description.opacity);

            context.AddObjectToAsset("material", material);
            context.SetMainObject(material);
        }

        static void MakeTransparent(Material material, float opacity)
        {
            var color = material.GetColor("_BaseColor");
            color.a = opacity;
            material.SetColor("_BaseColor", color);
            material.SetFloat("_Surface", 1f);
            material.SetFloat("_Blend", 0f);
            material.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            material.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            material.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
            material.SetFloat("_DstBlendAlpha", (float)BlendMode.OneMinusSrcAlpha);
            material.SetFloat("_ZWrite", 0f);
            material.SetFloat("_BlendModePreserveSpecular", 0f);
            material.SetOverrideTag("RenderType", "Transparent");
            material.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            material.renderQueue = (int)RenderQueue.Transparent;
            material.SetShaderPassEnabled("DepthOnly", false);
            material.SetShaderPassEnabled("ShadowCaster", false); // Sunlight passes through glass.
        }

        static bool SetTexture(AssetImportContext context, Material material, string name, string property, string keyword)
        {
            if (string.IsNullOrEmpty(name)) return false;
            var texture = Load<Texture2D>(context, TexturePath(name));
            if (texture == null) return false;
            material.SetTexture(property, texture);
            if (keyword != null) material.EnableKeyword(keyword);
            return true;
        }

        static T Load<T>(AssetImportContext context, string path) where T : UnityEngine.Object
        {
            context.DependsOnArtifact(path);
            var asset = AssetDatabase.LoadAssetAtPath<T>(path);
            if (asset == null) context.LogImportError($"{context.assetPath}: could not load {path}");
            return asset;
        }

        static Color ToColor(float[] rgb) => new(rgb[0], rgb[1], rgb[2], 1f);
    }
}
