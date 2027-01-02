using System;
using System.Collections.Generic;
using UnityEngine;

namespace NihongoDays.Game
{
    /// <summary>
    /// The model and the animations of one person, made by "Nihongo Days/Prepare People" from people.json.
    /// It is a local file like the characters, so a fresh clone has nobody in its places.
    /// </summary>
    public sealed class PersonAsset : ScriptableObject
    {
        [Serializable]
        public struct Move
        {
            public string name;
            public AnimationClip clip;
        }

        public GameObject model;
        public List<Move> moves = new();

        public static string PathOf(string person) => "People/" + person;
    }
}
