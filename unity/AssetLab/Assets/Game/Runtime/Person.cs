using System.Collections.Generic;
using NihongoDays.Game.Core;
using NihongoDays.Tooling;
using UnityEngine;
using UniVRM10;

namespace NihongoDays.Game
{
    /// <summary>
    /// Somebody in a place. They breathe, blink and look at the player who comes close. The body turns only for a greeting
    /// or a talk, without steps, because walking on the spot looks wrong.
    /// The head turns after the animation and before the eyes, hair and cloth of the VRM move.
    /// </summary>
    [DefaultExecutionOrder(10500)]
    public sealed class Person : MonoBehaviour
    {
        const float NoticeDistance = 4.5f, WidestView = 100f, WidestHead = 60f, HighestHead = 25f, NeckShare = 0.4f;
        const float GreetDistance = 7f, TurnSeconds = 0.22f, TurnFrom = 45f;
        const float SecondsPerLetter = 0.09f;

        Animator animator;
        Vrm10Instance character;
        PersonAnimation animations;
        PersonFace face;
        Transform player, neck, head;
        string greeting;
        float headHeight, speaking, moving, turnSpeed;
        Vector2 look, lookSpeed;
        bool talking, turning;

        public string Id { get; private set; }

        /// <summary>A calm point at the height of the face, which does not follow each small movement.</summary>
        public Vector3 Face => transform.position + Vector3.up * headHeight;
        /// <summary>Turn of the head to the right and down, in degrees.</summary>
        public Vector2 Look => look;
        public float Blink => face.Blink;
        /// <summary>True during a movement such as a wave.</summary>
        public bool Moving => moving > 0f;

        /// <summary>Puts a person at a position of the open place. Returns null if the local character files are missing.</summary>
        public static Person Create(PersonEntry entry, PersonAsset asset, Transform spot, Transform player, string greeting)
        {
            var body = Instantiate(asset.model, spot.position, spot.rotation);
            body.name = entry.Id;
            var person = body.AddComponent<Person>();
            person.Prepare(entry, asset, player, greeting);
            return person;
        }

        void Prepare(PersonEntry entry, PersonAsset asset, Transform eyes, string greetingMove)
        {
            Id = entry.Id;
            player = eyes;
            greeting = greetingMove;
            animator = GetComponent<Animator>();
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            neck = animator.GetBoneTransform(HumanBodyBones.Neck);
            head = animator.GetBoneTransform(HumanBodyBones.Head);
            headHeight = head.position.y - transform.position.y + 0.05f;

            character = GetComponent<Vrm10Instance>();
            character.LookAtTargetType = VRM10ObjectLookAt.LookAtTargetTypes.YawPitchValue;
            face = new PersonFace(character.Runtime.Expression);
            animations = new PersonAnimation(animator, asset.moves);
            animations.Play("idle");
            animations.Shift(Random.Range(0f, 3f));
            gameObject.AddComponent<CharacterExposure>();

            var shape = gameObject.AddComponent<CapsuleCollider>();
            shape.height = 1.6f;
            shape.radius = 0.2f;
            shape.center = new Vector3(0f, 0.8f, 0f);
        }

        void OnDestroy() => animations?.Dispose();

        /// <summary>Starts or ends a talk. In a talk the whole body turns to the player.</summary>
        public void Talk(bool on)
        {
            talking = on;
            greeting = null;
            if (on) return;
            speaking = 0f;
            face.Show("neutral");
        }

        /// <summary>Moves and looks as if saying a text of this length.</summary>
        public void Say(string text, string mood, string move)
        {
            face.Show(mood);
            speaking = Mathf.Clamp(text.Length * SecondsPerLetter, 1f, 5f);
            if (move != null) Do(move);
        }

        public void ShowFace(string mood) => face.Show(mood);

        /// <summary>Makes one movement once.</summary>
        public void Do(string move)
        {
            if (!animations.Has(move))
            {
                Debug.LogWarning($"{Id} has no movement {move}");
                return;
            }
            animations.Play(move);
            moving = animations.Length(move) - 0.35f;
        }

        void Update()
        {
            var seconds = Time.deltaTime;
            var way = player.position - transform.position;
            way.y = 0f;
            var greets = greeting != null && way.magnitude < GreetDistance && Vector3.Angle(player.forward, -way) < 35f;
            if (talking || greets || turning) Turn(way, seconds);
            if (greets)
            {
                face.Show("happy");
                if (!turning)
                {
                    Do(greeting);
                    greeting = null;
                }
            }

            moving -= seconds;
            speaking -= seconds;
            if (moving <= 0f)
            {
                if (!talking && !greets) face.Show("neutral");
                animations.Play(speaking > 0f ? "talk" : "idle");
            }
            animations.Update(seconds);
            face.Update(seconds);
        }

        /// <summary>Faces a player who is already close when the place opens, before anybody can see it.</summary>
        public void FaceArrival()
        {
            var way = Vector3.ProjectOnPlane(player.position - transform.position, Vector3.up);
            if (greeting != null && way.magnitude < GreetDistance) transform.rotation = Quaternion.LookRotation(way);
        }

        /// <summary>Turns the body smoothly, only when the head alone cannot do it.</summary>
        void Turn(Vector3 way, float seconds)
        {
            var now = transform.eulerAngles.y;
            var wanted = Quaternion.LookRotation(way).eulerAngles.y;
            var angle = Mathf.Abs(Mathf.DeltaAngle(now, wanted));
            if (angle > TurnFrom) turning = true;
            else if (angle < 3f) turning = false;
            if (turning) transform.rotation = Quaternion.Euler(0f, Mathf.SmoothDampAngle(now, wanted, ref turnSpeed, TurnSeconds, 400f, seconds), 0f);
            else turnSpeed = 0f;
        }

        void LateUpdate()
        {
            var direction = Quaternion.Inverse(transform.rotation) * (player.position - Face);
            var yaw = Mathf.Atan2(direction.x, direction.z) * Mathf.Rad2Deg;
            var pitch = -Mathf.Atan2(direction.y, new Vector2(direction.x, direction.z).magnitude) * Mathf.Rad2Deg;
            var sees = (talking || direction.magnitude < NoticeDistance) && Mathf.Abs(yaw) < WidestView;
            var target = sees ? new Vector2(Mathf.Clamp(yaw, -WidestHead, WidestHead), Mathf.Clamp(pitch, -HighestHead, HighestHead)) : Vector2.zero;
            look = Vector2.SmoothDamp(look, target, ref lookSpeed, 0.22f);

            Bend(neck, NeckShare);
            Bend(head, 1f - NeckShare);

            // The eyes do the rest. Without the player they look straight ahead.
            var gaze = character.Runtime.LookAt;
            var (right, up) = sees ? gaze.CalculateYawPitchFromLookAtPosition(player.position) : (0f, 0f);
            var ease = 1f - Mathf.Exp(-12f * Time.deltaTime);
            gaze.SetYawPitchManually(Mathf.Lerp(gaze.Yaw, Mathf.Clamp(right, -60f, 60f), ease), Mathf.Lerp(gaze.Pitch, Mathf.Clamp(up, -40f, 40f), ease));
        }

        void Bend(Transform bone, float share) =>
            bone.rotation = Quaternion.AngleAxis(look.x * share, transform.up) * Quaternion.AngleAxis(look.y * share, transform.right) * bone.rotation;
    }
}
