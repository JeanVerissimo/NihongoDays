using System;
using System.Collections.Generic;
using System.Linq;

namespace NihongoDays.Game.Core
{
    /// <summary>One thing that the player has to do next: reach a place, or finish a talk.</summary>
    public sealed class Goal
    {
        /// <summary>ID of the text that tells the player what to do.</summary>
        public string Id;
        /// <summary>Where it happens.</summary>
        public string Place;
        /// <summary>The conversation to finish, or null if it is enough to be in the place.</summary>
        public string Talk;
    }

    /// <summary>The goals of a day in their order. A goal that was already reached earlier is passed over.</summary>
    public sealed class GoalList
    {
        readonly IReadOnlyList<Goal> goals;
        int at;

        public GoalList(IReadOnlyList<Goal> goals) => this.goals = goals;

        /// <summary>Null when everything is done.</summary>
        public Goal Current => at < goals.Count ? goals[at] : null;

        /// <summary>Returns true if the current goal has changed.</summary>
        public bool Check(string place, ICollection<string> finishedTalks)
        {
            var before = at;
            while (Current != null && (Current.Talk != null ? finishedTalks.Contains(Current.Talk) : Current.Place == place)) at++;
            return at != before;
        }

        public static List<Goal> Read(List<object> source) => source.Cast<Dictionary<string, object>>().Select(g => new Goal
        {
            Id = (string)g["goal"],
            Place = (string)g["place"],
            Talk = g.TryGetValue("talk", out var talk) ? (string)talk : null
        }).ToList();
    }
}
