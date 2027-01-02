using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using NihongoDays.Game.Core;
using NihongoDays.Tooling;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace NihongoDays.Game
{
    /// <summary>Loads the scene of one place beside the game scene, and removes the place before it.</summary>
    public sealed class PlaceLoader
    {
        readonly Dictionary<string, EnvironmentAnchor> anchors = new();
        Scene scene;

        public PlaceMap.Place Current { get; private set; }
        /// <summary>The color behind everything, such as the sky in a window.</summary>
        public Color Background { get; private set; }
        /// <summary>Time the last change took, without the fade.</summary>
        public float Seconds { get; private set; }

        /// <summary>
        /// Where somebody looks who comes in through a door: in the direction of the picture camera
        /// at that door, which shows the place well, or else straight ahead.
        /// </summary>
        public Vector3 ViewFrom(Transform door)
        {
            var view = anchors.Values.Where(a => a.type == AnchorType.CAM && Vector3.Distance(a.transform.position, door.position) < 1.5f)
                .Select(a => a.transform.forward).FirstOrDefault();
            return view == default ? -door.forward : view;
        }

        public EnvironmentAnchor Anchor(string name) =>
            anchors.TryGetValue(name, out var anchor) ? anchor : throw new KeyNotFoundException($"{Current.Id} has no position {name}");

        public IEnumerator Load(PlaceMap.Place place)
        {
            var start = Time.realtimeSinceStartup;
            anchors.Clear();
            if (scene.IsValid()) yield return SceneManager.UnloadSceneAsync(scene);

            yield return Begin(place.Scene);
            scene = SceneManager.GetSceneByName(place.Scene);
            if (!scene.IsValid()) throw new InvalidOperationException($"{place.Id}: the scene {place.Scene} is missing. Rebuild the environments first");
            SceneManager.SetActiveScene(scene); // The ambient light comes from the active scene.
            LightProbes.Tetrahedralize(); // Needed for every scene that is loaded beside another one.

            foreach (var root in scene.GetRootGameObjects())
            {
                // Every place has a camera for pictures. The player has the only one that the game uses.
                foreach (var camera in root.GetComponentsInChildren<Camera>())
                {
                    Background = camera.backgroundColor;
                    camera.gameObject.SetActive(false);
                }
                foreach (var anchor in root.GetComponentsInChildren<EnvironmentAnchor>()) anchors.Add(anchor.name, anchor);
            }
            Current = place;
            yield return Resources.UnloadUnusedAssets();
            Seconds = Time.realtimeSinceStartup - start;
        }

        static AsyncOperation Begin(string name)
        {
#if UNITY_EDITOR
            // Works without a list of scenes in the build settings, because the places are not in Git.
            var path = $"Assets/Art/Environments/{name}/Generated/{name}.unity";
            return UnityEditor.SceneManagement.EditorSceneManager.LoadSceneAsyncInPlayMode(path, new LoadSceneParameters(LoadSceneMode.Additive));
#else
            return SceneManager.LoadSceneAsync(name, LoadSceneMode.Additive);
#endif
        }
    }
}
