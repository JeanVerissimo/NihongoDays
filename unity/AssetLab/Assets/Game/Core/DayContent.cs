using System;
using System.Collections.Generic;
using System.Linq;

namespace NihongoDays.Game.Core
{
    /// <summary>The content of one day, from days/day_01.json.</summary>
    public sealed class DayContent
    {
        /// <summary>Somebody who stands at a position of a place.</summary>
        public sealed class Spot
        {
            public string Who, Place, Anchor, Conversation;
            /// <summary>A movement when the player comes into view, or null.</summary>
            public string Greeting;
        }

        public IReadOnlyList<Spot> People { get; private set; }
        public IReadOnlyList<Goal> Goals { get; private set; }
        public IReadOnlyDictionary<string, Conversation> Conversations { get; private set; }

        public static DayContent Read(string json)
        {
            var file = Json.Object(json);
            var day = new DayContent
            {
                People = ((List<object>)file["people"]).Cast<Dictionary<string, object>>().Select(s => new Spot
                {
                    Who = (string)s["who"],
                    Place = (string)s["place"],
                    Anchor = (string)s["at"],
                    Conversation = (string)s["conversation"],
                    Greeting = s.TryGetValue("greeting", out var move) ? (string)move : null
                }).ToList(),
                Goals = file.TryGetValue("goals", out var goals) ? GoalList.Read((List<object>)goals) : new List<Goal>(),
                Conversations = ((Dictionary<string, object>)file["conversations"]).ToDictionary(c => c.Key, c => Conversation.Read(c.Key, (List<object>)c.Value))
            };
            foreach (var spot in day.People)
                if (!day.Conversations.ContainsKey(spot.Conversation)) throw new FormatException($"{spot.Who} needs the missing conversation {spot.Conversation}");
            foreach (var goal in day.Goals)
                if (goal.Talk != null && !day.People.Any(p => p.Conversation == goal.Talk && p.Place == goal.Place)) throw new FormatException($"{goal.Id}: nobody in {goal.Place} has the conversation {goal.Talk}");
            return day;
        }
    }

    /// <summary>The model and the movements of one person, from people.json.</summary>
    public sealed class PersonEntry
    {
        public string Id, Model;
        /// <summary>Name of the movement, such as "wave", and the animation that shows it.</summary>
        public Dictionary<string, string> Moves;

        public string NameId => "person." + Id;

        public static Dictionary<string, PersonEntry> Read(string json) => Json.Object(json).ToDictionary(p => p.Key, p =>
        {
            var source = (Dictionary<string, object>)p.Value;
            return new PersonEntry
            {
                Id = p.Key,
                Model = (string)source["model"],
                Moves = ((Dictionary<string, object>)source["moves"]).ToDictionary(m => m.Key, m => (string)m.Value)
            };
        });
    }

    /// <summary>Japanese text, and how it is read in Latin letters. It is the same for every base language.</summary>
    public sealed class Japanese
    {
        readonly Dictionary<string, object> all;

        public Japanese(Dictionary<string, object> all) => this.all = all;

        public string Text(string id) => Field(id, "text") ?? throw new KeyNotFoundException($"no Japanese text {id}");

        /// <summary>Null for explanations, which the player does not have to read.</summary>
        public string Romaji(string id) => Field(id, "romaji");

        string Field(string id, string name) =>
            all.TryGetValue(id, out var entry) && ((Dictionary<string, object>)entry).TryGetValue(name, out var value) ? (string)value : null;
    }
}
