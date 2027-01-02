using System;
using System.Collections;
using System.Collections.Generic;
using NihongoDays.Game.Core;
using UnityEngine;
using UnityEngine.UIElements;

namespace NihongoDays.Game
{
    /// <summary>The panels on the screen. Their look is in Game.uss, and their texts come from the language files.</summary>
    public sealed class GameInterface
    {
        static readonly string[] HelpTexts = { "help.walk", "help.look", "help.hurry", "help.use", "help.pause" };
        static readonly string[] TalkHelpTexts = { "help.talk", "help.answer", "help.translation" };

        readonly VisualElement dot, goal, prompt, panel, help, fade;
        readonly Label place, goalTitle, goalText, promptText, key;
        readonly Texts texts;
        readonly List<Action> choices = new();

        public GameInterface(VisualElement root, Texts texts, bool dark)
        {
            this.texts = texts;
            root.AddToClassList("screen");
            root.pickingMode = PickingMode.Ignore;
            // The font is a local file, so a fresh clone uses Unity's own font.
            var font = Resources.Load<Font>("Fonts/ZenMaruGothic-Medium");
            if (font != null) root.style.unityFontDefinition = FontDefinition.FromFont(font);

            place = root.Add(new Label(), "chip");
            goal = root.Add(new VisualElement { pickingMode = PickingMode.Ignore }, "goal");
            var goalHead = goal.Add(new VisualElement(), "goal-head");
            goalHead.Add(new Label("★"), "goal-sign");
            goalTitle = goalHead.Add(new Label(), "goal-title");
            goalText = goal.Add(new Label(), "goal-text");
            dot = root.Add(new VisualElement(), "dot");
            prompt = root.Add(new VisualElement(), "prompt");
            key = prompt.Add(new Label("E"), "key");
            promptText = prompt.Add(new Label(), "prompt-text");
            help = root.Add(new VisualElement(), "help-start");
            AddHelp(help, HelpTexts);
            panel = root.Add(new VisualElement(), "panel-area");
            fade = root.Add(new VisualElement(), "fade");
            fade.pickingMode = PickingMode.Ignore;
            Dark = dark;
            fade.style.opacity = dark ? 1f : 0f;
            ShowPrompt(null, false);
            Close();
        }

        /// <summary>True while a panel waits for the player.</summary>
        public bool Open { get; private set; }
        /// <summary>True while the picture is faded out.</summary>
        public bool Dark { get; private set; }
        public bool HelpVisible { get; private set; } = true;

        /// <summary>The small point in the middle that helps with aiming.</summary>
        public void ShowDot(bool visible) => dot.visible = visible;

        public void ShowPlace(string name) => place.text = name;

        /// <summary>The window that always tells the player what to do next.</summary>
        public void ShowGoal(string text, bool done)
        {
            goalTitle.text = texts[done ? "goal.done" : "goal.title"];
            goalText.text = text;
            goal.EnableInClassList("goal-finished", done);
        }

        /// <summary>The window makes room for bubbles during a talk.</summary>
        public void ShowGoalWindow(bool visible) => goal.Show(visible);

        /// <summary>The small label for what the player looks at. Nothing is shown without a text.</summary>
        public void ShowPrompt(string text, bool usable)
        {
            prompt.Show(text != null);
            key.Show(usable);
            promptText.text = text ?? "";
        }

        public void ShowPlaces(IReadOnlyList<string> names, int goalAt, Action<int> chosen)
        {
            var box = Begin(texts["places.title"]);
            for (var i = 0; i < names.Count; i++)
            {
                var index = i;
                Choice(box, names[i], () => chosen(index), i == goalAt);
            }
            Choice(box, texts["places.stay"], null);
        }

        public void ShowPause(Action quit)
        {
            var box = Begin(texts["pause.title"]);
            Choice(box, texts["pause.continue"], null);
            Choice(box, texts["pause.quit"], quit);
            AddHelp(box, HelpTexts);
            AddHelp(box, TalkHelpTexts);
        }

        /// <summary>The keys are shown from the start of the game until the player has used the first door.</summary>
        public void HideHelp()
        {
            HelpVisible = false;
            help.Show(false);
        }

        void AddHelp(VisualElement box, string[] ids)
        {
            foreach (var id in ids) box.Add(new Label(texts[id]), "help");
        }

        VisualElement Begin(string title)
        {
            panel.Clear();
            choices.Clear();
            panel.Show(true);
            Open = true;
            var box = panel.Add(new VisualElement(), "panel");
            box.Add(new Label(title), "title");
            return box;
        }

        void Choice(VisualElement box, string text, Action action, bool goalSign = false)
        {
            void Choose()
            {
                Close();
                action?.Invoke();
            }
            choices.Add(Choose);
            var button = box.Add(new Button(Choose) { focusable = false }, "choice");
            button.Add(new Label(choices.Count.ToString()), "key").pickingMode = PickingMode.Ignore;
            button.Add(new Label(text), "choice-text").pickingMode = PickingMode.Ignore;
            if (goalSign) button.Add(new Label("★"), "goal-sign").pickingMode = PickingMode.Ignore;
        }

        /// <summary>Lets the number keys choose, as well as the mouse.</summary>
        public void Keys(int number)
        {
            if (Open && number > 0 && number <= choices.Count) choices[number - 1]();
        }

        public void Close()
        {
            Open = false;
            choices.Clear();
            panel.Show(false);
        }

        public IEnumerator Fade(float to, float seconds)
        {
            var from = fade.resolvedStyle.opacity;
            for (var time = 0f; time < seconds; time += Time.unscaledDeltaTime)
            {
                fade.style.opacity = Mathf.Lerp(from, to, time / seconds);
                yield return null;
            }
            fade.style.opacity = to;
            Dark = to > 0f;
        }
    }
}
