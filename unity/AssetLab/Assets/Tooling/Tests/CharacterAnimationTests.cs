using System.Collections.Generic;
using System.IO;
using System.Linq;
using NihongoDays.Tooling.Editor;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace NihongoDays.Tooling.Tests
{
    /// <summary>The clips are local files, so a fresh clone runs only the tests of the curves.</summary>
    public sealed class CharacterAnimationTests
    {
        /// <summary>A test without any argument counts as failed, so a fresh clone gets one empty entry and ignores it.</summary>
        static IEnumerable<string> Paths() =>
            (Directory.Exists(CharacterAnimations.Output) ? Directory.GetFiles(CharacterAnimations.Output, "*.anim").Select(p => p.Replace('\\', '/')) : new string[0]).DefaultIfEmpty("");

        static float Range(AnimationClip clip, string property)
        {
            var curve = AnimationUtility.GetEditorCurve(clip, AnimationUtility.GetCurveBindings(clip).First(b => b.propertyName == property));
            var values = Enumerable.Range(0, 200).Select(i => curve.Evaluate(clip.length * i / 200f)).ToArray();
            return values.Max() - values.Min();
        }

        [Test]
        public void CalmKeepsTheAverageAndTheLoop()
        {
            var calm = CharacterAnimations.Calm(new AnimationCurve(new Keyframe(0, 2), new Keyframe(1, 6), new Keyframe(2, 2)), 0.5f);
            Assert.That(calm.Evaluate(0f), Is.EqualTo(3f).Within(0.02f));
            Assert.That(calm.Evaluate(1f), Is.EqualTo(5f).Within(0.02f));
            Assert.That(calm.Evaluate(2f), Is.EqualTo(calm.Evaluate(0f)).Within(0.0001f));
        }

        [Test]
        public void StillStaysAtTheFirstPose()
        {
            var still = CharacterAnimations.Still(new AnimationCurve(new Keyframe(0, 2), new Keyframe(1, 12)), 0.1f);
            Assert.That(still.Evaluate(0f), Is.EqualTo(2f).Within(0.0001f));
            Assert.That(still.Evaluate(1f), Is.EqualTo(3f).Within(0.0001f));
        }

        [TestCase("Left Arm Down-Up", true)]
        [TestCase("LeftHand.Index.1 Stretched", true)]
        [TestCase("Right Arm Down-Up", false)]
        [TestCase("Left Upper Leg In-Out", false)]
        [TestCase("LeftFootT.x", false)]
        public void FindsTheLeftArm(string muscle, bool expected) => Assert.That(CharacterAnimations.IsLeftArm(muscle), Is.EqualTo(expected));

        [Test]
        public void ClipIsHumanAndLoops([ValueSource(nameof(Paths))] string path)
        {
            if (path == "") Assert.Ignore("The clips are local files.");
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            Assert.That(clip.isHumanMotion && clip.isLooping, Is.True);
            foreach (var binding in AnimationUtility.GetCurveBindings(clip))
            {
                var curve = AnimationUtility.GetEditorCurve(clip, binding);
                Assert.That(curve.Evaluate(clip.length), Is.EqualTo(curve.Evaluate(0f)).Within(0.05f), binding.propertyName);
            }
        }

        [Test]
        public void NormalWaveUsesOneArm()
        {
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(CharacterAnimations.Output + "/haruka_wave.anim");
            if (clip == null) Assert.Ignore("The clips are local files.");
            Assert.That(Range(clip, "Right Arm Down-Up"), Is.GreaterThan(0.5f));
            Assert.That(Range(clip, "Left Arm Down-Up"), Is.LessThan(0.1f));
        }
    }
}
