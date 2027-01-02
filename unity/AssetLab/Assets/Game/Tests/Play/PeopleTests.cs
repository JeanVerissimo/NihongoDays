#if UNITY_EDITOR
using System.Collections;
using System.IO;
using System.Linq;
using NihongoDays.Game.Core;
using NUnit.Framework;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using UnityEngine.UIElements;

namespace NihongoDays.Game.PlayTests
{
    /// <summary>A robot player that talks to people. Characters and places are local files, so a fresh clone skips this.</summary>
    public sealed class PeopleTests
    {
        GameFlow game;

        [UnitySetUp]
        public IEnumerator Open()
        {
            if (!File.Exists("Assets/Art/Characters/Resources/People/haruka.asset")) Assert.Ignore("The characters are local files.");
            yield return EditorSceneManager.LoadSceneAsyncInPlayMode("Assets/Game/Scenes/Game.unity", new LoadSceneParameters(LoadSceneMode.Single));
            game = Object.FindAnyObjectByType<GameFlow>();
            yield return Ready();
        }


        IEnumerator Ready()
        {
            yield return null;
            while (game.Busy) yield return null;
        }

        static IEnumerator Wait(float seconds)
        {
            for (var end = Time.time + seconds; Time.time < end;) yield return null;
        }

        IEnumerator Visit(string place)
        {
            game.Go(new PlaceMap.Way { Place = place, Door = game.Map[place].Doors[0].Anchor });
            yield return Ready();
        }

        /// <summary>Stands in front of somebody, at an angle around them.</summary>
        void StandAt(Person person, float distance, float angle)
        {
            var way = Quaternion.AngleAxis(angle, Vector3.up) * person.transform.forward;
            game.Player.Place(person.transform.position + way * distance, -way);
        }

        void StartTalk(string who) => game.Interactions.OfType<PersonInteraction>().Single(p => p.Person.Id == who).Use();

        void CheckBubble(string where)
        {
            var view = game.Talk.View;
            var eyes = game.Player.Eyes;
            var root = Object.FindAnyObjectByType<UIDocument>().rootVisualElement;
            var middle = RuntimePanelUtils.CameraTransformWorldToPanel(root.panel, game.Talk.Speaker.Face, eyes);
            var side = RuntimePanelUtils.CameraTransformWorldToPanel(root.panel, game.Talk.Speaker.Face + eyes.transform.right * 0.13f, eyes);
            var size = Vector2.Distance(middle, side);
            var face = new Rect(middle.x - size, middle.y - size, size * 2f, size * 2f);
            var screen = root.worldBound;
            Assert.That(screen.Contains(view.Bubble.min) && screen.Contains(view.Bubble.max), $"{where}: the bubble {view.Bubble} leaves the screen {screen}");
            Assert.That(screen.Contains(middle), $"{where}: the face is not on the screen");
            Assert.That(view.Bubble.Overlaps(face), Is.False, $"{where}: the bubble {view.Bubble} covers the face {face}");
            if (view.Bar == Rect.zero) return;
            Assert.That(view.Bubble.Overlaps(view.Bar), Is.False, $"{where}: the bubble covers the answers");
            Assert.That(view.Bar.Overlaps(face), Is.False, $"{where}: the answers cover the face");
            Assert.That(root.Query(className: "answer").ToList().All(a => screen.Contains(a.worldBound.min) && screen.Contains(a.worldBound.max)), $"{where}: an answer leaves the screen");
        }

        [UnityTest, Timeout(120000)]
        public IEnumerator HarukaCanBeTalkedToUntilTheEnd([Values("en", TestLanguage.Id)] string language)
        {
            game.SetLanguage(language);
            yield return Visit("school.courtyard");
            var haruka = game.Person("haruka");
            StandAt(haruka, 1.5f, 20f);
            yield return null;
            var found = InteractionFinder.Find(game.Player.Eyes.transform, game.Interactions);
            Assert.That(found, Is.InstanceOf<PersonInteraction>());
            found.Use();
            var steps = 0;
            while (!game.Talk.Run.Ended)
            {
                yield return Wait(1f);
                CheckBubble($"step {++steps}");
                if (game.Talk.Asking) game.Talk.Answer(game.Talk.Run.Question.Right);
                else game.Talk.Next();
            }
            Assert.That(steps, Is.EqualTo(8));
            yield return Wait(1.5f);
            Assert.That(game.Talk.Active, Is.False);
        }

