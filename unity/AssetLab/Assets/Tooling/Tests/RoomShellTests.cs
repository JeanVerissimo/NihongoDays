using System.Linq;
using NihongoDays.Tooling.Editor;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace NihongoDays.Tooling.Tests
{
    public sealed class RoomShellTests
    {
        const string Folder = "Assets/_RoomShellTest";

        [SetUp]
        public void CreateFolder() => AssetDatabase.CreateFolder("Assets", "_RoomShellTest");

        [TearDown]
        public void DeleteFolder() => AssetDatabase.DeleteAsset(Folder);

        /// <summary>A 1 x 2 m wall, 0.1 m thick. The room side is at z = 0 and faces +Z.</summary>
        static GameObject Wall(float x)
        {
            var wall = GameObject.CreatePrimitive(PrimitiveType.Cube);
            var source = wall.GetComponent<MeshFilter>().sharedMesh;
            var mesh = Object.Instantiate(source);
            mesh.vertices = source.vertices.Select(v => new Vector3(v.x + 0.5f, (v.y + 0.5f) * 2f, (v.z - 0.5f) * 0.1f)).ToArray();
            mesh.RecalculateBounds();
            wall.GetComponent<MeshFilter>().sharedMesh = mesh;
            wall.transform.position = new Vector3(x, 0f, 0f);
            return wall;
        }

        [Test]
        public void JoinedWallsShareOneLightmapPatch()
        {
            var walls = new[] { Wall(0f), Wall(1f) };
            var shell = RoomShell.Merge(walls, Folder, "Test");
            try
            {
                var surface = shell.transform.Find("Test_Surface").GetComponent<MeshFilter>().sharedMesh;
                var positions = surface.vertices;
                var uv = surface.uv2;
                Assert.That(surface.triangles.Length, Is.EqualTo(4 * 3), "only the two room sides");
                Assert.That(uv.All(p => p.x > 0f && p.x < 1f && p.y > 0f && p.y < 1f));
                for (var i = 0; i < positions.Length; i++)
                for (var j = 0; j < positions.Length; j++)
                    if (Vector3.Distance(positions[i], positions[j]) < 1e-4f)
                        Assert.That(Vector2.Distance(uv[i], uv[j]), Is.LessThan(1e-4f), $"{positions[i]}");
                var back = shell.transform.Find("Test_Back").GetComponent<MeshFilter>().sharedMesh;
                Assert.That(back.triangles.Length, Is.EqualTo(20 * 3));
                Assert.That(walls.All(w => !w.GetComponent<MeshRenderer>().enabled && w.GetComponent<Collider>().enabled));
            }
            finally
            {
                foreach (var item in walls.Append(shell)) Object.DestroyImmediate(item);
            }
        }

        [Test]
        public void GlassIsTransparentAndLetsSunlightThrough()
        {
            var glass = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/Materials/M_Glass_Clear.ndmat");
            Assert.That(glass.renderQueue, Is.EqualTo((int)RenderQueue.Transparent));
            Assert.That(glass.GetColor("_BaseColor").a, Is.LessThan(0.5f));
            Assert.That(glass.GetShaderPassEnabled("ShadowCaster"), Is.False);
            var trim = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/Materials/M_Trim_White.ndmat");
            Assert.That(trim.renderQueue, Is.LessThan((int)RenderQueue.Transparent));
            Assert.That(trim.GetColor("_BaseColor").a, Is.EqualTo(1f));
        }
    }
}
