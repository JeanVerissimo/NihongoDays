using UnityEngine;
using UnityEngine.Rendering;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>
    /// The light of one area, such as home or school. The direction of the sun comes from the layout.
    /// Presets are in Assets/Settings/Lighting and are named after their area. A place with its own
    /// light, such as the courtyard, has a preset named after its area and its own name.
    /// </summary>
    [CreateAssetMenu(menuName = "Nihongo Days/Lighting Preset")]
    public sealed class LightingPreset : ScriptableObject
    {
        [Header("Sun")]
        public Color sunColor = new(1f, 0.94f, 0.84f);
        public float sunIntensity = 1.5f;
        public float sunBounce = 1.5f;

        [Header("Light from all sides")]
        public Color skyColor = new(0.80f, 0.86f, 1f);
        public Color sideColor = new(0.95f, 0.92f, 0.90f);
        public Color groundColor = new(0.90f, 0.80f, 0.70f);
        [Tooltip("Strength of the light that enters through the windows while baking.")]
        public float ambientWhileBaking = 1.9f;
        [Tooltip("Strength afterwards, for objects that have no baked light.")]
        public float ambientAfterBaking = 0.57f;

        [Header("Open air")]
        [Tooltip("Leaves out the invisible panels, because there is no ceiling that could reflect light.")]
        public bool outdoor;
        [Tooltip("Meters between light probes.")]
        [Min(0.3f)] public float probeSpacing = 0.6f;

        [Header("Invisible baked panels")]
        public Color fillColor = new(0.97f, 0.98f, 1f);
        public float ceilingFill = 1.2f;
        public float floorFill = 0.8f;

        [Header("Characters")]
        [Tooltip("Share of the light that MToon characters take, so that skin and white cloth keep their color.")]
        [Range(0f, 1f)] public float characterExposure = 0.45f;

        [Header("Camera and baking")]
        public Color background = new(0.84f, 0.92f, 0.99f);
        public VolumeProfile post;
        public LightingSettings baking;
    }
}
