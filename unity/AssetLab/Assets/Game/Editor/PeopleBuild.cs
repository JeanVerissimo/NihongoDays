using System;
using System.IO;
using System.Linq;
using NihongoDays.Game.Core;
using UnityEditor;
using UnityEngine;

namespace NihongoDays.Game.Editor
{
    /// <summary>Connects each person of people.json with the model and the animations, so that the game can load one person at a time.</summary>
    public static class PeopleBuild
    {
        const string Characters = "Assets/Art/Characters";
        public const string Output = Characters + "/Resources/People";

        [MenuItem("Nihongo Days/Prepare People")]
        public static void Build()
        {
            Directory.CreateDirectory(Output);
            AssetDatabase.Refresh();
            foreach (var person in PersonEntry.Read(GameContent.Read("people")).Values)
            {
                var path = $"{Output}/{person.Id}.asset";
                var asset = AssetDatabase.LoadAssetAtPath<PersonAsset>(path);
                if (asset == null)
                {
                    asset = ScriptableObject.CreateInstance<PersonAsset>();
                    AssetDatabase.CreateAsset(asset, path);
                }
                var model = Directory.GetFiles(Characters, person.Model + ".vrm", SearchOption.AllDirectories).SingleOrDefault()
                    ?? throw new FileNotFoundException($"{person.Id}: there is no model {person.Model}");
                asset.model = Load<GameObject>(model.Replace('\\', '/'));
                asset.moves = person.Moves.Select(m => new PersonAsset.Move { name = m.Key, clip = Load<AnimationClip>($"{Characters}/Animations/{m.Value}.anim") }).ToList();
                EditorUtility.SetDirty(asset);
            }
            AssetDatabase.SaveAssets();
        }

        static T Load<T>(string path) where T : UnityEngine.Object
        {
            var asset = AssetDatabase.LoadAssetAtPath<T>(path);
            return asset != null ? asset : throw new InvalidOperationException($"{path} could not be loaded");
        }
    }
}