        [UnityTest]
        public IEnumerator AMistakeShowsAHintAndTheTalkGoesOn()
        {
            yield return Visit("school.corridor");
            StandAt(game.Person("mei"), 1.5f, 0f);
            StartTalk("mei");
            game.Talk.Next();
            yield return Wait(0.5f);
            game.Talk.Answer("jaa_mata");
            yield return Wait(0.5f);
            var root = Object.FindAnyObjectByType<UIDocument>().rootVisualElement;
            Assert.That(game.Talk.Asking, Is.True);
            Assert.That(root.Q<Label>(className: "bar-hint").text, Does.Contain(game.Texts["hint.hajimemashite"]));
            Assert.That(root.Query(className: "answer").ToList().Count(a => !a.enabledSelf), Is.EqualTo(1));
            CheckBubble("hint");
            game.Talk.Answer("hajimemashite");
            Assert.That(game.Talk.Asking, Is.False);
        }

        /// <summary>All positions where somebody talks in Day 1, with long texts and four answers.</summary>
        [UnityTest, Timeout(120000)]
        public IEnumerator BubblesFitInEveryTalkingPlace([Values(
            "haruka school.courtyard ANC_CHR_Gate_01", "hina school.courtyard ANC_CHR_Garden_01", "mei school.corridor ANC_CHR_ByWindow_01",
            "fujimura school.classroom ANC_CHR_Teacher_01", "shiori school.library ANC_CHR_Reader_01", "chizuru school.club ANC_CHR_Leader_01")] string spot,
            [Values(-45f, 0f, 45f)] float angle)
        {
            var (who, place, anchor) = (spot.Split(' ')[0], spot.Split(' ')[1], spot.Split(' ')[2]);
            game.SetLanguage(TestLanguage.Id);
            game.Day = DayContent.Read($@"{{ ""people"": [{{ ""who"": ""{who}"", ""place"": ""{place}"", ""at"": ""{anchor}"", ""conversation"": ""c"" }}],
                ""conversations"": {{ ""c"": [{{ ""line"": ""d01.a05"", ""who"": ""{who}"", ""kind"": ""explanation"" }}, {{ ""line"": ""d01.a04"", ""who"": ""{who}"", ""kind"": ""learning"" }},
                {{ ""answers"": [""yoroshiku_onegaishimasu"", ""ohayou_gozaimasu"", ""arigatou_gozaimasu"", ""hajimemashite""], ""right"": ""hajimemashite"" }}] }} }}");
            yield return Visit(place);
            StandAt(game.Person(who), 1.3f, angle);
            StartTalk(who);
            yield return Wait(1.3f);
            CheckBubble(spot + " explanation");
            game.Talk.Next();
            yield return Wait(0.3f);
            CheckBubble(spot + " learning");
            game.Talk.Next();
            yield return Wait(0.3f);
            CheckBubble(spot + " answers");
            game.Talk.Answer("ohayou_gozaimasu");
            yield return Wait(0.3f);
            CheckBubble(spot + " hint");
        }

        [UnityTest]
        public IEnumerator HarukaGreetsAtTheGate()
        {
            yield return Visit("school.courtyard"); // Arrives at the gate.
            var haruka = game.Person("haruka");
            yield return Wait(1f);
            Assert.That(Vector3.Angle(haruka.transform.forward, Vector3.ProjectOnPlane(game.Player.transform.position - haruka.transform.position, Vector3.up)), Is.LessThan(10f));
            Assert.That(haruka.Moving, Is.True, "she waves");

            // A player who walks around her is followed by the head only. The body stays still.
            yield return Wait(4f);
            var stands = haruka.transform.rotation;
            foreach (var angle in new[] { 40f, 90f, 180f })
            {
                StandAt(haruka, 2f, angle);
                yield return Wait(0.5f);
            }
            Assert.That(Quaternion.Angle(stands, haruka.transform.rotation), Is.LessThan(0.1f));
        }

