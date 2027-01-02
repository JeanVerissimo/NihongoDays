using System.Collections.Generic;
using System.Linq;
using NihongoDays.Game.Core;
using UnityEngine;

namespace NihongoDays.Game
{
    /// <summary>Opens the files in Resources/Content.</summary>
    public static class GameContent
    {
        const string English = "en";
        static readonly string[] LanguageFiles = { "interface", "expressions", "day_01" };

        public static string Read(string name) => Resources.Load<TextAsset>("Content/" + name).text;

        /// <summary>The ID of each base language, and its own name for the player.</summary>
        public static Dictionary<string, string> Languages() => Json.Object(Read("languages/languages")).ToDictionary(l => l.Key, l => (string)l.Value);

        public static Texts Texts(string language)
        {
            var english = Merge(LanguageFiles.Select(f => $"languages/{English}/{f}"));
            if (language == English) return new Texts(english, english);
            if (language == TestLanguage.Id) return new Texts(TestLanguage.From(english), english);
            return new Texts(Merge(LanguageFiles.Select(f => $"languages/{language}/{f}")), english);
        }

        public static Japanese Japanese() => new(Merge(new[] { "japanese/expressions", "japanese/day_01" }));

        /// <summary>A missing file counts as empty, so an unfinished language still works.</summary>
        static Dictionary<string, object> Merge(IEnumerable<string> names)
        {
            var all = new Dictionary<string, object>();
            foreach (var name in names)
            {
                var file = Resources.Load<TextAsset>("Content/" + name);
                if (file == null) continue;
                foreach (var entry in Json.Object(file.text)) all.Add(entry.Key, entry.Value);
            }
            return all;
        }
    }
}
