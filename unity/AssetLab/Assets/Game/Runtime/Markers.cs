using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace NihongoDays.Game
{
    /// <summary>Small signs that float above people and doors: "!" for something new to hear and a star for the way to the goal.</summary>
    public sealed class Markers
    {
        const float FullSizeDistance = 3.5f, SmallestSize = 0.55f, BobHeight = 7f;

        readonly VisualElement layer = new() { pickingMode = PickingMode.Ignore };
        readonly List<(VisualElement sign, Func<Vector3> point, Func<bool> wanted)> all = new();

        public Markers() => layer.AddToClassList("markers");

        /// <summary>Moves the signs to a new set of panels, behind everything else.</summary>
        public void Use(VisualElement root) => root.Insert(0, layer);

        public void Clear()
        {
            all.Clear();
            layer.Clear();
        }

        /// <param name="style">"marker-new" or "marker-goal".</param>
        public void Add(string text, string style, Func<Vector3> point, Func<bool> wanted)
        {
            var sign = layer.Add(new VisualElement { pickingMode = PickingMode.Ignore }, "marker");
            sign.AddToClassList(style);
            sign.Add(new VisualElement { pickingMode = PickingMode.Ignore }, "marker-tip");
            sign.Add(new Label(text) { pickingMode = PickingMode.Ignore }, "marker-text");
            all.Add((sign, point, wanted));
        }

        /// <summary>Called in every frame, after the camera has moved.</summary>
        public void Follow(Camera camera, bool visible)
        {
            layer.visible = visible;
            if (!visible || layer.panel == null) return;
            foreach (var (sign, point, wanted) in all)
            {
                var at = point();
                var ahead = Vector3.Dot(at - camera.transform.position, camera.transform.forward);
                var show = wanted() && ahead > 0.3f;
                sign.Show(show);
                if (!show) continue;
                var place = RuntimePanelUtils.CameraTransformWorldToPanel(layer.panel, at, camera);
                var size = Mathf.Clamp(FullSizeDistance / ahead, SmallestSize, 1f);
                // The tip of the sign points at the place. The sign hangs above it.
                sign.style.translate = new Translate(place.x, place.y + Mathf.Sin(Time.time * 3f) * BobHeight * size);
                sign.style.scale = new Scale(new Vector2(size, size));
            }
        }
    }
}
