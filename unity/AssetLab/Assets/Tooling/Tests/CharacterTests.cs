using System.Collections.Generic;
using System.IO;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UniVRM10;

namespace NihongoDays.Tooling.Tests
{
    /// <summary>Checks every finished character. The models are local files, so a fresh clone has none.</summary>
    public sealed class CharacterTests
    {
        const string Folder = "Assets/Art/Characters";

        /// <summary>A test without any argument counts as failed, so a fresh clone gets one empty entry and ignores it.</summary>
        static IEnumerable<string> Paths() =>
            (Directory.Exists(Folder) ? Directory.GetFiles(Folder, "*.vrm", SearchOption.AllDirectories).Select(p => p.Replace('\\', '/')) : new string[0]).DefaultIfEmpty("");

        static GameObject Load(string path)
        {
            if (path == "") Assert.Ignore("The models are local files.");
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            Assert.That(model, Is.Not.Null, "The VRM was not imported. Reimport the file.");
            return model;
        }

        [Test]
        public void HasValidRig([ValueSource(nameof(Paths))] string path)
        {
            var animator = Load(path).GetComponent<Animator>();
            Assert.That(animator.avatar.isValid && animator.avatar.isHuman, Is.True);
            foreach (var bone in new[] { HumanBodyBones.LeftEye, HumanBodyBones.RightEye, HumanBodyBones.LeftIndexDistal, HumanBodyBones.LeftToes })
                Assert.That(animator.GetBoneTransform(bone), Is.Not.Null, bone.ToString());
        }

        [Test]
        public void UsesMToon([ValueSource(nameof(Paths))] string path)
        {
            foreach (var material in Load(path).GetComponentsInChildren<Renderer>().SelectMany(r => r.sharedMaterials))
                Assert.That(material.shader.name, Does.Contain("MToon10"), material.name);
        }

        [Test]
        public void HasAllExpressions([ValueSource(nameof(Paths))] string path)
        {
            var clips = Load(path).GetComponent<Vrm10Instance>().Vrm.Expression.Clips.Where(c => c.Clip != null && c.Clip.MorphTargetBindings.Length > 0)
                .Select(c => c.Preset).ToHashSet();
            foreach (var wanted in new[] { ExpressionPreset.neutral, ExpressionPreset.happy, ExpressionPreset.angry, ExpressionPreset.sad, ExpressionPreset.relaxed,
                         ExpressionPreset.surprised, ExpressionPreset.aa, ExpressionPreset.ih, ExpressionPreset.ou, ExpressionPreset.ee, ExpressionPreset.oh,
                         ExpressionPreset.blink, ExpressionPreset.blinkLeft, ExpressionPreset.blinkRight })
                Assert.That(clips, Does.Contain(wanted));
        }

        [Test]
        public void SeatedPoseClosesTheKnees([ValueSource(nameof(Paths))] string path)
        {
            var person = Object.Instantiate(Load(path), new Vector3(2f, 0f, 1f), Quaternion.Euler(0f, 70f, 0f));
            try
            {
                var animator = person.GetComponent<Animator>();
                Transform left = animator.GetBoneTransform(HumanBodyBones.LeftUpperLeg), right = animator.GetBoneTransform(HumanBodyBones.RightUpperLeg);
                left.rotation = Quaternion.AngleAxis(-80f, person.transform.right) * Quaternion.AngleAxis(-30f, person.transform.forward) * left.rotation;
                right.rotation = Quaternion.AngleAxis(-80f, person.transform.right) * Quaternion.AngleAxis(30f, person.transform.forward) * right.rotation;
                float Gap() => Vector3.Distance(animator.GetBoneTransform(HumanBodyBones.LeftLowerLeg).position, animator.GetBoneTransform(HumanBodyBones.RightLowerLeg).position);
                Assert.That(Gap(), Is.GreaterThan(0.2f));
                person.AddComponent<SeatedPose>().Apply();
                Assert.That(Gap(), Is.EqualTo(0.11f).Within(0.01f));
            }
            finally
            {
                Object.DestroyImmediate(person);
            }
        }
    }
}
