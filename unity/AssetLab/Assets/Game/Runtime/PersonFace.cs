using System.Collections.Generic;
using UnityEngine;
using UniVRM10;

namespace NihongoDays.Game
{
    /// <summary>Changes the expression slowly and blinks.</summary>
    sealed class PersonFace
    {
        const float ChangePerSecond = 4f, Strength = 0.75f, BlinkSeconds = 0.16f;

        static readonly Dictionary<string, ExpressionKey> Faces = new()
        {
            ["happy"] = ExpressionKey.Happy,
            ["relaxed"] = ExpressionKey.Relaxed,
            ["surprised"] = ExpressionKey.Surprised,
            ["sad"] = ExpressionKey.Sad,
            ["angry"] = ExpressionKey.Angry
        };

        readonly Vrm10RuntimeExpression expression;
        string face = "neutral";
        float nextBlink = 1f;

        public PersonFace(Vrm10RuntimeExpression expression) => this.expression = expression;

        /// <summary>How far the eyes are closed now, from 0 to 1.</summary>
        public float Blink { get; private set; }

        public static bool Knows(string face) => face == "neutral" || Faces.ContainsKey(face);

        public void Show(string next) => face = next;

        public void Update(float seconds)
        {
            var mood = 0f;
            foreach (var (name, key) in Faces)
            {
                var weight = Mathf.MoveTowards(expression.GetWeight(key), name == face ? Strength : 0f, ChangePerSecond * seconds);
                expression.SetWeight(key, weight);
                mood = Mathf.Max(mood, weight);
            }

            nextBlink -= seconds;
            if (nextBlink < -BlinkSeconds) nextBlink = Random.Range(2f, 5.5f);
            Blink = nextBlink < 0f ? Mathf.Sin(-nextBlink / BlinkSeconds * Mathf.PI) : 0f;
            expression.SetWeight(ExpressionKey.Blink, Blink * (1f - 0.5f * mood)); // A smile already closes the eyes a little.
        }
    }
}
