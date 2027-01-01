using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>
    /// Turns the downloaded Mixamo files into the finished animation clips. The downloads and the clips are local files,
    /// because Mixamo does not allow sharing the raw animations.
    /// </summary>
    public static class CharacterAnimations
    {
        public const string Source = "Assets/_ThirdPartyLocal/Mixamo";
        public const string Output = "Assets/Art/Characters/Animations";

        /// <summary>Finished clip, downloaded file and the change that is made to each curve.</summary>
        static readonly (string name, string file, Func<string, AnimationCurve, AnimationCurve> change)[] Clips =
        {
            ("idle", "idle", Keep), ("walk", "walk", Keep), ("sit", "sit", Keep), ("talk", "talk", Keep), ("wave", "wave", Keep),
            ("haruka_idle", "haruka_idle", (_, curve) => Calm(curve, 0.45f)),
            ("haruka_talk", "haruka_talk", Keep),
            ("haruka_wave", "haruka_wave", (muscle, curve) => IsLeftArm(muscle) ? Still(curve, 0.05f) : curve),
            ("haruka_wave_excited", "haruka_wave", Keep),
            ("teacher_walk", "walk", (_, curve) => Calm(curve, 0.6f)), // Shorter steps, which fit a narrow skirt
        };

        static AnimationCurve Keep(string muscle, AnimationCurve curve) => curve;

        /// <summary>Same movement with less distance from the average pose. 1 changes nothing and 0 stands still.</summary>
        public static AnimationCurve Calm(AnimationCurve curve, float amount)
        {
            const int steps = 200;
            var end = curve.keys[curve.length - 1].time;
            return Towards(curve, Enumerable.Range(0, steps).Average(i => curve.Evaluate(end * i / steps)), amount);
        }

        /// <summary>Stays close to the first pose.</summary>
        public static AnimationCurve Still(AnimationCurve curve, float amount) => Towards(curve, curve.Evaluate(0f), amount);

        static AnimationCurve Towards(AnimationCurve curve, float center, float amount)
        {
            var keys = curve.keys;
            for (var i = 0; i < keys.Length; i++)
            {
                keys[i].value = center + (keys[i].value - center) * amount;
                keys[i].inTangent *= amount;
                keys[i].outTangent *= amount;
            }
            return new AnimationCurve(keys) { preWrapMode = curve.preWrapMode, postWrapMode = curve.postWrapMode };
        }

        public static bool IsLeftArm(string muscle) =>
            new[] { "Left Shoulder", "Left Arm", "Left Forearm", "Left Hand", "LeftHand" }.Any(muscle.StartsWith);

        [MenuItem("Nihongo Days/Build Character Animations")]
        public static void Build()
        {
            Directory.CreateDirectory(Output);
            AssetDatabase.Refresh();
            foreach (var (name, file, change) in Clips)
            {
                var source = AssetDatabase.LoadAllAssetsAtPath($"{Source}/{file}.fbx").OfType<AnimationClip>().FirstOrDefault(c => !c.name.StartsWith("__"));
                if (source == null) throw new FileNotFoundException($"{Source}/{file}.fbx has no animation");
                var clip = new AnimationClip { frameRate = source.frameRate };
                foreach (var binding in AnimationUtility.GetCurveBindings(source))
                    AnimationUtility.SetEditorCurve(clip, binding, change(binding.propertyName, AnimationUtility.GetEditorCurve(source, binding)));
                AnimationUtility.SetAnimationClipSettings(clip, AnimationUtility.GetAnimationClipSettings(source));
                Save(clip, $"{Output}/{name}.anim");
            }
            AssetDatabase.SaveAssets();
        }

        /// <summary>Keeps the identity of an existing clip, so that scenes do not lose it.</summary>
        static void Save(AnimationClip clip, string path)
        {
            clip.name = Path.GetFileNameWithoutExtension(path);
            var existing = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            if (existing == null) AssetDatabase.CreateAsset(clip, path);
            else EditorUtility.CopySerialized(clip, existing);
        }
    }

    /// <summary>Import settings for the downloads: human rig, no materials, and a loop that stays in place.</summary>
    sealed class MixamoImportRules : AssetPostprocessor
    {
        bool Applies => assetPath.StartsWith(CharacterAnimations.Source + "/");

        void OnPreprocessModel()
        {
            if (!Applies) return;
            var importer = (ModelImporter)assetImporter;
            importer.animationType = ModelImporterAnimationType.Human;
            importer.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            importer.materialImportMode = ModelImporterMaterialImportMode.None;
        }

        void OnPreprocessAnimation()
        {
            if (!Applies) return;
            var importer = (ModelImporter)assetImporter;
            var clips = importer.defaultClipAnimations;
            foreach (var clip in clips)
            {
                clip.loopTime = true;
                clip.lockRootRotation = clip.lockRootHeightY = clip.lockRootPositionXZ = true;
                clip.keepOriginalOrientation = clip.keepOriginalPositionY = clip.keepOriginalPositionXZ = true;
            }
            importer.clipAnimations = clips;
        }
    }
}
