using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace NihongoDays.Game
{
    /// <summary>Gives the player the same picture as the approved test cameras of the places.</summary>
    static class PlayerCamera
    {
        public static void Prepare(Camera camera)
        {
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.nearClipPlane = 0.05f;
            camera.fieldOfView = 60f;
            camera.GetUniversalAdditionalCameraData().renderPostProcessing = true;
            camera.gameObject.AddComponent<AudioListener>();
        }
    }
}
