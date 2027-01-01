using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using PackageInfo = UnityEditor.PackageManager.PackageInfo;

namespace NihongoDays.Tooling.Tests
{
    public sealed class ProjectSetupTests
    {
        const string MToonPath = "Packages/com.vrmc.vrm/MToon10/Shaders/vrmc_materials_mtoon_urp.shader";

        [Test]
        public void ActiveRenderPipelineIsUrp()
        {
            Assert.That(GraphicsSettings.currentRenderPipeline, Is.Not.Null);
            Assert.That(GraphicsSettings.currentRenderPipeline.GetType().Name, Is.EqualTo("UniversalRenderPipelineAsset"));
        }

        [Test]
        public void ColorSpaceIsLinear() =>
            Assert.That(PlayerSettings.colorSpace, Is.EqualTo(ColorSpace.Linear));

        [TestCase("com.vrmc.gltf")]
        [TestCase("com.vrmc.vrm")]
        public void UniVrmPackageIsPinned(string package)
        {
            var info = PackageInfo.FindForPackageName(package);
            Assert.That(info, Is.Not.Null);
            Assert.That(info.version, Is.EqualTo("0.131.5"));
        }

        // Without this feature URP skips the outlines of every character.
        [Test]
        public void RendererDrawsToonOutlines()
        {
            var parts = AssetDatabase.LoadAllAssetsAtPath("Assets/Settings/PC_Renderer.asset");
            Assert.That(parts, Has.Some.Matches<Object>(p => p != null && p.GetType().Name == "MToonOutlineRenderFeature"));
        }

        [Test]
        public void UrpMToonShaderCompiles()
        {
            var shader = AssetDatabase.LoadAssetAtPath<Shader>(MToonPath);
            Assert.That(shader, Is.Not.Null);
            Assert.That(ShaderUtil.ShaderHasError(shader), Is.False);
            Assert.That(shader.isSupported, Is.True);
        }
    }
}
