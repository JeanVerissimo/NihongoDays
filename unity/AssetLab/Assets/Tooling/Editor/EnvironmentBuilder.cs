using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>
    /// Rebuilds the prefab and the lit scene of an environment from its layout file.
    /// Everything it writes is in the Generated folder next to the layout, so never edit those files by hand.
    /// </summary>
    public static class EnvironmentBuilder
    {
        const string Root = "Assets/Art/Environments";
        const string PresetFolder = "Assets/Settings/Lighting";

        [MenuItem("Nihongo Days/Rebuild All Environments")]
        static void RebuildAll()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            foreach (var path in Directory.GetFiles(Root, "*.layout.json", SearchOption.AllDirectories))
                Rebuild(path.Replace('\\', '/'), true);
        }

        /// <summary>Used by tools/validate/environment.py: -ndLayout path [-ndNoBake].</summary>
        public static void RebuildFromCommandLine()
        {
            var arguments = Environment.GetCommandLineArgs();
            var at = Array.IndexOf(arguments, "-ndLayout");
            if (at < 0) throw new ArgumentException("-ndLayout is missing");
            ShaderUtil.allowAsyncCompilation = false; // Otherwise the first pictures show placeholder colors.
            Rebuild(arguments[at + 1], !arguments.Contains("-ndNoBake"));
        }

        public static void Rebuild(string layoutPath, bool bake)
        {
            var layout = EnvironmentLayout.Load(layoutPath);
            var preset = LoadPreset(layout);
            ThrowIfAny(layout, layout.Problems()); // Before anything is replaced.

            var parent = Path.GetDirectoryName(layoutPath)!.Replace('\\', '/');
            var folder = $"{parent}/Generated";
            if (!AssetDatabase.IsValidFolder(folder)) AssetDatabase.CreateFolder(parent, "Generated");

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var root = Assemble(layout, folder);
            PrefabUtility.SaveAsPrefabAssetAndConnect(root, $"{folder}/{layout.name}.prefab", InteractionMode.AutomatedAction);
            var camera = AddLightAndCamera(layout, preset);
            var scenePath = $"{folder}/{layout.name}.unity";
            EditorSceneManager.SaveScene(scene, scenePath);
            if (bake)
            {
                SetAmbient(preset, preset.ambientWhileBaking);
                if (!Lightmapping.Bake()) throw new InvalidOperationException($"{layout.id}: light baking failed");
                SetAmbient(preset, preset.ambientAfterBaking);
            }
            EditorSceneManager.SaveScene(scene, scenePath);
            AssetDatabase.SaveAssets();
            EnvironmentReport.Write(layout, root, camera, bake);
            Debug.Log($"ND rebuilt {layout.id}");
        }

        /// <summary>The preset of this place if it has its own, or else the one of its area.</summary>
        public static LightingPreset LoadPreset(EnvironmentLayout layout)
        {
            var path = $"{PresetFolder}/{layout.Area}.asset";
            var own = AssetDatabase.LoadAssetAtPath<LightingPreset>($"{PresetFolder}/{layout.Area}_{layout.Place}.asset");
            var preset = own != null ? own : AssetDatabase.LoadAssetAtPath<LightingPreset>(path);
            return preset != null ? preset : throw new InvalidOperationException($"{layout.id}: no lighting preset at {path}");
        }

        static void ThrowIfAny(EnvironmentLayout layout, IReadOnlyCollection<string> problems)
        {
            if (problems.Count > 0)
                throw new InvalidOperationException($"{layout.id} cannot be built:\n{string.Join("\n", problems)}");
        }

        /// <summary>Places every asset and anchor in the open scene. Merged wall meshes are saved in the folder.</summary>
        public static GameObject Assemble(EnvironmentLayout layout, string folder)
        {
            ThrowIfAny(layout, layout.Problems());
            var root = new GameObject(layout.name);
            var assets = Child(root, "Assets");
            var placed = new Dictionary<string, Transform>();
            var shell = new List<GameObject>();
            foreach (var entry in layout.assets)
            {
                var item = Instantiate(entry.model, entry.name, assets, entry.light == "lightmap", entry.light != "unbaked");
                item.transform.SetPositionAndRotation(EnvironmentLayout.Vector(entry.position), EnvironmentLayout.Rotation(entry.rotation));
                item.transform.localScale = EnvironmentLayout.Vector(entry.scale);
                foreach (var pose in entry.parts)
                {
                    var part = item.transform.Find(pose.name);
                    if (part == null) throw new InvalidOperationException($"{entry.name}: the model has no part {pose.name}");
                    part.localPosition = EnvironmentLayout.Vector(pose.position);
                    part.localRotation = EnvironmentLayout.Rotation(pose.rotation);
                }
                placed.Add(entry.name, item.transform);
                if (entry.light == "shell") shell.Add(item);
            }
            if (layout.unique != "") Instantiate(layout.unique, "Unique", root.transform, true, true);
            if (shell.Count > 0) RoomShell.Merge(shell, folder, $"{layout.name}_Shell").transform.SetParent(root.transform);

            var anchors = Child(root, "Anchors");
            foreach (var entry in layout.anchors)
            {
                var anchor = new GameObject(entry.name).AddComponent<EnvironmentAnchor>();
                anchor.transform.SetParent(anchors);
                anchor.transform.SetPositionAndRotation(EnvironmentLayout.Vector(entry.position), EnvironmentLayout.Rotation(entry.rotation));
                anchor.id = $"{layout.id}/{entry.name}";
                anchor.type = Enum.Parse<AnchorType>(entry.name.Split('_')[1]);
                if (entry.target != "") anchor.target = placed[entry.target];
            }
            foreach (var entry in layout.lights) AddSpotlight(entry, placed[entry.target]);
            return root;
        }

        static void AddSpotlight(EnvironmentLayout.Spotlight entry, Transform owner)
        {
            var light = new GameObject(entry.name).AddComponent<Light>();
            light.transform.SetParent(owner);
            light.transform.SetPositionAndRotation(EnvironmentLayout.Vector(entry.position),
                Quaternion.LookRotation(EnvironmentLayout.Vector(entry.direction)));
            light.type = LightType.Spot;
            light.color = new Color(entry.color[0], entry.color[1], entry.color[2]).gamma;
            light.intensity = entry.intensity;
            light.range = entry.range;
            light.spotAngle = entry.angle;
            light.innerSpotAngle = entry.angle * 0.5f;
            light.lightmapBakeType = LightmapBakeType.Realtime; // So that it can be switched off.
        }

        static Transform Child(GameObject parent, string name)
        {
            var child = new GameObject(name).transform;
            child.SetParent(parent.transform);
            return child;
        }

        static GameObject Instantiate(string model, string name, Transform parent, bool lightmapped, bool inBake)
        {
            // Linked to the model file, so every room shares one copy of its meshes.
            var item = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(model), parent);
            item.name = name;
            foreach (var renderer in item.GetComponentsInChildren<MeshRenderer>())
            {
                GameObjectUtility.SetStaticEditorFlags(renderer.gameObject, inBake ? StaticEditorFlags.ContributeGI : 0);
                renderer.receiveGI = lightmapped ? ReceiveGI.Lightmaps : ReceiveGI.LightProbes;
            }
            return item;
        }

        /// <summary>The sun, the invisible panels of a room and the light probes.</summary>
        public static GameObject AddLight(EnvironmentLayout layout, LightingPreset preset)
        {
            var size = layout.Size;
            var lighting = new GameObject("Lighting");
            lighting.AddComponent<RoomLight>().characterExposure = preset.characterExposure;
            var sun = Child(lighting, "Sun").gameObject.AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.color = preset.sunColor;
            sun.intensity = preset.sunIntensity;
            sun.bounceIntensity = preset.sunBounce;
            sun.shadows = LightShadows.Soft;
            sun.lightmapBakeType = LightmapBakeType.Mixed;
            sun.transform.rotation = Quaternion.LookRotation(EnvironmentLayout.Vector(layout.sun));

            if (!preset.outdoor)
            {
                // The panels stand in for light that the ceiling and the floor would reflect.
                AddPanel(lighting, "FillDown", preset.fillColor, preset.ceilingFill, size, size.y - 0.1f, Vector3.down, 0.4f);
                AddPanel(lighting, "FillUp", preset.fillColor, preset.floorFill, size, 0.06f, Vector3.up, 0.3f);
            }
            Child(lighting, "Probes").gameObject.AddComponent<LightProbeGroup>().probePositions = ProbePositions(size, preset.probeSpacing);
            return lighting;
        }

        static Camera AddLightAndCamera(EnvironmentLayout layout, LightingPreset preset)
        {
            var lighting = AddLight(layout, preset);
            var volume = Child(lighting, "Post").gameObject.AddComponent<Volume>();
            volume.isGlobal = true;
            volume.sharedProfile = preset.post;
            RenderSettings.skybox = null;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            SetAmbient(preset, preset.ambientAfterBaking);
            Lightmapping.lightingSettings = preset.baking;

            var camera = new GameObject("Main Camera") { tag = "MainCamera" }.AddComponent<Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = preset.background;
            camera.nearClipPlane = 0.05f;
            camera.fieldOfView = 60f;
            camera.GetUniversalAdditionalCameraData().renderPostProcessing = true;
            var spawn = layout.anchors.First(a => a.name.StartsWith("ANC_CAM_", StringComparison.Ordinal));
            camera.transform.SetPositionAndRotation(EnvironmentLayout.Vector(spawn.position), EnvironmentLayout.Rotation(spawn.rotation));
            return camera;
        }

        static void AddPanel(GameObject parent, string name, Color color, float strength, Vector3 size, float height,
            Vector3 direction, float margin)
        {
            var panel = Child(parent, name).gameObject.AddComponent<Light>();
            panel.type = LightType.Rectangle;
            panel.areaSize = new Vector2(size.x - 2f * margin, size.z - 2f * margin);
            panel.color = color;
            panel.intensity = strength;
            panel.lightmapBakeType = LightmapBakeType.Baked;
            panel.transform.SetPositionAndRotation(new Vector3(-size.x / 2f, height, -size.z / 2f),
                Quaternion.LookRotation(direction, Vector3.forward));
        }

        static void SetAmbient(LightingPreset preset, float strength)
        {
            RenderSettings.ambientSkyColor = preset.skyColor * strength;
            RenderSettings.ambientEquatorColor = preset.sideColor * strength;
            RenderSettings.ambientGroundColor = preset.groundColor * strength;
        }

        /// <summary>An even grid, without the points that would be inside furniture.</summary>
        static Vector3[] ProbePositions(Vector3 size, float spacing)
        {
            Physics.SyncTransforms();
            return (from x in Steps(size.x, spacing)
                from y in Steps(size.y, spacing)
                from z in Steps(size.z, spacing)
                let point = new Vector3(-x, y, -z)
                where !Physics.CheckSphere(point, 0.06f)
                select point).ToArray();
        }

        static IEnumerable<float> Steps(float length, float spacing)
        {
            const float margin = 0.15f;
            var count = Mathf.Max(2, Mathf.CeilToInt((length - 2f * margin) / spacing) + 1);
            return Enumerable.Range(0, count).Select(i => Mathf.Lerp(margin, length - margin, i / (count - 1f)));
        }
    }
}
