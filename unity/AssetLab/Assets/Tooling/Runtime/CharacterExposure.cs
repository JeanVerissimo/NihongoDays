using UnityEngine;

namespace NihongoDays.Tooling
{
    /// <summary>
    /// Keeps the natural colors of an MToon character in a sunny room. MToon adds the sun and the
    /// light probes without the losses of a realistic material, so skin and white cloth would burn out.
    /// </summary>
    [ExecuteAlways]
    public sealed class CharacterExposure : MonoBehaviour
    {
        static readonly int[] Colors = { Shader.PropertyToID("_Color"), Shader.PropertyToID("_ShadeColor") };

        void OnEnable()
        {
            var room = FindAnyObjectByType<RoomLight>();
            Apply(room != null ? room.characterExposure : 1f);
        }

        void OnDisable() => Apply(1f);

        /// <summary>Dims the characters without changing their materials.</summary>
        public void Apply(float exposure)
        {
            var block = new MaterialPropertyBlock();
            foreach (var item in GetComponentsInChildren<Renderer>(true))
            {
                var materials = item.sharedMaterials;
                for (var slot = 0; slot < materials.Length; slot++)
                {
                    if (materials[slot] == null) continue;
                    item.GetPropertyBlock(block, slot);
                    foreach (var color in Colors)
                    {
                        if (!materials[slot].HasColor(color)) continue;
                        var value = materials[slot].GetColor(color).linear * exposure;
                        value.a = materials[slot].GetColor(color).a;
                        block.SetColor(color, value.gamma);
                    }
                    item.SetPropertyBlock(block, slot);
                }
            }
        }
    }
}
