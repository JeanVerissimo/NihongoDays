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

        readonly VisualElement prompt, panel, help, fade;
        readonly Label place, promptText, key;
        readonly Texts texts;
        readonly List<Action> choices = new();

        public GameInterface(VisualElement root, Texts texts)
        {
            this.texts = texts;
            root.AddToClassList("screen");
            root.pickingMode = PickingMode.Ignore;
            // The font is a local file, so a fresh clone uses Unity's own font.
            var font = Resources.Load<Font>("Fonts/ZenMaruGothic-Medium");
            if (font != null) root.style.unityFontDefinition = FontDefinition.FromFont(font);

            place = Add(new Label(), root, "chip");
            Add(new VisualElement(), root, "dot");
            prompt = Add(new VisualElement(), root, "prompt");
            key = Add(new Label("E"), prompt, "key");
            promptText = Add(new Label(), prompt, "prompt-text");
            help = Add(new VisualElement(), root, "help-start");
            AddHelp(help);
            panel = Add(new VisualElement(), root, "panel-area");
            fade = Add(new VisualElement(), root, "fade");
            fade.pickingMode = PickingMode.Ignore;
            fade.style.opacity = 1f;
            ShowPrompt(null, false);
            Close();
        }

        /// <summary>True while a panel waits for the player.</summary>
        public bool Open { get; private set; }

        static T Add<T>(T item, VisualElement parent, string style) where T : VisualElement
        {
            item.AddToClassList(style);
            parent.Add(item);
            return item;
        }

        static void Show(VisualElement item, bool visible) => item.style.display = visible ? DisplayStyle.Flex : DisplayStyle.None;

        public void ShowPlace(string name) => place.text = name;

        /// <summary>The small label for what the player looks at. Nothing is shown without a text.</summary>
        public void ShowPrompt(string text, bool usable)
        {
            Show(prompt, text != null);
            Show(key, usable);
            promptText.text = text ?? "";
        }

        public void ShowPlaces(IReadOnlyList<string> names, Action<int> chosen)
        {
            var box = Begin(texts["places.title"]);
            for (var i = 0; i < names.Count; i++)
            {
                var index = i;
                Choice(box, names[i], () => chosen(index));
            }
            Choice(box, texts["places.stay"], null);
        }

        public void ShowPause(Action quit)
        {
            var box = Begin(texts["pause.title"]);
            Choice(box, texts["pause.continue"], null);
            Choice(box, texts["pause.quit"], quit);
            AddHelp(box);
        }

        /// <summary>The keys are shown from the start of the game until the player has used the first door.</summary>
        public void HideHelp() => Show(help, false);

        void AddHelp(VisualElement box)
        {
            foreach (var id in HelpTexts) Add(new Label(texts[id]), box, "help");
        }

        VisualElement Begin(string title)
        {
            panel.Clear();
            choices.Clear();
            Show(panel, true);
            Open = true;
            var box = Add(new VisualElement(), panel, "panel");
            Add(new Label(title), box, "title");
            return box;
        }

        void Choice(VisualElement box, string text, Action action)
        {
            void Choose()
            {
                Close();
                action?.Invoke();
            }
            choices.Add(Choose);
            var button = Add(new Button(Choose) { focusable = false }, box, "choice");
            Add(new Label(choices.Count.ToString()), button, "key").pickingMode = PickingMode.Ignore;
            Add(new Label(text), button, "choice-text").pickingMode = PickingMode.Ignore;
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
            Show(panel, false);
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
        }
    }
}
