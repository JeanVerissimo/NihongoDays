using NihongoDays.Game.Core;
using UnityEngine;

namespace NihongoDays.Game
{
    /// <summary>Talking to somebody.</summary>
    public sealed class PersonInteraction : Interaction
    {
        GameFlow game;
        Conversation conversation;

        public Person Person { get; private set; }

        public void Create(Person who, Conversation what, GameFlow flow)
        {
            Person = who;
            conversation = what;
            game = flow;
        }

        public override string Label => game.Texts.With("talk.to", "name", game.PersonName(Person.Id));

        public override void Use() => game.Talk.Begin(conversation, Person);
    }
}
