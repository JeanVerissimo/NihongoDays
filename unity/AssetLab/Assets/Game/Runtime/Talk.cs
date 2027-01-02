using System.Collections.Generic;
using NihongoDays.Game.Core;
using UnityEngine;

namespace NihongoDays.Game
{
    /// <summary>Runs one conversation: who speaks, where the camera looks, and what the player answers.</summary>
    public sealed class Talk
    {
        /// <summary>A line cannot be skipped by a key that was pressed for the line before.</summary>
        const float ShortestLine = 0.35f;
        const float Distance = 1.45f, StepSpeed = 0.9f;

        readonly GameFlow game;
        readonly System.Random random = new();
        readonly HashSet<Person> speakers = new();
        TalkInterface view;
        ConversationRun run;
        string conversationId;
        Conversation.Line line;
        Person partner, speaker;
        float shown, ending;

        public Talk(GameFlow game) => this.game = game;

        public bool Active => partner != null;
        /// <summary>True while the player chooses an answer, for which the mouse is needed.</summary>
        public bool Asking => Active && run.Question != null;
        public ConversationRun Run => run;
        public Person Speaker => speaker;
        public TalkInterface View => view;

        /// <summary>Takes a new set of panels, for example in another language, and shows the same moment again.</summary>
        public void Use(TalkInterface panels)
        {
            if (view != null) panels.Translation = view.Translation;
            view = panels;
            if (Active) Show();
        }

        public void Begin(Conversation conversation, Person with)
        {
            partner = with;
            conversationId = conversation.Id;
            run = new ConversationRun(conversation, random);
            ending = 0f;
            Speak();
        }

        public void End()
        {
            foreach (var person in speakers)
                if (person != null) person.Talk(false);
            speakers.Clear();
            partner = speaker = null;
            view.Hide();
            if (run.Ended) game.FinishTalk(conversationId);
        }

        public void Update(GameInput input, float seconds)
        {
            shown += seconds;
            game.Player.LookTowards(speaker.Face, seconds);
            game.Player.KeepDistance(speaker.transform.position, Distance, StepSpeed, seconds);
            if (input.Translation)
            {
                view.Translation = !view.Translation;
                Show();
            }
            if (run.Ended) // A short moment to see the reaction to the last answer.
            {
                ending -= seconds;
                if (ending <= 0f) End();
                return;
            }
            if (Asking) view.Keys(input.Number);
            else if (input.Continue && shown > ShortestLine) Next();
        }

        public void Follow(Camera camera)
        {
            if (Active) view.Follow(speaker.Face, camera);
        }

        public void Next()
        {
            run.Next();
            ending = 0f;
            Speak();
        }

        public void Answer(string answer)
        {
            if (!Asking) return;
            if (run.Answer(answer))
            {
                speaker.ShowFace("happy");
                ending = 1.2f;
                Speak();
            }
            else
            {
                speaker.ShowFace("relaxed"); // Nobody is unfriendly about a mistake.
                Show();
            }
        }

        /// <summary>Lets the next person speak, if the next step is a line.</summary>
        void Speak()
        {
            if (run.Line != null)
            {
                line = run.Line;
                speaker = game.Person(line.Who) ?? partner;
                if (speakers.Add(speaker)) speaker.Talk(true);
                speaker.Say(game.Japanese.Text(line.Id), line.Face, line.Move);
                shown = 0f;
            }
            Show();
        }

        void Show()
        {
            view.HideAnswers();
            if (run.Ended)
            {
                view.Hide();
                return;
            }
            view.ShowLine(line, game.PersonName(speaker.Id));
            view.ShowMore(!Asking);
            if (Asking) view.ShowQuestion(run, Answer);
        }
    }
}
