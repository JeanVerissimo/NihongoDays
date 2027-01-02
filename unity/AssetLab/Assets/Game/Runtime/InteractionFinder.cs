using System.Collections.Generic;
using UnityEngine;

namespace NihongoDays.Game
{
    /// <summary>Finds the thing that the player stands close to and looks at.</summary>
    public static class InteractionFinder
    {
        public const float Reach = 1.9f;
        const float WidestAngle = 35f;

        public static Interaction Find(Transform eyes, IEnumerable<Interaction> all)
        {
            Interaction best = null;
            var bestAngle = WidestAngle;
            foreach (var item in all)
            {
                // Height is ignored, so that nobody has to aim at a door handle.
                var way = item.Point - eyes.position;
                way.y = 0f;
                if (way.magnitude > Reach) continue;
                var view = eyes.forward;
                view.y = 0f;
                var angle = way.magnitude < 0.3f ? 0f : Vector3.Angle(view, way);
                if (angle >= bestAngle) continue;
                best = item;
                bestAngle = angle;
            }
            return best;
        }
    }
}
