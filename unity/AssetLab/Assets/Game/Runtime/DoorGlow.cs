using System.Linq;
using NihongoDays.Tooling;
using UnityEngine;
using UnityEngine.Rendering;

namespace NihongoDays.Game
{
    /// <summary>A frame of light around a door that can be used.</summary>
    static class DoorGlow
    {
        const float Gap = 0.015f;
        /// <summary>Distance from the edge of the door and strength, from the outside to the inside.</summary>
        static readonly (float distance, float strength)[] Rings = { (0.09f, 0f), (0.02f, 1f), (-0.015f, 1f), (-0.07f, 0f) };
        static Material material;

        /// <summary>Returns the middle of the upper edge of the door.</summary>
        public static Vector3 Add(EnvironmentAnchor door)
        {
            Transform spot = door.transform;
            var middle = spot.position + spot.forward * 0.5f;
            float width = 0.9f, height = 2f, depth = 0.45f; // For a position without a door model.
            var parts = door.target != null ? door.target.GetComponentsInChildren<Renderer>() : new Renderer[0];
            if (parts.Length > 0)
            {
                var box = parts.Select(p => p.bounds).Aggregate((a, b) => { a.Encapsulate(b); return a; });
                middle = box.center;
                width = Size(box.size, spot.right);
                height = box.max.y;
                depth = Vector3.Dot(box.center - spot.position, spot.forward) - Size(box.size, spot.forward) * 0.5f;
            }

            var side = Vector3.Dot(middle - spot.position, spot.right);
            var origin = spot.position + spot.right * side + spot.forward * (depth - Gap);
            origin.y = 0f;
            var frame = new GameObject("DoorGlow", typeof(MeshFilter), typeof(MeshRenderer));
            frame.transform.SetPositionAndRotation(origin, spot.rotation);
            frame.transform.SetParent(spot, true);
            frame.GetComponent<MeshFilter>().sharedMesh = Frame(width, height);
            if (material == null) material = new Material(Resources.Load<Shader>("DoorGlow"));
            var view = frame.GetComponent<MeshRenderer>();
            view.sharedMaterial = material;
            view.shadowCastingMode = ShadowCastingMode.Off;
            return origin + Vector3.up * height;
        }

        static float Size(Vector3 size, Vector3 axis) => Mathf.Abs(size.x * axis.x) + Mathf.Abs(size.y * axis.y) + Mathf.Abs(size.z * axis.z);

        /// <summary>Two sides and the top, bright in the middle of the band and soft at its edges.</summary>
        static Mesh Frame(float width, float height)
        {
            var corners = new Vector3[Rings.Length * 4];
            var colors = new Color[Rings.Length * 4];
            for (var ring = 0; ring < Rings.Length; ring++)
            {
                var (grow, strength) = Rings[ring];
                var x = width * 0.5f + grow;
                corners[ring * 4] = new Vector3(-x, 0f, 0f);
                corners[ring * 4 + 1] = new Vector3(-x, height + grow, 0f);
                corners[ring * 4 + 2] = new Vector3(x, height + grow, 0f);
                corners[ring * 4 + 3] = new Vector3(x, 0f, 0f);
                for (var i = 0; i < 4; i++) colors[ring * 4 + i] = new Color(1f, 1f, 1f, strength);
            }
            var faces = new int[(Rings.Length - 1) * 18];
            var at = 0;
            for (var ring = 0; ring < Rings.Length - 1; ring++)
                for (var i = 0; i < 3; i++)
                {
                    var a = ring * 4 + i;
                    foreach (var corner in new[] { a, a + 1, a + 4, a + 1, a + 5, a + 4 }) faces[at++] = corner;
                }
            return new Mesh { vertices = corners, colors = colors, triangles = faces };
        }
    }
}
