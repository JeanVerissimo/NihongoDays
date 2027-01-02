using UnityEngine;

namespace NihongoDays.Game
{
    /// <summary>Finds the position of a speech bubble beside a face. All values are in panel pixels, from the top left.</summary>
    public readonly struct BubblePlace
    {
        public readonly Rect Box;
        /// <summary>The end of the tail, beside the face.</summary>
        public readonly Vector2 Tip;
        public readonly bool OnLeft;

        BubblePlace(Rect box, Vector2 tip, bool onLeft)
        {
            Box = box;
            Tip = tip;
            OnLeft = onLeft;
        }

        /// <param name="size">Size of the bubble.</param>
        /// <param name="face">Middle of the face.</param>
        /// <param name="distance">How far the bubble stays away from the middle of the face.</param>
        /// <param name="area">The part of the screen that is free for bubbles.</param>
        public static BubblePlace Find(Vector2 size, Vector2 face, float distance, Rect area)
        {
            // The left is the usual side, because the camera leaves more room there.
            var onLeft = face.x - distance - size.x >= area.xMin || face.x - area.xMin >= area.xMax - face.x;
            var x = onLeft ? face.x - distance - size.x : face.x + distance;
            var y = face.y - size.y * 0.7f;
            var box = new Rect(Mathf.Clamp(x, area.xMin, Mathf.Max(area.xMin, area.xMax - size.x)),
                Mathf.Clamp(y, area.yMin, Mathf.Max(area.yMin, area.yMax - size.y)), size.x, size.y);
            var tip = new Vector2(face.x + (onLeft ? -0.72f : 0.72f) * distance, face.y + distance * 0.12f);
            return new BubblePlace(box, tip, onLeft);
        }
    }
}
