using System.Collections.Generic;
using System.Linq;
using System.Text;

namespace NihongoDays.Game.Core
{
    /// <summary>
    /// An artificial language made from the English texts: accented and 40% longer.
    /// A text that stays plain English on the screen is written in the code by mistake,
    /// and a panel that is too small for a longer language shows it at once.
    /// </summary>
    public static class TestLanguage
    {
        public const string Id = "test";
        const string Plain = "aeioucnAEIOUCN", Accented = "ãéíõúçñÃÉÍÕÚÇÑ";

        public static Dictionary<string, object> From(Dictionary<string, object> english) => english.ToDictionary(t => t.Key, t => Change(t.Value));

        static object Change(object value) => value switch
        {
            string text => Change(text),
            Dictionary<string, object> versions => From(versions),
            _ => value
        };

        public static string Change(string text)
        {
            var result = new StringBuilder("[");
            var inName = false; // {names} are filled in later and must stay as they are.
            foreach (var c in text)
            {
                if (c == '{') inName = true;
                var index = inName ? -1 : Plain.IndexOf(c);
                result.Append(index < 0 ? c : Accented[index]);
                if (c == '}') inName = false;
            }
            for (var extra = (text.Length * 2 + 4) / 5; extra > 0; extra -= 4) result.Append(" ~~~".Substring(0, System.Math.Min(4, extra)));
            return result.Append(']').ToString();
        }
    }
}
