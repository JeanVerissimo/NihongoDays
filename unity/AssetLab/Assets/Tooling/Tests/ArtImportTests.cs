using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace NihongoDays.Tooling.Tests
{
    /// <summary>Rules that every exported model must meet.</summary>
    public sealed class ArtImportTests
    {
        static IEnumerable<TestCaseData> Models()
        {
            var paths = AssetDatabase.FindAssets("t:Model", new[] { "Assets/Art" })
                .Select(AssetDatabase.GUIDToAssetPath)
                .Where(path => path.EndsWith(".fbx"))
                .ToList();
            if (paths.Count == 0) yield return new TestCaseData("none").Ignore("Binary art is not in Git.");
            foreach (var path in paths) yield return new TestCaseData(path);
        }

        [TestCaseSource(nameof(Models))]
        public void TransformsAreClean(string path)
        {
            foreach (var part in Load(path).GetComponentsInChildren<Transform>())
            {
                Assert.That(Vector3.Distance(part.localScale, Vector3.one), Is.LessThan(1e-4f), part.name);
                Assert.That(Quaternion.Angle(part.localRotation, Quaternion.identity), Is.LessThan(0.01f), part.name);
            }
        }

        [TestCaseSource(nameof(Models))]
        public void RenderersUseSharedMaterialsAndLightmapUvs(string path)
        {
            foreach (var renderer in Load(path).GetComponentsInChildren<MeshRenderer>())
            {
                Assert.That(renderer.name, Does.StartWith("SM_"));
                foreach (var material in renderer.sharedMaterials)
                {
                    Assert.That(AssetDatabase.GetAssetPath(material), Does.EndWith(".ndmat"), renderer.name);
                    Assert.That(material.shader.name, Is.EqualTo("Universal Render Pipeline/Lit"));
                }
                var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
                Assert.That(mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord1), mesh.name);
            }
        }

        internal static GameObject Load(string path) => AssetDatabase.LoadAssetAtPath<GameObject>(path);
    }

    /// <summary>
    /// Compares the imported test object with the values in build_pipeline_test.py.
    /// A Blender position (x, y, z) must arrive in Unity as (-x, z, -y).
    /// </summary>
    public sealed class PipelineTestObjectTests
    {
        const float Tolerance = 0.001f;

        GameObject _model;

        [OneTimeSetUp]
        public void LoadModel()
        {
            _model = ArtImportTests.Load("Assets/Art/Library/Test/SM_PipelineTest.fbx");
            if (_model == null) Assert.Ignore("Binary art is not in Git. Build and export the test object first.");
        }

        static void AreClose(Vector3 actual, Vector3 expected) =>
            Assert.That(Vector3.Distance(actual, expected), Is.LessThan(Tolerance), $"{actual:F4} instead of {expected:F4}");

        Mesh MeshOf(string part) => _model.transform.Find(part).GetComponent<MeshFilter>().sharedMesh;

        [Test]
        public void BodyHasTheRightSizeAndPivot()
        {
            var bounds = MeshOf("SM_PipelineTest_LOD0").bounds;
            AreClose(bounds.size, new Vector3(0.9f, 0.8f, 0.6f));
            AreClose(bounds.center, new Vector3(0f, 0.4f, 0f));
            AreClose(_model.transform.Find("SM_PipelineTest_LOD0").localPosition, Vector3.zero);
        }

        [Test]
        public void MarkerFacesForwardAndKeepsItsPivot()
        {
            AreClose(_model.transform.Find("SM_PipelineTest_Marker_LOD0").localPosition, new Vector3(-0.3f, 0.4f, 0.3f));
            var bounds = MeshOf("SM_PipelineTest_Marker_LOD0").bounds;
            AreClose(bounds.center, new Vector3(0f, 0f, 0.05f));
            AreClose(bounds.size, new Vector3(0.2f, 0.1f, 0.1f));
        }

        [Test]
        public void CollidersReplaceTheirMeshes()
        {
            var box = _model.GetComponentInChildren<BoxCollider>();
            AreClose(box.transform.localPosition + box.center, new Vector3(0f, 0.25f, 0f));
            AreClose(box.size, new Vector3(0.9f, 0.5f, 0.6f));

            var convex = _model.GetComponentInChildren<MeshCollider>();
            Assert.That(convex.convex, Is.True);
            AreClose(convex.transform.localPosition + convex.sharedMesh.bounds.center, new Vector3(0.3f, 0.65f, 0f));
            Assert.That(box.GetComponent<MeshRenderer>() == null && convex.GetComponent<MeshRenderer>() == null);
        }

        [Test]
        public void PhysicsHitsTheCollidersFromTheFront()
        {
            var instance = Object.Instantiate(_model, new Vector3(100f, 0f, 0f), Quaternion.identity);
            try
            {
                Physics.SyncTransforms();
                // Unity front is +Z, so this ray travels toward -Z and meets the body at z = 0.3.
                var hit = Physics.Raycast(new Vector3(100f, 0.25f, 5f), Vector3.back, out var info, 10f);
                Assert.That(hit, Is.True);
                AreClose(info.point, new Vector3(100f, 0.25f, 0.3f));
            }
            finally
            {
                Object.DestroyImmediate(instance);
            }
        }

        [Test]
        public void LodGroupHoldsBodyAndMarkerAtBothLevels()
        {
            var lods = _model.GetComponent<LODGroup>().GetLODs();
            Assert.That(lods.Select(l => l.renderers.Length), Is.EqualTo(new[] { 2, 2 }));
        }

        [Test]
        public void TexturedMaterialHasEveryMap()
        {
            var material = _model.transform.Find("SM_PipelineTest_LOD0").GetComponent<MeshRenderer>().sharedMaterial;
            Assert.That(material.GetTexture("_BaseMap").name, Is.EqualTo("T_PipelineTest_BaseColor"));
            Assert.That(material.GetTexture("_BumpMap").name, Is.EqualTo("T_PipelineTest_Normal"));
            Assert.That(material.GetTexture("_MetallicGlossMap").name, Is.EqualTo("T_PipelineTest_Mask"));
            Assert.That(material.IsKeywordEnabled("_NORMALMAP") && material.IsKeywordEnabled("_METALLICSPECGLOSSMAP"));
        }

        [Test]
        public void RedMaterialKeepsItsColor()
        {
            var material = _model.transform.Find("SM_PipelineTest_Marker_LOD0").GetComponent<MeshRenderer>().sharedMaterial;
            var color = material.GetColor("_BaseColor").linear;
            Assert.That(color.r, Is.EqualTo(0.8f).Within(0.005f));
            Assert.That(color.g, Is.EqualTo(0.05f).Within(0.005f));
            Assert.That(material.GetFloat("_Smoothness"), Is.EqualTo(0.7f).Within(0.001f));
        }

        [TestCase("T_PipelineTest_BaseColor", TextureImporterType.Default, true)]
        [TestCase("T_PipelineTest_Mask", TextureImporterType.Default, false)]
        [TestCase("T_PipelineTest_Normal", TextureImporterType.NormalMap, false)]
        public void TexturesUseTheRightColorSpace(string name, TextureImporterType type, bool srgb)
        {
            var importer = (TextureImporter)AssetImporter.GetAtPath($"Assets/Art/Textures/{name}.png");
            Assert.That(importer.textureType, Is.EqualTo(type));
            Assert.That(importer.sRGBTexture, Is.EqualTo(srgb));
        }
    }
}
