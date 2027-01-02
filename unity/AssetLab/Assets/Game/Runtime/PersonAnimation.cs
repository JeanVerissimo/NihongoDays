using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

namespace NihongoDays.Game
{
    /// <summary>Plays the animations of one person and blends smoothly from one to the next.</summary>
    sealed class PersonAnimation : IDisposable
    {
        const float FadeSeconds = 0.35f;

        readonly Dictionary<string, int> moves = new();
        readonly List<AnimationClipPlayable> clips = new();
        readonly PlayableGraph graph;
        readonly AnimationMixerPlayable mixer;
        int current = -1;

        public PersonAnimation(Animator animator, IReadOnlyList<PersonAsset.Move> source)
        {
            graph = PlayableGraph.Create(animator.name);
            graph.SetTimeUpdateMode(DirectorUpdateMode.GameTime);
            mixer = AnimationMixerPlayable.Create(graph, source.Count);
            for (var i = 0; i < source.Count; i++)
            {
                var clip = AnimationClipPlayable.Create(graph, source[i].clip);
                graph.Connect(clip, 0, mixer, i);
                clips.Add(clip);
                moves.Add(source[i].name, i);
            }
            AnimationPlayableOutput.Create(graph, "Body", animator).SetSourcePlayable(mixer);
            graph.Play();
        }

        public bool Has(string move) => moves.ContainsKey(move);

        public float Length(string move) => clips[moves[move]].GetAnimationClip().length;

        public void Play(string move)
        {
            var next = moves[move];
            if (next == current) return;
            if (mixer.GetInputWeight(next) <= 0f) clips[next].SetTime(0d); // Never jumps while it can still be seen.
            if (current < 0) mixer.SetInputWeight(next, 1f);
            current = next;
        }

        /// <summary>Starts at another point, so that people beside each other do not move together.</summary>
        public void Shift(float seconds) => clips[current].SetTime(seconds);

        public void Update(float seconds)
        {
            var others = 1f - mixer.GetInputWeight(current);
            if (others <= 0f) return;
            var left = Mathf.Max(0f, others - seconds / FadeSeconds);
            for (var i = 0; i < clips.Count; i++) mixer.SetInputWeight(i, i == current ? 1f - left : mixer.GetInputWeight(i) * left / others);
        }

        public void Dispose()
        {
            if (graph.IsValid()) graph.Destroy();
        }
    }
}
