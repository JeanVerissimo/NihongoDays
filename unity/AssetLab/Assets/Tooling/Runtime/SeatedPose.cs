using UnityEngine;
using UniVRM10;

namespace NihongoDays.Tooling
{
    /// <summary>
    /// Makes any sitting animation fit a skirt: closes the knees, lifts the hands off the cloth and
    /// switches on the sitting shape of the skirt. Runs after the animation and before hair and cloth move.
    /// </summary>
    [DefaultExecutionOrder(10000)]
    public sealed class SeatedPose : MonoBehaviour
    {
        static readonly ExpressionKey Sitting = ExpressionKey.CreateCustom("sitting");

        public bool seated;
        [Tooltip("Distance of each knee from the middle, in meters.")]
        [Range(0.04f, 0.15f)] public float knees = 0.055f;
        [Range(0f, 0.05f)] public float liftHands = 0.015f;

        Animator animator;
        Vrm10Instance character;

        void LateUpdate()
        {
            if (character == null) character = GetComponent<Vrm10Instance>();
            character.Runtime.Expression.SetWeight(Sitting, seated ? 1f : 0f);
            if (seated) Apply();
        }

        /// <summary>Corrects the current pose once.</summary>
        public void Apply()
        {
            if (animator == null) animator = GetComponent<Animator>();
            Leg(HumanBodyBones.LeftUpperLeg, HumanBodyBones.LeftLowerLeg, HumanBodyBones.LeftFoot, -1f);
            Leg(HumanBodyBones.RightUpperLeg, HumanBodyBones.RightLowerLeg, HumanBodyBones.RightFoot, 1f);
            Hand(HumanBodyBones.LeftLowerArm, HumanBodyBones.LeftHand);
            Hand(HumanBodyBones.RightLowerArm, HumanBodyBones.RightHand);
        }

        void Leg(HumanBodyBones thigh, HumanBodyBones shin, HumanBodyBones foot, float side)
        {
            MoveSideways(animator.GetBoneTransform(thigh), animator.GetBoneTransform(shin), side * knees);
            MoveSideways(animator.GetBoneTransform(shin), animator.GetBoneTransform(foot), side * (knees - 0.005f));
            var toes = animator.GetBoneTransform(foot == HumanBodyBones.LeftFoot ? HumanBodyBones.LeftToes : HumanBodyBones.RightToes);
            if (toes != null) MoveSideways(animator.GetBoneTransform(foot), toes, side * (knees + 0.005f));
        }

        void Hand(HumanBodyBones forearm, HumanBodyBones hand)
        {
            Transform joint = animator.GetBoneTransform(forearm), end = animator.GetBoneTransform(hand);
            var rotation = end.rotation;
            var now = end.position - joint.position;
            joint.rotation = Quaternion.FromToRotation(now, now + transform.up * liftHands) * joint.rotation;
            end.rotation = rotation;
        }

        /// <summary>Turns a joint until its end is at the wanted distance from the middle of the body.</summary>
        void MoveSideways(Transform joint, Transform end, float target)
        {
            var now = end.position - joint.position;
            var side = target - Vector3.Dot(joint.position - transform.position, transform.right);
            var forward = Vector3.ProjectOnPlane(now, transform.right).normalized;
            var wanted = forward * Mathf.Sqrt(Mathf.Max(0f, now.sqrMagnitude - side * side)) + transform.right * side;
            joint.rotation = Quaternion.FromToRotation(now, wanted) * joint.rotation;
        }
    }
}
