using System;
using System.Collections.Generic;
using System.Linq;
using NihongoDays.Game.Core;
using UnityEngine;
using UnityEngine.UIElements;

namespace NihongoDays.Game
{
    /// <summary>The speech bubble beside the speaker and the answer bar at the bottom.</summary>
    public sealed class TalkInterface
    {
        /// <summary>Space that a face needs, from its middle to the bubble, in meters.</summary>
        const float FaceRoom = 0.3f;
        const float Edge = 36f, TailWidth = 54f;

        readonly Texts texts;
        readonly Japanese japanese;
        readonly VisualElement root, bubble, tail, bar, answers;
        readonly Label name, large, romaji, small, more, title, hint;
        readonly List<Action> choices = new();
        Vector3 face;
        BubblePlace place;

        public TalkInterface(VisualElement root, Texts texts, Japanese japanese)
        {
            this.root = root;
            this.texts = texts;
            this.japanese = japanese;

            tail = root.Add(new VisualElement { pickingMode = PickingMode.Ignore }, "tail");
            tail.generateVisualContent += DrawTail;
            bubble = root.Add(new VisualElement { pickingMode = PickingMode.Ignore }, "bubble");
            name = bubble.Add(new Label(), "bubble-name");
            large = bubble.Add(new Label(), "bubble-large");
            romaji = bubble.Add(new Label(), "romaji");
            small = bubble.Add(new Label(), "bubble-small");
            more = bubble.Add(new Label(texts["key.continue"]), "bubble-more");

            bar = root.Add(new VisualElement(), "bar");
            var head = bar.Add(new VisualElement(), "bar-head");
            title = head.Add(new Label(), "bar-title");
            hint = head.Add(new Label(), "bar-hint");
            answers = bar.Add(new VisualElement(), "answers");
            Hide();
        }

        /// <summary>False hides the base language, for players who want to read only Japanese.</summary>
        public bool Translation { get; set; } = true;
        public Rect Bubble => bubble.worldBound;
        public Rect Bar => bar.resolvedStyle.display == DisplayStyle.None ? Rect.zero : bar.worldBound;

        public void Hide()
        {
            bubble.Show(false);
            tail.Show(false);
            HideAnswers();
        }

        public void ShowLine(Conversation.Line line, string speaker)
        {
            var original = japanese.Text(line.Id);
            var reading = japanese.Romaji(line.Id);
            // Without the translation an explanation is large Japanese too.
            var japaneseFirst = line.Learning || !Translation;
            name.text = speaker;
            large.text = japaneseFirst ? WholeWords(original) : texts[line.Id];
            large.EnableInClassList("translation", !japaneseFirst);
            romaji.text = reading ?? "";
            romaji.Show(reading != null && japaneseFirst);
            small.text = japaneseFirst ? texts[line.Id] : WholeWords(original);
            small.EnableInClassList("original", !japaneseFirst);
            small.Show(Translation);
            bubble.Show(true);
            tail.Show(true);
        }

        /// <summary>Breaks Japanese only at its spaces. Otherwise a line could end in the middle of a word.</summary>
        static string WholeWords(string text) => string.Join(" ", text.Split(' ').Select(word => $"<nobr>{word}</nobr>"));

        /// <summary>Shows that the talk waits for the player to go on.</summary>
        public void ShowMore(bool visible) => more.Show(visible);

        public void ShowQuestion(ConversationRun run, Action<string> chosen)
        {
            var question = run.Question;
            title.text = texts[question.Situation ?? (run.Answers.Count == 1 ? "answer.repeat" : "answer.ask")];
            var failed = false;
            answers.Clear();
            choices.Clear();
            foreach (var id in run.Answers)
            {
                var wrong = run.WasWrong(id);
                failed |= wrong;
                void Choose() => chosen(id);
                choices.Add(wrong ? null : Choose);

                var button = answers.Add(new Button(Choose) { focusable = false }, "answer");
                button.SetEnabled(!wrong);
                // A sign as well as a color shows what was wrong.
                button.Add(new Label(wrong ? "×" : choices.Count.ToString()) { pickingMode = PickingMode.Ignore }, "key");
                var words = button.Add(new VisualElement { pickingMode = PickingMode.Ignore }, "answer-words");
                words.Add(new Label(japanese.Text(id)) { pickingMode = PickingMode.Ignore }, "answer-japanese");
                words.Add(new Label(japanese.Romaji(id)) { pickingMode = PickingMode.Ignore }, "romaji");
                if (Translation) words.Add(new Label(texts["expression." + id]) { pickingMode = PickingMode.Ignore }, "answer-meaning");
            }
            hint.text = failed ? texts["answer.wrong"] + " " + texts["hint." + question.Right] : "";
            hint.Show(failed);
            bar.Show(true);
        }

        public void HideAnswers()
        {
            choices.Clear();
            answers.Clear();
            bar.Show(false);
        }

        public void Keys(int number)
        {
            if (number > 0 && number <= choices.Count) choices[number - 1]?.Invoke();
        }

        /// <summary>Keeps the bubble beside the face. Called in every frame, after the camera has moved.</summary>
        public void Follow(Vector3 point, Camera camera)
        {
            if (root.panel == null || float.IsNaN(bubble.layout.width)) return;
            face = point;
            var area = new Rect(Edge, Edge + 90f, root.layout.width - 2f * Edge, root.layout.height - 2f * Edge - 90f);
            if (bar.resolvedStyle.display != DisplayStyle.None && !float.IsNaN(bar.layout.y)) area.yMax = bar.layout.y - Edge * 0.5f;

            var inView = Vector3.Dot(face - camera.transform.position, camera.transform.forward) > 0.1f;
            var middle = inView ? Panel(face, camera) : new Vector2(root.layout.width * 0.5f, root.layout.height);
            var distance = inView ? Vector2.Distance(middle, Panel(face + camera.transform.right * FaceRoom, camera)) : 0f;
            place = BubblePlace.Find(bubble.layout.size, middle, distance, area);
            bubble.style.left = place.Box.x;
            bubble.style.top = place.Box.y;
            tail.visible = inView && area.Contains(middle);
            tail.MarkDirtyRepaint();
        }

        Vector2 Panel(Vector3 point, Camera camera) => RuntimePanelUtils.CameraTransformWorldToPanel(root.panel, point, camera);

        void DrawTail(MeshGenerationContext context)
        {
            var x = place.OnLeft ? place.Box.xMax - 4f : place.Box.xMin + 4f;
            var y = Mathf.Clamp(place.Tip.y - TailWidth, place.Box.yMin + 40f, Mathf.Max(place.Box.yMin + 40f, place.Box.yMax - TailWidth - 36f));
            var draw = context.painter2D;
            draw.fillColor = bubble.resolvedStyle.backgroundColor;
            draw.BeginPath();
            draw.MoveTo(new Vector2(x, y));
            draw.LineTo(place.Tip);
            draw.LineTo(new Vector2(x, y + TailWidth));
            draw.ClosePath();
            draw.Fill();
        }
    }
}
