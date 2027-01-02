using System;
using System.Collections.Generic;
using System.Linq;

namespace NihongoDays.Game.Core
{
    /// <summary>All places of the game and the doors between them, from places.json.</summary>
    public sealed class PlaceMap
    {
        public sealed class Place
        {
            public string Id;
            public string Scene;
            public readonly List<Door> Doors = new();

            /// <summary>ID of the text with the name of the place.</summary>
            public string NameId => "place." + Id;
        }

        public sealed class Door
        {
            /// <summary>Name of the interaction anchor in the place.</summary>
            public string Anchor;
            /// <summary>Empty when the door is always closed.</summary>
            public readonly List<Way> Ways = new();
        }

        /// <summary>One way through a door: the next place, and the door where the player arrives.</summary>
        public sealed class Way
        {
            public string Place;
            public string Door;
        }

        readonly Dictionary<string, Place> places = new();

        public IEnumerable<Place> Places => places.Values;
        public string Start { get; private set; }

        public Place this[string id] => places.TryGetValue(id, out var place) ? place : throw new KeyNotFoundException($"no place {id}");

        public static PlaceMap Read(string json)
        {
            var file = Json.Object(json);
            var map = new PlaceMap { Start = (string)file["start"] };
            foreach (var entry in (Dictionary<string, object>)file["places"])
            {
                var source = (Dictionary<string, object>)entry.Value;
                var place = new Place { Id = entry.Key, Scene = (string)source["scene"] };
                foreach (var item in (Dictionary<string, object>)source["doors"])
                {
                    var door = new Door { Anchor = item.Key };
                    foreach (var way in (Dictionary<string, object>)item.Value)
                        door.Ways.Add(new Way { Place = way.Key, Door = (string)way.Value });
                    place.Doors.Add(door);
                }
                map.places.Add(place.Id, place);
            }
            var problems = map.Problems().ToList();
            if (problems.Count > 0) throw new FormatException("places.json: " + string.Join("; ", problems));
            return map;
        }

        /// <summary>The next place on the shortest way to another place, or null if the player is there already.</summary>
        public string NextOnTheWay(string from, string to)
        {
            if (from == to) return null;
            // Searches backward from the goal, so that the first neighbor of the start that is found is the next step.
            var seen = new HashSet<string> { to };
            for (var open = new Queue<string>(seen); open.Count > 0;)
            {
                var place = open.Dequeue();
                foreach (var before in places.Values.Where(p => p.Doors.Any(d => d.Ways.Any(w => w.Place == place))))
                {
                    if (before.Id == from) return place;
                    if (seen.Add(before.Id)) open.Enqueue(before.Id);
                }
            }
            return null;
        }

        IEnumerable<string> Problems()
        {
            if (!places.ContainsKey(Start)) yield return $"the start {Start} does not exist";
            foreach (var place in places.Values)
            {
                if (place.Doors.All(d => d.Ways.Count == 0)) yield return $"{place.Id} has no way out";
                foreach (var way in place.Doors.SelectMany(d => d.Ways))
                {
                    if (!places.TryGetValue(way.Place, out var next)) yield return $"{place.Id} leads to {way.Place}, which does not exist";
                    else if (next.Doors.All(d => d.Anchor != way.Door)) yield return $"{way.Place} has no door {way.Door}";
                    else if (next.Doors.First(d => d.Anchor == way.Door).Ways.All(w => w.Place != place.Id))
                        yield return $"{way.Place}, {way.Door} does not lead back to {place.Id}";
                }
            }
        }
    }
}
