using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>The layout file that tools/blender/export_environment.py writes. All values use Unity axes.</summary>
    [Serializable]
    public sealed class EnvironmentLayout
    {
        public const int Format = 2;

        [Serializable]
        public sealed class Placed
        {
            public string name, id, model, light;
            public float[] position, rotation, scale;
            public Part[] parts;
        }

        /// <summary>A moving part in another pose than in the model, relative to its asset.</summary>
        [Serializable]
        public sealed class Part
        {
            public string name;
            public float[] position, rotation;
        }

        /// <summary>A spotlight that belongs to a placed asset, such as the bulb of a lamp.</summary>
        [Serializable]
        public sealed class Spotlight
        {
            public string name, target;
            public float[] position, direction, color;
            public float intensity, range, angle;
        }

        [Serializable]
        public sealed class Anchor
        {
            public string name, target;
            public float[] position, rotation;
        }

        public int format;
        public string id, name, unique;
        public float[] size_m, sun;
        public Placed[] assets;
        public Anchor[] anchors;
        public Spotlight[] lights;

        /// <summary>Width, height and depth. The room reaches from the origin toward -X and -Z.</summary>
        public Vector3 Size => new(size_m[0], size_m[2], size_m[1]);

        /// <summary>For example nd.env.home.bedroom has the area "home".</summary>
        public string Area => id.Split('.')[2];

        /// <summary>For example nd.env.home.bedroom has the place "bedroom".</summary>
        public string Place => id.Split('.')[3];

        public static EnvironmentLayout Load(string assetPath)
        {
            var layout = JsonUtility.FromJson<EnvironmentLayout>(File.ReadAllText(assetPath));
            if (layout.format != Format)
                throw new InvalidOperationException($"{assetPath}: layout format {layout.format}, expected {Format}");
            return layout;
        }

        /// <summary>Everything that would leave a hole in the room.</summary>
        public List<string> Problems()
        {
            var problems = new List<string>();
            foreach (var asset in assets)
                if (AssetDatabase.LoadAssetAtPath<GameObject>(asset.model) == null)
                    problems.Add($"{asset.name}: no model for {asset.id} at {asset.model}");
            if (unique != "" && AssetDatabase.LoadAssetAtPath<GameObject>(unique) == null)
                problems.Add($"no model for the room's own geometry at {unique}");
            return problems;
        }

        public static Vector3 Vector(float[] v) => new(v[0], v[1], v[2]);

        public static Quaternion Rotation(float[] q) => new Quaternion(q[0], q[1], q[2], q[3]).normalized;
    }
}
