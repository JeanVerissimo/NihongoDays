using NihongoDays.Game.Core;
using UnityEngine;

namespace NihongoDays.Game
{
    /// <summary>A door that leads to one place, or opens the list of places.</summary>
    public sealed class DoorInteraction : Interaction
    {
        PlaceMap.Door door;
        GameFlow game;

        public PlaceMap.Door Door => door;

        public void Create(PlaceMap.Door source, GameFlow flow)
        {
            door = source;
            game = flow;
        }

        public override bool CanUse => door.Ways.Count > 0;

        public override string Label => door.Ways.Count switch
        {
            0 => game.Texts["door.closed"],
            1 => game.Texts.With("door.go", "place", game.PlaceName(door.Ways[0].Place)),
            _ => game.Texts["door.choose"]
        };

        // The anchor stands half a meter in front of the door and faces it.
        public override Vector3 Point => transform.position + transform.forward * 0.5f;

        public override void Use()
        {
            if (door.Ways.Count == 1) game.Go(door.Ways[0]);
            else game.ChooseWay(door);
        }
    }
}
