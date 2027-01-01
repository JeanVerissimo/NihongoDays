using UnityEngine;

namespace NihongoDays.Tooling
{
    /// <summary>Light values of the open environment that objects added later need to know.</summary>
    public sealed class RoomLight : MonoBehaviour
    {
        [Tooltip("Share of the room light that characters take. See CharacterExposure.")]
        [Range(0f, 1f)] public float characterExposure = 1f;
    }
}
