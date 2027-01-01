using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Experimental.Rendering;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>
    /// Measures a rebuilt environment and takes a picture from every camera anchor.
    /// Writes to renders/[id] in the repository, where tools/validate/environment.py reads it.
    /// </summary>
    [Serializable]
    public sealed class EnvironmentReport
    {
        [Serializable]
        public sealed class Part
        {
            public string name;
            public float[] corners;
        }

        public string id;
        public bool baked;
        public int triangles, draw_calls, lightmaps;
        public float texture_mb;
        public List<string> warnings;
        public List<Part> parts;

        public static void Write(EnvironmentLayout layout, GameObject root, Camera camera, bool baked)
        {
            var folder = Path.GetFullPath(Path.Combine(Application.dataPath, "../../../renders", layout.id));
            Directory.CreateDirectory(folder);
            foreach (var anchor in root.GetComponentsInChildren<EnvironmentAnchor>().Where(a => a.type == AnchorType.CAM))
                TakePicture(camera, anchor.transform, Path.Combine(folder, $"{anchor.name}_unity.png"));
            var report = Measure(root);
            report.id = layout.id;
            report.baked = baked;
            File.WriteAllText(Path.Combine(folder, "unity.json"), JsonUtility.ToJson(report));
        }

        /// <summary>
        /// The worst case: everything visible at full detail, without batching or culling. Shadows are not included.
        /// </summary>
        public static EnvironmentReport Measure(GameObject root)
        {
            var visible = root.GetComponentsInChildren<MeshRenderer>()
                .Where(r => r.enabled && (!r.name.Contains("_LOD") || r.name.EndsWith("_LOD0", StringComparison.Ordinal)))
                .ToList();
            var maps = LightmapSettings.lightmaps.SelectMany(m => new[] { m.lightmapColor, m.lightmapDir, m.shadowMask });
            var textures = visible.SelectMany(r => r.sharedMaterials).Distinct()
                .SelectMany(m => m.GetTexturePropertyNames().Select(m.GetTexture))
                .Concat(maps).OfType<Texture2D>().Distinct();
            return new EnvironmentReport
            {
                triangles = visible.Sum(r => Triangles(r.GetComponent<MeshFilter>().sharedMesh)),
                draw_calls = visible.Sum(r => r.sharedMaterials.Length),
                lightmaps = LightmapSettings.lightmaps.Length,
                texture_mb = (float)Math.Round(textures.Sum(t =>
                    (double)GraphicsFormatUtility.ComputeMipChainSize(t.width, t.height, t.graphicsFormat, t.mipmapCount)) / 1e6, 1),
                warnings = BlockedSpots(root).Concat(UnreachableSpots(root)).ToList(),
                parts = root.transform.Find("Assets").GetComponentsInChildren<MeshFilter>()
                    .Where(f => f.name.EndsWith("_LOD0", StringComparison.Ordinal)).Select(f => Corners(root, f)).ToList()
            };
        }

        static int Triangles(Mesh mesh) =>
            Enumerable.Range(0, mesh.subMeshCount).Sum(i => (int)mesh.GetIndexCount(i) / 3);

        /// <summary>Spots where a person of 1.6 m would stand inside something.</summary>
        static List<string> BlockedSpots(GameObject root)
        {
            Physics.SyncTransforms();
            return (from anchor in root.GetComponentsInChildren<EnvironmentAnchor>()
                where anchor.type is AnchorType.CHR or AnchorType.DLG or AnchorType.EXT
                let foot = anchor.transform.position
                let hit = Physics.OverlapCapsule(foot + Vector3.up * 0.25f, foot + Vector3.up * 1.4f, 0.2f).FirstOrDefault()
                where hit != null
                select $"{anchor.name} is blocked by {hit.name}").ToList();
        }

        /// <summary>
        /// Walks from the exits with a body as wide as the walkway rule (0.8 m) and lists the anchors it cannot get to.
        /// Interactions count as reached from one arm's length away.
        /// </summary>
        static List<string> UnreachableSpots(GameObject root)
        {
            const float cell = 0.05f, radius = 0.39f, stand = 0.3f, arm = 0.9f;
            const int limit = 200_000; // Stops the walk if a wall is missing.
            var anchors = root.GetComponentsInChildren<EnvironmentAnchor>().ToList();
            static Vector2 Flat(Vector3 p) => new(p.x, p.z);

            bool Free(Vector2Int c)
            {
                var foot = new Vector3(c.x * cell, 0f, c.y * cell);
                return !Physics.CheckCapsule(foot + Vector3.up * (radius + 0.05f), foot + Vector3.up * 1.2f, radius);
            }

            var reached = new HashSet<Vector2Int>();
            var open = new Queue<Vector2Int>();
            void Visit(Vector2Int c)
            {
                if (reached.Count < limit && !reached.Contains(c) && Free(c))
                {
                    reached.Add(c);
                    open.Enqueue(c);
                }
            }

            var steps = Mathf.RoundToInt(stand / cell);
            foreach (var exit in anchors.Where(a => a.type == AnchorType.EXT))
            {
                var start = Vector2Int.RoundToInt(Flat(exit.transform.position) / cell);
                for (var x = -steps; x <= steps; x++)
                for (var z = -steps; z <= steps; z++)
                    Visit(start + new Vector2Int(x, z));
            }
            while (open.Count > 0)
            {
                var c = open.Dequeue();
                foreach (var side in new[] { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right }) Visit(c + side);
            }
            return anchors.Where(a => a.type is not AnchorType.CAM)
                .Where(a => !reached.Any(c => Vector2.Distance((Vector2)c * cell, Flat(a.transform.position))
                                              <= (a.type == AnchorType.INT ? arm : stand)))
                .Select(a => $"{a.name} cannot be reached through a walkway of 0.8 m").ToList();
        }

        static Part Corners(GameObject root, MeshFilter filter)
        {
            var item = filter.transform;
            while (item.parent.name != "Assets" || item.parent.parent != root.transform) item = item.parent;
            var bounds = filter.sharedMesh.bounds;
            var corners = new List<float>();
            foreach (var x in new[] { -1f, 1f })
            foreach (var y in new[] { -1f, 1f })
            foreach (var z in new[] { -1f, 1f })
            {
                var point = filter.transform.TransformPoint(bounds.center + Vector3.Scale(bounds.extents, new Vector3(x, y, z)));
                corners.AddRange(new[] { point.x, point.y, point.z });
            }
            return new Part { name = $"{item.name}/{filter.name}", corners = corners.ToArray() };
        }

        static void TakePicture(Camera camera, Transform spot, string path)
        {
            const int width = 1600, height = 900;
            camera.transform.SetPositionAndRotation(spot.position, spot.rotation);
            var target = new RenderTexture(width, height, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            var picture = new Texture2D(width, height, TextureFormat.RGB24, false);
            camera.targetTexture = target;
            for (var i = 0; i < 3; i++) camera.Render(); // The first frames may miss shadows.
            RenderTexture.active = target;
            picture.ReadPixels(new Rect(0, 0, width, height), 0, 0);
            picture.Apply();
            camera.targetTexture = null;
            RenderTexture.active = null;
            File.WriteAllBytes(path, picture.EncodeToPNG());
            UnityEngine.Object.DestroyImmediate(target);
            UnityEngine.Object.DestroyImmediate(picture);
        }
    }
}
