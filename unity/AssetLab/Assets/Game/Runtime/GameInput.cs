using System;
using UnityEngine;
using UnityEngine.InputSystem;

namespace NihongoDays.Game
{
    /// <summary>The keys and the mouse. Everything that reads input goes through here.</summary>
    public sealed class GameInput : IDisposable
    {
        readonly InputActionMap map = new("Game");
        readonly InputAction walk, look, hurry, use, pause, next, translation;

        public GameInput()
        {
            walk = map.AddAction("Walk", InputActionType.Value);
            walk.AddCompositeBinding("2DVector").With("Up", "<Keyboard>/w").With("Down", "<Keyboard>/s")
                .With("Left", "<Keyboard>/a").With("Right", "<Keyboard>/d");
            walk.AddCompositeBinding("2DVector").With("Up", "<Keyboard>/upArrow").With("Down", "<Keyboard>/downArrow")
                .With("Left", "<Keyboard>/leftArrow").With("Right", "<Keyboard>/rightArrow");
            look = map.AddAction("Look", InputActionType.Value, "<Mouse>/delta");
            hurry = map.AddAction("Hurry", InputActionType.Button, "<Keyboard>/shift");
            use = map.AddAction("Use", InputActionType.Button, "<Keyboard>/e");
            pause = map.AddAction("Pause", InputActionType.Button, "<Keyboard>/escape");
            next = map.AddAction("Continue", InputActionType.Button, "<Keyboard>/space");
            next.AddBinding("<Keyboard>/enter");
            next.AddBinding("<Keyboard>/e");
            next.AddBinding("<Mouse>/leftButton");
            translation = map.AddAction("Translation", InputActionType.Button, "<Keyboard>/t");
            map.Enable();
        }

        public Vector2 Walk => walk.ReadValue<Vector2>();
        public Vector2 Look => look.ReadValue<Vector2>();
        public bool Hurry => hurry.IsPressed();
        public bool Use => use.WasPressedThisFrame();
        public bool Pause => pause.WasPressedThisFrame();

        public bool Continue => next.WasPressedThisFrame();
        /// <summary>Show or hide the base language.</summary>
        public bool Translation => translation.WasPressedThisFrame();

        /// <summary>The number key pressed in this frame, from 1 to 9, or 0.</summary>
        public int Number
        {
            get
            {
                var keyboard = Keyboard.current;
                if (keyboard == null) return 0;
                for (var i = 0; i < 9; i++)
                    if (keyboard[Key.Digit1 + i].wasPressedThisFrame || keyboard[Key.Numpad1 + i].wasPressedThisFrame) return i + 1;
                return 0;
            }
        }

        public void Dispose() => map.Dispose();
    }
}
