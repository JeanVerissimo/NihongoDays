using System;
using System.Collections.Generic;
using System.Linq;
using Unity.Collections;
using UnityEditor;
using UnityEngine;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>
    /// Merges placed wall, floor and ceiling modules for light baking. Separate modules
    /// get separate lightmap patches, and the joints between them show up as lines.
    /// </summary>
    public static class RoomShell
    {
        const float Tolerance = 0.001f;
        const float ChartGap = 0.1f; // Meters between lightmap patches.

        sealed class Part
        {
            public readonly List<Vector3> Vertices = new();
            public readonly List<Vector3> Normals = new();
            public readonly List<Vector2> Uv0 = new();
            public readonly Dictionary<Material, List<int>> Triangles = new();

            public void Add(Material material, Vector3[] points, Vector3[] normals, Vector2[] uv)
            {
                if (!Triangles.TryGetValue(material, out var list)) Triangles[material] = list = new List<int>();
                for (var i = 0; i < 3; i++) list.Add(Vertices.Count + i);
                Vertices.AddRange(points);
                Normals.AddRange(normals);
                Uv0.AddRange(uv);
            }
        }

        /// <summary>
        /// Creates three objects: the surfaces seen from the room (lightmapped), the trim
        /// (lit by probes) and the hidden backs, which only block light.
        /// The modules keep their colliders, and their renderers are switched off.
        /// </summary>
        public static GameObject Merge(IReadOnlyCollection<GameObject> modules, string meshFolder, string name)
        {
            var parts = new Dictionary<string, Part> { ["Surface"] = new(), ["Trim"] = new(), ["Back"] = new() };
            foreach (var renderer in modules.SelectMany(m => m.GetComponentsInChildren<MeshRenderer>()))
            {
                Collect(renderer, parts);
                renderer.enabled = false;
                GameObjectUtility.SetStaticEditorFlags(renderer.gameObject, 0);
            }

            var root = new GameObject(name);
            foreach (var (label, part) in parts)
            {
                if (part.Vertices.Count == 0) continue;
                var mesh = new Mesh { name = $"{name}_{label}" };
                mesh.SetVertices(part.Vertices);
                mesh.SetNormals(part.Normals);
                mesh.SetUVs(0, part.Uv0);
                if (label == "Surface") mesh.SetUVs(1, PlaneCharts(part));
                mesh.subMeshCount = part.Triangles.Count;
                var slot = 0;
                foreach (var triangles in part.Triangles.Values) mesh.SetTriangles(triangles, slot++);
                mesh.RecalculateTangents();
                AssetDatabase.CreateAsset(mesh, $"{meshFolder}/{mesh.name}.asset");

                var child = new GameObject(mesh.name, typeof(MeshFilter), typeof(MeshRenderer));
                child.transform.SetParent(root.transform);
                child.GetComponent<MeshFilter>().sharedMesh = mesh;
                var renderer = child.GetComponent<MeshRenderer>();
                renderer.sharedMaterials = part.Triangles.Keys.ToArray();
                GameObjectUtility.SetStaticEditorFlags(child, StaticEditorFlags.ContributeGI);
                renderer.receiveGI = label == "Surface" ? ReceiveGI.Lightmaps : ReceiveGI.LightProbes;
            }
            return root;
        }

        static void Collect(MeshRenderer renderer, IReadOnlyDictionary<string, Part> parts)
        {
            var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
            var matrix = renderer.transform.localToWorldMatrix;
            var thin = ThinAxis(mesh.bounds.size);
            using var array = MeshUtility.AcquireReadOnlyMeshData(mesh);
            var data = array[0];
            using var vertices = new NativeArray<Vector3>(data.vertexCount, Allocator.Temp);
            using var normals = new NativeArray<Vector3>(data.vertexCount, Allocator.Temp);
            using var uv = new NativeArray<Vector2>(data.vertexCount, Allocator.Temp);
            data.GetVertices(vertices);
            data.GetNormals(normals);
            data.GetUVs(0, uv);
            for (var slot = 0; slot < data.subMeshCount; slot++)
            {
                var material = renderer.sharedMaterials[slot];
                using var indices = new NativeArray<int>(data.GetSubMesh(slot).indexCount, Allocator.Temp);
                data.GetIndices(indices, slot);
                for (var i = 0; i < indices.Length; i += 3)
                {
                    var corner = new[] { indices[i], indices[i + 1], indices[i + 2] };
                    // The room side of every module lies in the plane through its pivot.
                    var facesRoom = thin >= 0 && corner.All(c =>
                        Mathf.Abs(vertices[c][thin]) < Tolerance && Mathf.Abs(normals[c][thin]) > 0.99f);
                    var label = material.name.StartsWith("M_Trim", StringComparison.Ordinal) ? "Trim"
                        : facesRoom ? "Surface" : "Back";
                    parts[label].Add(material,
                        corner.Select(c => matrix.MultiplyPoint3x4(vertices[c])).ToArray(),
                        corner.Select(c => matrix.MultiplyVector(normals[c]).normalized).ToArray(),
                        corner.Select(c => uv[c]).ToArray());
                }
            }
        }

        /// <summary>The thickness axis of a wall or slab, or -1 for a post with no room side.</summary>
        static int ThinAxis(Vector3 size)
        {
            var axis = size.x < size.y ? (size.x < size.z ? 0 : 2) : (size.y < size.z ? 1 : 2);
            var others = Enumerable.Range(0, 3).Where(i => i != axis).Min(i => size[i]);
            return others > size[axis] * 2f ? axis : -1;
        }

        /// <summary>One lightmap patch per flat surface, however many modules it is made of.</summary>
        static List<Vector2> PlaneCharts(Part part)
        {
            var flat = new Vector2[part.Vertices.Count];
            var charts = new Dictionary<(Vector3Int, int), List<int>>();
            for (var i = 0; i < flat.Length; i++)
            {
                var normal = part.Normals[i];
                var side = Mathf.Abs(normal.y) > 0.7f ? Vector3.right : Vector3.Cross(Vector3.up, normal).normalized;
                flat[i] = new Vector2(Vector3.Dot(part.Vertices[i], side),
                    Vector3.Dot(part.Vertices[i], Vector3.Cross(normal, side)));
                var key = (Vector3Int.RoundToInt(normal * 100f),
                    Mathf.RoundToInt(Vector3.Dot(part.Vertices[i], normal) * 100f));
                if (!charts.TryGetValue(key, out var members)) charts[key] = members = new List<int>();
                members.Add(i);
            }

            var boxes = charts.Values.Select(members =>
            {
                var low = members.Select(i => flat[i]).Aggregate(Vector2.Min);
                return (members, low, size: members.Select(i => flat[i]).Aggregate(Vector2.Max) - low);
            }).OrderByDescending(box => box.size.y).ToList();

            // Fill rows from tall to short, in a sheet that is roughly square.
            var width = Mathf.Max(boxes.Max(b => b.size.x), Mathf.Sqrt(boxes.Sum(b => b.size.x * b.size.y)) * 1.1f) + 2 * ChartGap;
            var cursor = new Vector2(ChartGap, ChartGap);
            var rowHeight = 0f;
            foreach (var (members, low, size) in boxes)
            {
                if (cursor.x + size.x + ChartGap > width + Tolerance)
                {
                    cursor = new Vector2(ChartGap, cursor.y + rowHeight + ChartGap);
                    rowHeight = 0f;
                }
                foreach (var i in members) flat[i] += cursor - low;
                cursor.x += size.x + ChartGap;
                rowHeight = Mathf.Max(rowHeight, size.y);
            }
            var scale = 1f / Mathf.Max(width, cursor.y + rowHeight + ChartGap);
            return flat.Select(p => p * scale).ToList();
        }
    }
}
