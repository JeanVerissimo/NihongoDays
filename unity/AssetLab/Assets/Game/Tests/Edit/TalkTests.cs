using System;
using System.Collections.Generic;
using System.Linq;
using NihongoDays.Game.Core;
using NUnit.Framework;
using UnityEngine;

namespace NihongoDays.Game.Tests
{
    public sealed class TalkTests
    {
        const string Line = "{\"line\": \"a\", \"who\": \"x\", \"kind\": \"learning\"}";

        static Conversation Read(params string[] steps) =>
            Conversation.Read("talk", (List<object>)Json.Object("{\"steps\": [" + string.Join(",", steps) + "]}")["steps"]);

        static ConversationRun Run(params string[] steps) => new(Read(steps), new System.Random(1));

        [Test]
        public void WrongAnswersAreTriedAgain()
        {
            var run = Run(Line, "{\"answers\": [\"good\", \"bad\"], \"right\": \"good\"}", Line);
            Assert.That(run.Line.Id, Is.EqualTo("a"));
            run.Next();
            Assert.That(run.Answers, Is.EquivalentTo(new[] { "good", "bad" }));
            run.Next(); // A question cannot be skipped.
            Assert.That(run.Question, Is.Not.Null);
            Assert.That(run.Answer("bad"), Is.False);
            Assert.That(run.WasWrong("bad"), Is.True);
            Assert.That(run.Answer("good"), Is.True);
            Assert.That(run.Results["good"], Is.False);
            run.Next();
            Assert.That(run.Ended, Is.True);
        }

        [Test]
        public void OneMistakeCountsForTheWholeConversation()
        {
            const string question = "{\"answers\": [\"good\", \"bad\"], \"right\": \"good\"}";
            var run = Run(Line, question, question);
            run.Next();
            run.Answer("bad");
            run.Answer("good");
            run.Answer("good");
            Assert.That(run.Results["good"], Is.False);
        }

        [Test]
        public void RepeatingIsNotAResult()
        {
            var run = Run(Line, "{\"answers\": [\"good\"], \"right\": \"good\"}");
            run.Next();
            run.Answer("good");
            Assert.That(run.Ended, Is.True);
            Assert.That(run.Results, Is.Empty);
        }

        [Test]
        public void AnswersChangeTheirOrder()
        {
            var first = Enumerable.Range(0, 30).Select(seed =>
            {
                var run = new ConversationRun(Read(Line, "{\"answers\": [\"a\", \"b\", \"c\"], \"right\": \"a\"}"), new System.Random(seed));
                run.Next();
                return run.Answers[0];
            }).Distinct();
            Assert.That(first, Is.EquivalentTo(new[] { "a", "b", "c" }));
        }

        [TestCase("{\"answers\": [\"a\"], \"right\": \"a\"}", "starts with a line")]
        [TestCase(Line + ",{\"answers\": [\"a\", \"b\"], \"right\": \"c\"}", "must be one of the answers")]
        [TestCase(Line + ",{\"answers\": [], \"right\": \"c\"}", "one to four")]
        [TestCase(Line + ",{}", "a line or answers")]
        [TestCase("{\"line\": \"a\", \"who\": \"x\", \"kind\": \"song\"}", "unknown kind")]
        public void BrokenConversationsAreRefused(string steps, string problem) =>
            Assert.That(Assert.Throws<FormatException>(() => Read(steps)).Message, Does.Contain(problem));

        [Test]
        public void TextsCanDependOnTheGender()
        {
            var language = Json.Object("{\"thanks\": {\"girl\": \"Obrigada!\", \"boy\": \"Obrigado!\", \"neutral\": \"Valeu!\"}, \"part\": {\"neutral\": \"x\"}}");
            var texts = new Texts(language, language);
            Assert.That(texts["thanks"], Is.EqualTo("Valeu!"));
            texts.Gender = "girl";
            Assert.That(texts["thanks"], Is.EqualTo("Obrigada!"));
            Assert.That(texts["part"], Is.EqualTo("x"));
            texts.Gender = "boy";
            Assert.That(texts["thanks"], Is.EqualTo("Obrigado!"));
        }

