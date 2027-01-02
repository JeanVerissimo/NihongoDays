using System.Collections;
using System.Collections.Generic;
using System.Linq;
using NihongoDays.Game.Core;
using UnityEngine;
using UnityEngine.UIElements;

namespace NihongoDays.Game
{
    /// <summary>Starts the game and connects its parts: input, player, places and panels.</summary>
    public sealed class GameFlow : MonoBehaviour
    {
        const float DegreesPerPixel = 0.08f, FadeSeconds = 0.25f, LowestFloor = -3f;

        [SerializeField] UIDocument document;

        readonly List<Interaction> interactions = new();
        PlaceMap map;
        GameInput input;
        GameInterface panels;
        Interaction focus;
        PlaceMap.Way arrival;
        bool busy;

        public Texts Texts { get; private set; }
        public Player Player { get; private set; }
        public PlaceLoader Places { get; } = new();
        public PlaceMap Map => map;
        public IReadOnlyList<Interaction> Interactions => interactions;
        /// <summary>True while a place is changing.</summary>
        public bool Busy => busy;

        public string PlaceName(string place) => Texts[map[place].NameId];

        void Awake()
        {
            QualitySettings.vSyncCount = 1;
            map = PlaceMap.Read(Content("places"));
            var english = Json.Object(Content("languages/en/interface"));
            Texts = new Texts(english, english);
            input = new GameInput();
            panels = new GameInterface(document.rootVisualElement, Texts);

            var eyes = new GameObject("Eyes") { tag = "MainCamera" }.AddComponent<Camera>();
            PlayerCamera.Prepare(eyes);
            Player = new GameObject("Player").AddComponent<Player>();
            Player.Create(eyes);
            DontMoveWithPlaces(Player.gameObject);

            var start = map[map.Start];
            StartCoroutine(Change(new PlaceMap.Way { Place = start.Id, Door = start.Doors[0].Anchor }));
        }

        void OnDestroy() => input?.Dispose();

        static string Content(string name) => Resources.Load<TextAsset>("Content/" + name).text;

        void DontMoveWithPlaces(GameObject item) => UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(item, gameObject.scene);

        void Update()
        {
            panels.Keys(input.Number);
            if (input.Pause && !busy)
            {
                if (panels.Open) panels.Close();
                else panels.ShowPause(Quit);
            }
            var free = !busy && !panels.Open;
            UnityEngine.Cursor.lockState = free && Application.isFocused ? CursorLockMode.Locked : CursorLockMode.None;
            UnityEngine.Cursor.visible = !free;
            if (!free)
            {
                Focus(null);
                return;
            }

            Player.Turn(input.Look * DegreesPerPixel);
            Player.Walk(input.Walk, input.Hurry, Time.deltaTime);
            if (Player.transform.position.y < LowestFloor) Arrive(); // Should never happen, but nobody must be stuck.
            Focus(InteractionFinder.Find(Player.Eyes.transform, interactions));
            if (focus != null && focus.CanUse && input.Use) focus.Use();
        }

        void Focus(Interaction item)
        {
            if (item == focus) return;
            focus = item;
            panels.ShowPrompt(item == null ? null : item.Label, item != null && item.CanUse);
        }

        public void ChooseWay(PlaceMap.Door door) =>
            panels.ShowPlaces(door.Ways.Select(w => PlaceName(w.Place)).ToList(), i => Go(door.Ways[i]));

        public void Go(PlaceMap.Way way)
        {
            if (busy) return;
            panels.HideHelp();
            StartCoroutine(Change(way));
        }

        IEnumerator Change(PlaceMap.Way way)
        {
            busy = true;
            Focus(null);
            interactions.Clear();
            panels.Close();
            yield return panels.Fade(1f, FadeSeconds);
            yield return Places.Load(map[way.Place]);
            foreach (var door in Places.Current.Doors)
            {
                var item = Places.Anchor(door.Anchor).gameObject.AddComponent<DoorInteraction>();
                item.Create(door, this);
                interactions.Add(item);
            }
            Player.Eyes.backgroundColor = Places.Background;
            arrival = way;
            Arrive();
            panels.ShowPlace(PlaceName(way.Place));
            yield return null; // One frame for the new place before it is shown.
            yield return panels.Fade(0f, FadeSeconds);
            busy = false;
        }

        /// <summary>The player comes in through the door, so the door is behind them.</summary>
        void Arrive()
        {
            var door = Places.Anchor(arrival.Door).transform;
            var position = door.position;
            position.y = 0f;
            Player.Place(position, Places.ViewFrom(door));
        }

        static void Quit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
