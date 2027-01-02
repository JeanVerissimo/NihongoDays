using UnityEngine;

namespace NihongoDays.Game
{
    /// <summary>
    /// The body and the eyes of the player. It only moves when it is told to,
    /// so the robot player of the tests can use it in the same way as the keyboard.
    /// </summary>
    [RequireComponent(typeof(CharacterController))]
    public sealed class Player : MonoBehaviour
    {
        const float WalkSpeed = 1.6f, HurrySpeed = 4.5f, Acceleration = 24f, Gravity = 9.8f, SteepestLook = 80f;
        public const float EyeHeight = 1.45f;

        CharacterController body;
        Vector3 velocity;
        float pitch;

        public Camera Eyes { get; private set; }

        public void Create(Camera eyes)
        {
            body = GetComponent<CharacterController>();
            body.height = 1.6f;
            body.radius = 0.22f;
            body.center = new Vector3(0f, 0.82f, 0f);
            body.stepOffset = 0.08f; // Enough for a curb or a tatami mat. More would let the player climb on furniture.
            body.skinWidth = 0.02f;
            body.minMoveDistance = 0f;
            Eyes = eyes;
            Eyes.transform.SetParent(transform, false);
            Eyes.transform.localPosition = new Vector3(0f, EyeHeight, 0f);
        }

        /// <summary>Puts the player somewhere else at once, looking in the given direction.</summary>
        public void Place(Vector3 position, Vector3 direction)
        {
            body.enabled = false;
            pitch = -Mathf.Asin(direction.normalized.y) * Mathf.Rad2Deg;
            direction.y = 0f;
            transform.SetPositionAndRotation(position, Quaternion.LookRotation(direction));
            velocity = Vector3.zero;
            Eyes.transform.localRotation = Quaternion.Euler(pitch, 0f, 0f);
            body.enabled = true;
        }

        /// <param name="degrees">Right and up.</param>
        public void Turn(Vector2 degrees)
        {
            transform.Rotate(0f, degrees.x, 0f);
            pitch = Mathf.Clamp(pitch - degrees.y, -SteepestLook, SteepestLook);
            Eyes.transform.localRotation = Quaternion.Euler(pitch, 0f, 0f);
        }

        /// <summary>Turns gently to a face. The face ends a little right of the middle, so that a bubble fits beside it.</summary>
        public void LookTowards(Vector3 face, float seconds)
        {
            var way = Quaternion.LookRotation(face - Eyes.transform.position).eulerAngles;
            var ease = 1f - Mathf.Exp(-5f * seconds);
            transform.rotation = Quaternion.Euler(0f, Mathf.LerpAngle(transform.eulerAngles.y, way.y - 7f, ease), 0f);
            pitch = Mathf.LerpAngle(pitch, way.x + 7f, ease);
            Eyes.transform.localRotation = Quaternion.Euler(pitch, 0f, 0f);
        }

        /// <summary>Takes a small step back from somebody who is too close to be seen well.</summary>
        public void KeepDistance(Vector3 person, float distance, float speed, float seconds)
        {
            var away = transform.position - person;
            away.y = 0f;
            var missing = distance - away.magnitude;
            body.Move((missing > 0.01f ? away.normalized * Mathf.Min(speed * seconds, missing) : Vector3.zero) + Vector3.down * seconds);
            velocity = Vector3.zero;
        }

        /// <param name="direction">Right and forward, seen from the player.</param>
        public void Walk(Vector2 direction, bool hurry, float seconds)
        {
            direction = Vector2.ClampMagnitude(direction, 1f);
            var wanted = (transform.right * direction.x + transform.forward * direction.y) * (hurry ? HurrySpeed : WalkSpeed);
            var flat = Vector3.MoveTowards(new Vector3(velocity.x, 0f, velocity.z), wanted, Acceleration * seconds);
            var fall = body.isGrounded ? -1f : velocity.y - Gravity * seconds; // A small push down keeps the feet on the floor.
            velocity = new Vector3(flat.x, fall, flat.z);
            body.Move(velocity * seconds);
        }
    }
}