        [Test]
        public void TestLanguageIsLongerAndKeepsNames()
        {
            var text = TestLanguage.Change("Go to: {place} おはよう");
            Assert.That(text, Does.Contain("{place}").And.Contain("おはよう").And.Not.Contain("Go"));
            Assert.That(text.Length, Is.GreaterThanOrEqualTo("Go to: {place} おはよう".Length * 1.4f));
        }

        [Test]
        public void EverythingInDayOneExists()
        {
            var day = DayContent.Read(GameContent.Read("days/day_01"));
            var people = PersonEntry.Read(GameContent.Read("people"));
            var japanese = GameContent.Japanese();
            var texts = GameContent.Texts("en");
            texts.Missing += id => Assert.Fail("missing text " + id);
            foreach (var person in people.Values) Assert.That(texts[person.NameId], Is.Not.Empty);
            foreach (var step in day.Conversations.Values.SelectMany(c => c.Steps))
                if (step is Conversation.Line line)
                {
                    Assert.That(people.ContainsKey(line.Who), line.Who);
                    if (line.Move != null) Assert.That(people[line.Who].Moves.ContainsKey(line.Move), line.Move);
                    Assert.That(japanese.Text(line.Id) + texts[line.Id], Is.Not.Empty);
                }
                else
                    foreach (var answer in ((Conversation.Question)step).Answers)
                        Assert.That(japanese.Text(answer) + texts["expression." + answer] + texts["hint." + answer], Is.Not.Empty);
        }

        [Test]
        public void GoalsFollowEachOther()
        {
            var goals = new GoalList(new[]
            {
                new Goal { Id = "go", Place = "b" }, new Goal { Id = "first", Place = "b", Talk = "x" }, new Goal { Id = "second", Place = "b", Talk = "y" }
            });
            Assert.That(goals.Check("a", new string[0]), Is.False);
            Assert.That(goals.Check("b", new string[0]), Is.True);
            Assert.That(goals.Current.Id, Is.EqualTo("first"));
            Assert.That(goals.Check("a", new[] { "y" }), Is.False);
            Assert.That(goals.Check("a", new[] { "y", "x" }), Is.True, "a talk that was finished early counts");
            Assert.That(goals.Current, Is.Null);
        }

        [Test]
        public void TheWayToAGoalIsFound()
        {
            var map = PlaceMap.Read(GameContent.Read("places"));
            Assert.That(map.NextOnTheWay("home.bedroom", "school.courtyard"), Is.EqualTo("school.courtyard"));
            Assert.That(map.NextOnTheWay("home.bedroom", "school.classroom"), Is.EqualTo("school.courtyard"));
            Assert.That(map.NextOnTheWay("school.courtyard", "school.classroom"), Is.EqualTo("school.corridor"));
            Assert.That(map.NextOnTheWay("school.library", "school.library"), Is.Null);
        }

        static readonly Rect Area = new(36f, 126f, 1848f, 700f);

        [TestCase(1100f, true)]
        [TestCase(300f, false)]
        [TestCase(1700f, true)]
        public void BubbleStandsBesideTheFace(float x, bool left)
        {
            var place = BubblePlace.Find(new Vector2(600f, 260f), new Vector2(x, 400f), 200f, Area);
            Assert.That(place.OnLeft, Is.EqualTo(left));
            Assert.That(left ? place.Box.xMax <= x - 200f : place.Box.xMin >= x + 200f);
        }

        [Test]
        public void BubbleNeverLeavesTheScreen([Values(-500f, 0f, 960f, 1920f, 2500f)] float x, [Values(-300f, 500f, 1500f)] float y)
        {
            var box = BubblePlace.Find(new Vector2(660f, 400f), new Vector2(x, y), 200f, Area).Box;
            Assert.That(box.xMin >= Area.xMin && box.xMax <= Area.xMax && box.yMin >= Area.yMin && box.yMax <= Area.yMax, box.ToString());
        }
    }
}
