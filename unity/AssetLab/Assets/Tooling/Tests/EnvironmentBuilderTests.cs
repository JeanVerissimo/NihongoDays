using System;
using System.IO;
using System.Linq;
using NihongoDays.Tooling.Editor;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace NihongoDays.Tooling.Tests
{
    /// <summary>
    /// Rebuilds the test room and compares it with the numbers in build_environment_test.py.
    /// A Blender position (x, y, z) must arrive in Unity as (-x, z, -y).
    /// </summary>
    public sealed class EnvironmentBuilderTests
    {
        const string LayoutPath = "Assets/Art/Environments/HomePipelineTest/home_pipeline_test.layout.json";
        const string Folder = "Assets/_EnvironmentTest";

        EnvironmentLayout _layout;
        GameObject _room;

        [OneTimeSetUp]
        public void BuildRoom()
        {
            _layout = EnvironmentLayout.Load(LayoutPath);
            if (_layout.Problems().Count > 0) Assert.Ignore("Binary art is not in Git. Build and export the assets first.");
            AssetDatabase.CreateFolder("Assets", "_EnvironmentTest");
            _room = EnvironmentBuilder.Assemble(_layout, Folder);
        }

        [OneTimeTearDown]
        public void DeleteRoom()
        {
            if (_room != null) Object.DestroyImmediate(_room);
            AssetDatabase.DeleteAsset(Folder);
        }

        Transform Find(string path)
        {
            var found = _room.transform.Find(path);
            Assert.That(found, Is.Not.Null, path);
            return found;
        }

        static void AreClose(Vector3 actual, Vector3 expected) =>
            Assert.That(Vector3.Distance(actual, expected), Is.LessThan(0.001f), $"{actual:F4} instead of {expected:F4}");

        [Test]
        public void AssetsStandWhereBlenderPutThem()
        {
            var chair = Find("Assets/ChairStudy_01");
            AreClose(chair.position, new Vector3(-0.95f, 0f, -1.60f));
            Assert.That(Quaternion.Angle(chair.rotation, Quaternion.Euler(0f, 70f, 0f)), Is.LessThan(0.1f));
            // The lamp is placed relative to the desk, which is turned by 90 degrees.
            AreClose(Find("Assets/LampDesk_01").position, new Vector3(-(0.325f - 0.08f), 0.72f, -(1.72f - 0.46f)));
        }

        [Test]
        public void AnchorsFaceTheirSubjectAndKnowTheirTarget()
        {
            var camera = Find("Anchors/ANC_CAM_Entrance_01");
            AreClose(camera.position, new Vector3(-1.45f, 1.55f, -0.30f));
            var subject = new Vector3(-0.35f, 0.85f, -1.95f);
            Assert.That(Vector3.Angle(camera.forward, subject - camera.position), Is.LessThan(0.1f));
            Assert.That(Vector3.Dot(camera.up, Vector3.up), Is.GreaterThan(0.5f));

            var lamp = Find("Anchors/ANC_INT_Lamp_01").GetComponent<EnvironmentAnchor>();
            Assert.That(lamp.type, Is.EqualTo(AnchorType.INT));
            Assert.That(lamp.target, Is.EqualTo(Find("Assets/LampDesk_01")));
            Assert.That(lamp.id, Is.EqualTo("nd.env.home.pipeline_test/ANC_INT_Lamp_01"));
        }

        [Test]
        public void MovingPartsKeepTheirPose()
        {
            // Ten past seven: seen from the room, which is toward Unity's +Z here, the hands turn clockwise.
            var clock = Find("Assets/ClockWall_01");
            var right = Vector3.Cross(clock.forward, Vector3.up); // The viewer's right
            foreach (var (part, degrees) in new[] { ("HandHour", 215f), ("HandMinute", 60f) })
            {
                var hand = clock.Find($"SM_ClockWall_{part}_LOD0");
                var expected = right * Mathf.Sin(degrees * Mathf.Deg2Rad) + Vector3.up * Mathf.Cos(degrees * Mathf.Deg2Rad);
                Assert.That(Vector3.Angle(hand.up, expected), Is.LessThan(0.1f), part);
            }
        }

        [Test]
        public void LampLightBelongsToTheLampAndShinesDown()
        {
            var light = Find("Assets/LampDesk_01/LampLight").GetComponent<Light>();
            Assert.That(light.type, Is.EqualTo(LightType.Spot));
            Assert.That(Vector3.Dot(light.transform.forward, Vector3.down), Is.GreaterThan(0.9f));
            Assert.That(light.transform.position.y, Is.EqualTo(0.72f + 0.36f).Within(0.001f));
        }

        [Test]
        public void CharacterExposureDimsColorsAndCanBeUndone()
        {
            var body = GameObject.CreatePrimitive(PrimitiveType.Cube);
            var material = new Material(Shader.Find("VRM10/Universal Render Pipeline/MToon10")) { color = Color.white };
            try
            {
                var item = body.GetComponent<MeshRenderer>();
                item.sharedMaterial = material;
                var block = new MaterialPropertyBlock();
                var exposure = body.AddComponent<CharacterExposure>();
                exposure.Apply(0.5f);
                item.GetPropertyBlock(block, 0);
                Assert.That(block.GetColor("_Color").linear.r, Is.EqualTo(0.5f).Within(0.01f));
                Assert.That(material.color, Is.EqualTo(Color.white), "the material itself stays the same");
                exposure.Apply(1f);
                item.GetPropertyBlock(block, 0);
                Assert.That(block.GetColor("_Color").linear.r, Is.EqualTo(1f).Within(0.01f));
            }
            finally
            {
                Object.DestroyImmediate(body);
                Object.DestroyImmediate(material);
            }
        }

        [Test]
        public void MeshesAreSharedWithTheLibrary()
        {
            foreach (var filter in Find("Assets").GetComponentsInChildren<MeshFilter>())
                Assert.That(AssetDatabase.GetAssetPath(filter.sharedMesh), Does.StartWith("Assets/Art/Library/"), filter.name);
            var pencils = new[] { "Pencil_01", "Pencil_02" }
                .Select(n => Find($"Assets/{n}").GetComponentInChildren<MeshFilter>().sharedMesh).Distinct();
            Assert.That(pencils.Count(), Is.EqualTo(1));
        }

        [Test]
        public void OnlyTheShellIsMerged()
        {
            foreach (var entry in _layout.assets)
            {
                var renderers = Find($"Assets/{entry.name}").GetComponentsInChildren<MeshRenderer>();
                Assert.That(renderers.All(r => r.enabled == (entry.light != "shell")), entry.name);
            }
            Find("HomePipelineTest_Shell/HomePipelineTest_Shell_Surface");
        }

        [Test]
        public void UnbakedAssetsStayOutOfTheLightBake()
        {
            var layout = JsonUtility.FromJson<EnvironmentLayout>(File.ReadAllText(LayoutPath));
            layout.assets = layout.assets.Where(a => a.name.StartsWith("Pencil_", StringComparison.Ordinal)).ToArray();
            layout.assets[0].light = "unbaked";
            layout.anchors = Array.Empty<EnvironmentLayout.Anchor>();
            layout.lights = Array.Empty<EnvironmentLayout.Spotlight>();
            var room = EnvironmentBuilder.Assemble(layout, Folder);
            try
            {
                var flags = layout.assets.Select(a => GameObjectUtility.GetStaticEditorFlags(
                    room.transform.Find($"Assets/{a.name}").GetComponentInChildren<MeshRenderer>().gameObject)).ToArray();
                Assert.That(flags, Is.EqualTo(new[] { (StaticEditorFlags)0, StaticEditorFlags.ContributeGI }));
            }
            finally
            {
                Object.DestroyImmediate(room);
            }
        }

        [Test]
        public void BlockedAndUnreachableSpotsAreReported()
        {
            // The chair leaves less than 0.8 m to the wall, so the far end of this small room is out of reach.
            const string unreachable = " cannot be reached through a walkway of 0.8 m";
            Assert.That(EnvironmentReport.Measure(_room).warnings,
                Is.EquivalentTo(new[] { "ANC_INT_Bag_01" + unreachable, "ANC_INT_Desk_01" + unreachable }));
            var spot = Find("Anchors/ANC_CHR_Student_01");
            var before = spot.position;
            spot.position = Find("Assets/DeskStudy_01").position;
            try
            {
                Assert.That(EnvironmentReport.Measure(_room).warnings, Has.Some.StartsWith("ANC_CHR_Student_01 is blocked by"));
            }
            finally
            {
                spot.position = before;
            }
        }

        static EnvironmentLayout WithId(string id)
        {
            var layout = JsonUtility.FromJson<EnvironmentLayout>(File.ReadAllText(LayoutPath));
            layout.id = id;
            return layout;
        }

        [Test]
        public void OnlyTheCourtyardHasItsOwnOutdoorLight()
        {
            Assert.That(EnvironmentBuilder.LoadPreset(WithId("nd.env.school.courtyard")).name, Is.EqualTo("school_courtyard"));
            Assert.That(EnvironmentBuilder.LoadPreset(WithId("nd.env.school.courtyard")).outdoor, Is.True);
            foreach (var (id, preset) in new[] { ("nd.env.school.classroom", "school"), ("nd.env.home.bedroom", "home") })
            {
                Assert.That(EnvironmentBuilder.LoadPreset(WithId(id)).name, Is.EqualTo(preset));
                Assert.That(EnvironmentBuilder.LoadPreset(WithId(id)).outdoor, Is.False);
            }
        }

        [TestCase("nd.env.home.bedroom", 2)]
        [TestCase("nd.env.school.courtyard", 0)]
        public void OnlyRoomsGetInvisiblePanels(string id, int panels)
        {
            var layout = WithId(id);
            var preset = EnvironmentBuilder.LoadPreset(layout);
            var lighting = EnvironmentBuilder.AddLight(layout, preset);
            try
            {
                var lights = lighting.GetComponentsInChildren<Light>();
                Assert.That(lights.Count(l => l.type == LightType.Rectangle), Is.EqualTo(panels));
                Assert.That(lights.Single(l => l.type == LightType.Directional).lightmapBakeType, Is.EqualTo(LightmapBakeType.Mixed));
                var heights = lighting.GetComponentInChildren<LightProbeGroup>().probePositions.Select(p => p.y).Distinct().OrderBy(y => y).ToArray();
                Assert.That(heights[1] - heights[0], Is.LessThanOrEqualTo(preset.probeSpacing + 0.001f));
            }
            finally
            {
                Object.DestroyImmediate(lighting);
            }
        }

        [Test]
        public void MissingModelsStopTheBuildAndAreNamed()
        {
            var broken = JsonUtility.FromJson<EnvironmentLayout>(File.ReadAllText(LayoutPath));
            broken.assets[0].model = "Assets/Art/Library/Gone.fbx";
            broken.assets[1].model = "Assets/Art/Library/Lost.fbx";
            var error = Assert.Throws<InvalidOperationException>(() => EnvironmentBuilder.Assemble(broken, Folder));
            Assert.That(error.Message, Does.Contain(broken.assets[0].id).And.Contain(broken.assets[1].id));
        }
    }
}
