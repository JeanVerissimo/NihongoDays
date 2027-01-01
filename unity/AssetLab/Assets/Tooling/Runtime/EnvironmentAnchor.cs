using UnityEngine;

namespace NihongoDays.Tooling
{
    public enum AnchorType
    {
        CAM, // Camera spawn
        CHR, // Character spot
        INT, // Interaction
        DLG, // Dialogue position
        EXT  // Exit
    }

    /// <summary>A named spot in an environment. It faces along its blue (+Z) axis.</summary>
    public sealed class EnvironmentAnchor : MonoBehaviour
    {
        [Tooltip("Unique in the whole project: environment ID, slash, anchor name.")]
        public string id;
        public AnchorType type;
        [Tooltip("The placed asset that an interaction belongs to.")]
        public Transform target;

        void OnDrawGizmos()
        {
            Gizmos.color = type switch
            {
                AnchorType.CAM => new Color(0.2f, 0.5f, 1f),
                AnchorType.CHR => new Color(1f, 0.5f, 0.1f),
                AnchorType.INT => new Color(0.2f, 0.8f, 0.3f),
                AnchorType.DLG => new Color(0.9f, 0.3f, 0.8f),
                _ => new Color(0.9f, 0.1f, 0.1f)
            };
            Gizmos.DrawWireSphere(transform.position, 0.06f);
            Gizmos.DrawRay(transform.position, transform.forward * 0.3f);
            if (target != null) Gizmos.DrawLine(transform.position, target.position);
        }
    }
}
