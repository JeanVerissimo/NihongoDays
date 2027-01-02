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

        /// <summary>"girl", "boy" or "neutral". Some languages need different words for each.</summary>
        public string Gender { get; set; } = "neutral";

        public string this[string id]
        {
            get
            {
                if (Find(chosen, id) is { } text) return text;
                Missing?.Invoke(id);
                return Find(fallback, id) ?? id;
            }
        }

        /// <summary>A text is either one string for everyone, or one version for each gender.</summary>
        string Find(Dictionary<string, object> language, string id)
        {
            if (!language.TryGetValue(id, out var value)) return null;
            if (value is not Dictionary<string, object> versions) return value as string;
            return (versions.TryGetValue(Gender, out var version) || versions.TryGetValue("neutral", out version) ? version : null) as string;
        }

        /// <summary>Fills one {name} in a text, so that each language can choose where it stands.</summary>
        public string With(string id, string name, string value) => this[id].Replace("{" + name + "}", value);
    }
}
