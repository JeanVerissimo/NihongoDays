using System.Collections;
using System.Collections.Generic;
using System.Linq;
using NihongoDays.Game.Core;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace NihongoDays.Game
{
    /// <summary>Starts the game and connects its parts: input, player, places and panels.</summary>
    public sealed class GameFlow : MonoBehaviour
    {
        const float DegreesPerPixel = 0.08f, FadeSeconds = 0.25f, GoalDoneSeconds = 1.6f, LowestFloor = -3f, DoorSignHeight = 1.9f;

        [SerializeField] UIDocument document;

        readonly List<Interaction> interactions = new();
        readonly Dictionary<string, Person> people = new();
        Dictionary<string, PersonEntry> cast;
        PlaceMap map;
        GameInput input;
        GameInterface panels;
        Interaction focus;
        PlaceMap.Way arrival;
        Markers markers;
        readonly HashSet<string> finishedTalks = new();
        GoalList goals;
        DayContent day;
        string nextPlace; // The next step on the way to the goal, or null.
        Coroutine goalChange;
        bool busy;

        public Texts Texts { get; private set; }
        public Japanese Japanese { get; private set; }
        public Talk Talk { get; private set; }
        /// <summary>Who stands where and what they say. A change counts from the next place on.</summary>
        public DayContent Day
        {
            get => day;
            set
            {
                day = value;
                goals = new GoalList(day.Goals);
            }
        }
        /// <summary>IDs of the conversations that were heard to the end.</summary>
        public ICollection<string> FinishedTalks => finishedTalks;
        /// <summary>What the player has to do now, or null.</summary>
        public Goal Goal => goals.Current;
        /// <summary>ID of the base language.</summary>
        public string Language { get; private set; }
        public Player Player { get; private set; }
        public PlaceLoader Places { get; } = new();
        public PlaceMap Map => map;
        public IReadOnlyList<Interaction> Interactions => interactions;
        /// <summary>True while a place is changing.</summary>
        public bool Busy => busy;

        public string PlaceName(string place) => Texts[map[place].NameId];
        public string PersonName(string person) => Texts[cast[person].NameId];
        /// <summary>Somebody in the open place, or null.</summary>
        public Person Person(string id) => people.TryGetValue(id, out var person) ? person : null;

        void Awake()
        {
            QualitySettings.vSyncCount = 1;
            map = PlaceMap.Read(GameContent.Read("places"));
            cast = PersonEntry.Read(GameContent.Read("people"));
            Day = DayContent.Read(GameContent.Read("days/day_01"));
            Japanese = GameContent.Japanese();
            input = new GameInput();
            markers = new Markers();
            Talk = new Talk(this);
            SetLanguage(GameContent.Languages().Keys.First());

            var eyes = new GameObject("Eyes") { tag = "MainCamera" }.AddComponent<Camera>();
            PlayerCamera.Prepare(eyes);
            Player = new GameObject("Player").AddComponent<Player>();
            Player.Create(eyes);
            DontMoveWithPlaces(Player.gameObject);

            var start = map[map.Start];
            StartCoroutine(Change(new PlaceMap.Way { Place = start.Id, Door = start.Doors[0].Anchor }));
        }

        void OnDestroy() => input?.Dispose();

        /// <summary>Changes the base language at any moment, also in the middle of a talk. Japanese stays the same.</summary>
        public void SetLanguage(string language)
        {
            Language = language;
            Texts = GameContent.Texts(language);
            Texts.Missing += id => Debug.LogWarning($"The language {language} has no text {id}");
            var visible = panels?.Dark ?? true;
            var help = panels?.HelpVisible ?? true;
            var root = document.rootVisualElement;
            root.Clear();
            var talk = new TalkInterface(root, Texts, Japanese);
            panels = new GameInterface(root, Texts, visible);
            if (!help) panels.HideHelp();
            if (Places.Current != null) panels.ShowPlace(PlaceName(Places.Current.Id));
            markers.Use(root);
            ShowGoal();
            focus = null;
            Talk.Use(talk);
        }

        void DontMoveWithPlaces(GameObject item) => UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(item, gameObject.scene);

        void Update()
        {
            panels.Keys(input.Number);
            if (input.Pause && !busy)
            {
                if (panels.Open) panels.Close();
                else panels.ShowPause(Quit);
            }
#if UNITY_EDITOR || DEVELOPMENT_BUILD
            if (!busy && Keyboard.current != null && Keyboard.current.f9Key.wasPressedThisFrame) NextLanguage();
#endif
            var talking = Talk.Active && !busy && !panels.Open;
            if (talking) Talk.Update(input, Time.deltaTime);
            var free = !busy && !panels.Open && !Talk.Active;
            var aiming = free || (talking && !Talk.Asking);
            UnityEngine.Cursor.lockState = aiming && Application.isFocused ? CursorLockMode.Locked : CursorLockMode.None;
            UnityEngine.Cursor.visible = !aiming;
            panels.ShowDot(free);
            panels.ShowGoalWindow(!Talk.Active);
            if (!free || talking)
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

        void LateUpdate()
        {
            Talk.Follow(Player.Eyes);
            markers.Follow(Player.Eyes, !Talk.Active && !panels.Open);
        }

        public void FinishTalk(string conversation)
        {
            finishedTalks.Add(conversation);
            CheckGoal();
        }

        /// <summary>Goes on to the next goal after a short sign that the last one is done.</summary>
        void CheckGoal()
        {
            var before = Goal;
            if (Places.Current == null || !goals.Check(Places.Current.Id, finishedTalks)) return;
            FindWay();
            if (goalChange != null) StopCoroutine(goalChange);
            goalChange = StartCoroutine(ChangeGoal(before));
        }

        IEnumerator ChangeGoal(Goal before)
        {
            panels.ShowGoal(Texts[before.Id], true);
            yield return new WaitForSeconds(GoalDoneSeconds);
            ShowGoal();
            goalChange = null;
        }

        void ShowGoal() => panels.ShowGoal(Texts[Goal?.Id ?? "goal.none"], false);

        /// <summary>Finds the place behind a door of this place that leads to the goal.</summary>
        void FindWay() => nextPlace = Goal == null ? null : map.NextOnTheWay(Places.Current.Id, Goal.Place);

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        /// <summary>F9 goes through the languages and the artificial test language. The final game does not have this key.</summary>
        void NextLanguage()
        {
            var all = GameContent.Languages().Keys.Append(TestLanguage.Id).ToList();
            SetLanguage(all[(all.IndexOf(Language) + 1) % all.Count]);
        }
#endif

        void Focus(Interaction item)
        {
            if (item == focus) return;
            focus = item;
            panels.ShowPrompt(item == null ? null : item.Label, item != null && item.CanUse);
        }

        public void ChooseWay(PlaceMap.Door door)
        {
            panels.ShowPlaces(door.Ways.Select(w => PlaceName(w.Place)).ToList(), door.Ways.FindIndex(w => w.Place == nextPlace), i => Go(door.Ways[i]));
        }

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
            if (Talk.Active) Talk.End();
            interactions.Clear();
            markers.Clear();
            people.Clear();
            panels.Close();
            yield return panels.Fade(1f, FadeSeconds);
            yield return Places.Load(map[way.Place]);
            foreach (var door in Places.Current.Doors)
            {
                var anchor = Places.Anchor(door.Anchor);
                var item = anchor.gameObject.AddComponent<DoorInteraction>();
                item.Create(door, this);
                interactions.Add(item);
                if (!item.CanUse) continue; // A door that is always closed has no light.
                var top = DoorGlow.Add(anchor);
                top.y = Mathf.Min(top.y, DoorSignHeight);
                markers.Add("★", "marker-goal", () => top, () => door.Ways.Any(w => w.Place == nextPlace));
            }
            yield return Bring(way.Place);
            Player.Eyes.backgroundColor = Places.Background;
            arrival = way;
            Arrive();
            foreach (var person in people.Values) person.FaceArrival();
            FindWay();
            panels.ShowPlace(PlaceName(way.Place));
            yield return null; // One frame for the new place before it is shown.
            yield return panels.Fade(0f, FadeSeconds);
            busy = false;
            CheckGoal();
        }

        /// <summary>Puts everybody in the place who is there on this day.</summary>
        IEnumerator Bring(string place)
        {
            foreach (var spot in Day.People.Where(p => p.Place == place))
            {
                var file = Resources.LoadAsync<PersonAsset>(PersonAsset.PathOf(spot.Who));
                yield return file;
                if (file.asset == null)
                {
                    Debug.LogWarning($"{spot.Who} is missing. Use the menu \"Nihongo Days/Prepare People\" when the character files are on this computer");
                    continue;
                }
                var person = Game.Person.Create(cast[spot.Who], (PersonAsset)file.asset, Places.Anchor(spot.Anchor).transform, Player.Eyes.transform, spot.Greeting);
                people.Add(spot.Who, person);
                var item = person.gameObject.AddComponent<PersonInteraction>();
                item.Create(person, Day.Conversations[spot.Conversation], this);
                interactions.Add(item);
                markers.Add("!", "marker-new", () => person.Face + Vector3.up * 0.3f, () => item.IsNew);
            }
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
