using UnityEditor;
using UnityEngine;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>
    /// Imports a character file a second time when its first import fails.
    /// In the first import of the whole project, UniVRM can read a character
    /// before its shader is ready, and the character would stay empty.
    /// </summary>
    sealed class VrmImportRetry : AssetPostprocessor
    {
        static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] moved, string[] movedFrom)
        {
            foreach (var path in imported)
            {
                // The UniVRM package folder also ends with ".vrm".
                if (!path.StartsWith("Assets/", System.StringComparison.Ordinal)) continue;
                if (!path.EndsWith(".vrm", System.StringComparison.OrdinalIgnoreCase)) continue;
                if (AssetDatabase.LoadAssetAtPath<GameObject>(path) != null) continue;

                // Only once per session, so a file that is really broken does not loop.
                var key = "NihongoDays.VrmImportRetry." + path;
                if (SessionState.GetBool(key, false)) continue;
                SessionState.SetBool(key, true);
                AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
                var loaded = AssetDatabase.LoadAssetAtPath<GameObject>(path) != null;
                if (loaded) Debug.Log($"Imported {path} again after its first import failed.");
                else Debug.LogError($"{path} could not be imported.");
            }
        }
    }
}
