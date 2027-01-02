using System;
using System.Collections.Generic;

namespace NihongoDays.Game.Core
{
    /// <summary>
    /// The texts of the base language, found by ID. A text that is missing in the chosen
    /// language appears in English, and a text that is missing everywhere shows its ID.
    /// </summary>
    public sealed class Texts
    {
        readonly Dictionary<string, object> chosen;
        readonly Dictionary<string, object> fallback;

        public Texts(Dictionary<string, object> chosen, Dictionary<string, object> fallback)
        {
            this.chosen = chosen;
            this.fallback = fallback;
        }

        /// <summary>Called with the ID of every text that the chosen language does not have.</summary>
        public event Action<string> Missing;

        public string this[string id]
        {
            get
            {
                if (chosen.TryGetValue(id, out var value) && value is string text) return text;
                Missing?.Invoke(id);
                return fallback.TryGetValue(id, out value) && value is string english ? english : id;
            }
        }

        /// <summary>Fills one {name} in a text, so that each language can choose where it stands.</summary>
        public string With(string id, string name, string value) => this[id].Replace("{" + name + "}", value);
    }
}
