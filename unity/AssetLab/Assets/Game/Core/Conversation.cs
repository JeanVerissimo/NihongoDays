using System;
using System.Collections.Generic;
using System.Linq;

namespace NihongoDays.Game.Core
{
    /// <summary>Lines and questions in a fixed order. It holds only IDs, because the texts are in the language files.</summary>
    public sealed class Conversation
    {
        public abstract class Step { }

        public sealed class Line : Step
        {
            /// <summary>ID of the Japanese text, of its translation and later of its audio.</summary>
            public string Id;
            public string Who;
            /// <summary>True: Japanese to learn, shown large. False: an explanation, with the base language large.</summary>
            public bool Learning;
            public string Face;
            /// <summary>A movement such as a wave, or null.</summary>
            public string Move;
        }

        public sealed class Question : Step
        {
            /// <summary>ID of a short text about the situation, or null.</summary>
            public string Situation;
            /// <summary>Expressions to choose from. With only one, the player repeats it.</summary>
            public List<string> Answers;
            public string Right;
        }

        public string Id { get; private set; }
        public IReadOnlyList<Step> Steps { get; private set; }

        public static Conversation Read(string id, List<object> source)
        {
            var steps = source.Cast<Dictionary<string, object>>().Select(s => ReadStep(id, s)).ToList();
            if (steps.Count == 0 || steps[0] is not Line) throw new FormatException($"{id}: a conversation starts with a line");
            return new Conversation { Id = id, Steps = steps };
        }

        static Step ReadStep(string id, Dictionary<string, object> source)
        {
            string Text(string key) => source.TryGetValue(key, out var value) ? (string)value : null;

            if (source.ContainsKey("line"))
            {
                var kind = Text("kind");
                if (kind != "learning" && kind != "explanation") throw new FormatException($"{id}: {Text("line")} has the unknown kind {kind}");
                return new Line { Id = Text("line"), Who = Text("who"), Learning = kind == "learning", Face = Text("face") ?? "neutral", Move = Text("move") };
            }
            if (!source.ContainsKey("answers")) throw new FormatException($"{id}: a step needs a line or answers");
            var question = new Question
            {
                Situation = Text("situation"),
                Answers = ((List<object>)source["answers"]).Cast<string>().ToList(),
                Right = Text("right")
            };
            if (question.Answers.Count is < 1 or > 4) throw new FormatException($"{id}: a question has one to four answers");
            if (question.Answers.Count(a => a == question.Right) != 1) throw new FormatException($"{id}: {question.Right} must be one of the answers, once");
            return question;
        }
    }

    /// <summary>One conversation while it takes place. A wrong answer never ends it: the player tries again.</summary>
    public sealed class ConversationRun
    {
        readonly Conversation conversation;
        readonly Random random;
        readonly HashSet<string> wrong = new();
        readonly Dictionary<string, bool> results = new();
        int at = -1;

        public ConversationRun(Conversation conversation, Random random)
        {
            this.conversation = conversation;
            this.random = random;
            Advance();
        }

        public bool Ended => at >= conversation.Steps.Count;
        public Conversation.Line Line => Ended ? null : conversation.Steps[at] as Conversation.Line;
        public Conversation.Question Question => Ended ? null : conversation.Steps[at] as Conversation.Question;
        /// <summary>The answers of the current question in the order on the screen.</summary>
        public IReadOnlyList<string> Answers { get; private set; } = Array.Empty<string>();
        /// <summary>For each expression that was asked: was it right on the first try?</summary>
        public IReadOnlyDictionary<string, bool> Results => results;

        public bool WasWrong(string answer) => wrong.Contains(answer);

        /// <summary>Goes on after a line. A question waits for its answer instead.</summary>
        public void Next()
        {
            if (Line != null) Advance();
        }

        /// <summary>Returns true and goes on if the answer is right.</summary>
        public bool Answer(string answer)
        {
            var question = Question ?? throw new InvalidOperationException("nothing was asked");
            if (answer != question.Right)
            {
                wrong.Add(answer);
                return false;
            }
            if (question.Answers.Count > 1) // Repeating shows nothing about what the player knows.
                results[question.Right] = wrong.Count == 0 && (!results.TryGetValue(question.Right, out var before) || before);
            Advance();
            return true;
        }

        void Advance()
        {
            at++;
            wrong.Clear();
            if (Question != null) Answers = Question.Answers.OrderBy(_ => random.Next()).ToList();
        }
    }
}
