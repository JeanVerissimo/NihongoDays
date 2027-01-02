using UnityEngine;

namespace NihongoDays.Game
{
    /// <summary>
    /// Something in a place that the player can use with E. A new kind of action
    /// is a new class like <see cref="DoorInteraction"/>, and nothing else has to know it.
    /// </summary>
    public abstract class Interaction : MonoBehaviour
    {
        /// <summary>Text shown while the player looks at it.</summary>
        public abstract string Label { get; }

        /// <summary>False when it only shows its label.</summary>
        public virtual bool CanUse => true;

        /// <summary>The point the player has to look at.</summary>
        public virtual Vector3 Point => transform.position;

        public abstract void Use();
    }
}