        [UnityTest]
        public IEnumerator PeopleBlinkAndLookAtThePlayer()
        {
            yield return Visit("school.corridor");
            var mei = game.Person("mei");
            StandAt(mei, 1.6f, 40f); // On her right side.
            yield return Wait(1.5f);
            Assert.That(mei.Look.x, Is.InRange(25f, 55f));
            var blinked = false;
            for (var end = Time.time + 6.5f; Time.time < end && !blinked;)
            {
                blinked |= mei.Blink > 0.5f;
                yield return null;
            }
            Assert.That(blinked, Is.True);

            StandAt(mei, 1.3f, 170f);
            yield return Wait(1.5f);
            Assert.That(Mathf.Abs(mei.Look.x), Is.LessThan(5f), "nobody turns the head to the back");
            StartTalk("mei");
            yield return Wait(2.5f);
            Assert.That(Vector3.Angle(mei.transform.forward, game.Player.transform.position - mei.transform.position), Is.LessThan(40f), "she turns to the player");
        }

        [UnityTest]
        public IEnumerator GoalsAndSignsLeadThePlayer()
        {
            var root = Object.FindAnyObjectByType<UIDocument>().rootVisualElement;
            int Signs(string style) => root.Query(className: style).ToList().Count(s => s.resolvedStyle.display == DisplayStyle.Flex);
            string Goal() => root.Q<Label>(className: "goal-text").text;
            Assert.That(Goal(), Is.EqualTo(game.Texts["d01.goal.school"]));
            game.Player.Place(Vector3.ProjectOnPlane(game.Places.Anchor("ANC_INT_Door_01").transform.position, Vector3.up), game.Places.Anchor("ANC_INT_Door_01").transform.forward);
            yield return null;
            Assert.That(Signs("marker-goal"), Is.EqualTo(1), "the door to school has a star");

            yield return Visit("school.courtyard");
            yield return Wait(2f);
            Assert.That(Goal(), Is.EqualTo(game.Texts["d01.goal.haruka"]));
            StandAt(game.Person("haruka"), 1.5f, 0f);
            yield return null;
            Assert.That(Signs("marker-new"), Is.EqualTo(1));
            StartTalk("haruka");
            game.Talk.End(); // A talk that was not finished stays new.
            yield return null;
            Assert.That(Signs("marker-new"), Is.EqualTo(1));
            StartTalk("haruka");
            yield return null;
            Assert.That(root.Q(className: "goal").resolvedStyle.display, Is.EqualTo(DisplayStyle.None), "the window makes room for bubbles");
            while (!game.Talk.Run.Ended)
                if (game.Talk.Asking) game.Talk.Answer(game.Talk.Run.Question.Right);
                else game.Talk.Next();
            yield return Wait(0.5f);
            Assert.That(Signs("marker-new"), Is.EqualTo(0));
            Assert.That(root.Q(className: "goal").ClassListContains("goal-finished"), Is.True);
            yield return Wait(2f);
            Assert.That(Goal(), Is.EqualTo(game.Texts["d01.goal.mei"]));
        }

        [UnityTest]
        public IEnumerator LanguageAndTranslationChangeDuringATalk()
        {
            yield return Visit("school.courtyard");
            StandAt(game.Person("haruka"), 1.5f, 0f);
            StartTalk("haruka");
            yield return Wait(0.3f);
            var root = Object.FindAnyObjectByType<UIDocument>().rootVisualElement;
            string Small() => root.Q<Label>(className: "bubble-small").text;
            Assert.That(Small(), Is.EqualTo("Good morning!"));
            game.SetLanguage(TestLanguage.Id);
            yield return null;
            Assert.That(Small(), Is.EqualTo(TestLanguage.Change("Good morning!")));
            Assert.That(root.Q<Label>(className: "bubble-large").text, Does.Contain("おはよう！"));
            Assert.That(root.Q(className: "panel-area").resolvedStyle.display, Is.EqualTo(DisplayStyle.None));
            Assert.That(root.Q(className: "fade").resolvedStyle.opacity, Is.EqualTo(0f));
        }
    }
}
#endif
