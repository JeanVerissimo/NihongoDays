using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace NihongoDays.Game.Core
{
    /// <summary>
    /// Reads JSON into dictionaries, lists, strings, doubles, bools and null.
    /// Unity's own reader cannot read files whose keys are IDs, such as the language files.
    /// </summary>
    public sealed class Json
    {
        readonly string text;
        int at;

        Json(string text) => this.text = text;

        public static Dictionary<string, object> Object(string text)
        {
            var reader = new Json(text);
            var value = reader.Value();
            reader.Space();
            if (reader.at < text.Length) throw reader.Error("text after the end");
            return value as Dictionary<string, object> ?? throw new FormatException("JSON: the file must hold an object");
        }

        object Value()
        {
            Space();
            switch (Peek())
            {
                case '{': return Members();
                case '[': return Items();
                case '"': return String();
                case 't': return Word("true", true);
                case 'f': return Word("false", false);
                case 'n': return Word("null", null);
                default: return Number();
            }
        }

        Dictionary<string, object> Members()
        {
            var members = new Dictionary<string, object>();
            at++;
            if (Closes('}')) return members;
            do
            {
                Space();
                var key = String();
                Expect(':');
                if (members.ContainsKey(key)) throw Error($"the key \"{key}\" appears twice");
                members.Add(key, Value());
            } while (Continues('}'));
            return members;
        }

        List<object> Items()
        {
            var items = new List<object>();
            at++;
            if (Closes(']')) return items;
            do items.Add(Value()); while (Continues(']'));
            return items;
        }

        string String()
        {
            if (Peek() != '"') throw Error("expected a text in quotes");
            at++;
            var result = new StringBuilder();
            while (Peek() != '"')
            {
                var c = text[at++];
                if (c != '\\')
                {
                    result.Append(c);
                    continue;
                }
                c = Peek();
                at++;
                switch (c)
                {
                    case 'n': result.Append('\n'); break;
                    case 't': result.Append('\t'); break;
                    case 'r': result.Append('\r'); break;
                    case 'b': result.Append('\b'); break;
                    case 'f': result.Append('\f'); break;
                    case '"': case '\\': case '/': result.Append(c); break;
                    case 'u':
                        if (at + 4 > text.Length || !ushort.TryParse(text.Substring(at, 4), NumberStyles.AllowHexSpecifier, CultureInfo.InvariantCulture, out var code))
                            throw Error("bad \\u code");
                        result.Append((char)code);
                        at += 4;
                        break;
                    default: throw Error($"unknown escape \\{c}");
                }
            }
            at++;
            return result.ToString();
        }

        double Number()
        {
            var start = at;
            while (at < text.Length && "+-.0123456789eE".IndexOf(text[at]) >= 0) at++;
            if (double.TryParse(text.Substring(start, at - start), NumberStyles.Float, CultureInfo.InvariantCulture, out var number)) return number;
            throw Error("expected a value");
        }

        object Word(string word, object value)
        {
            if (string.CompareOrdinal(text, at, word, 0, word.Length) != 0) throw Error("expected a value");
            at += word.Length;
            return value;
        }

        bool Closes(char end)
        {
            Space();
            if (Peek() != end) return false;
            at++;
            return true;
        }

        bool Continues(char end)
        {
            if (Closes(end)) return false;
            Expect(',');
            return true;
        }

        void Expect(char c)
        {
            Space();
            if (Peek() != c) throw Error($"expected {c}");
            at++;
        }

        void Space()
        {
            while (at < text.Length && (char.IsWhiteSpace(text[at]) || text[at] == '\uFEFF')) at++;
        }

        char Peek() => at < text.Length ? text[at] : throw Error("the file ends too early");

        FormatException Error(string problem)
        {
            var line = 1;
            for (var i = 0; i < at && i < text.Length; i++) if (text[i] == '\n') line++;
            return new FormatException($"JSON line {line}: {problem}");
        }
    }
}
