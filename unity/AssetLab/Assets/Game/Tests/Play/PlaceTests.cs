#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using NihongoDays.Game.Core;
using NihongoDays.Tooling;
using NUnit.Framework;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using UnityEngine.UIElements;

namespace NihongoDays.Game.PlayTests
{
    /// <summary>A robot player that uses every door and walks over every floor. The places are local files, so a fresh clone skips this.</summary>
    public sealed class PlaceTests
    {
        const float Cell = 0.3f, Tick = 0.02f;
        GameFlow game;

        static IEnumerable<string> PlaceIds() => PlaceMap.Read(Resources.Load<TextAsset>("Content/places").text).Places.Select(p => p.Id);

        [UnitySetUp]
        public IEnumerator Open()
        {
            if (!File.Exists("Assets/Art/Environments/HomeBedroom/Generated/HomeBedroom.unity")) Assert.Ignore("The places are local files.");
            yield return EditorSceneManager.LoadSceneAsyncInPlayMode("Assets/Game/Scenes/Game.unity", new LoadSceneParameters(LoadSceneMode.Single));
            game = Object.FindAnyObjectByType<GameFlow>();
            yield return Ready();
        }

        IEnumerator Ready()
        {
            yield return null;
            while (game.Busy) yield return null;
        }

        IEnumerator Visit(string place)
        {
            if (game.Places.Current.Id == place) yield break;
            game.Go(new PlaceMap.Way { Place = place, Door = game.Map[place].Doors[0].Anchor });
            yield return Ready();
        }

        static Vector3 Flat(Vector3 v) => new(v.x, 0f, v.z);

        [UnityTest]
        public IEnumerator PanelsAppearOnTheScreen()
        {
            var root = Object.FindAnyObjectByType<UIDocument>().rootVisualElement;
            Assert.That(root.panel, Is.Not.Null, "the scene has lost its panel settings");
            game.ChooseWay(game.Places.Current.Doors[0]);
            yield return null;
            yield return null;
            var panel = root.Q(className: "panel");
            Assert.That(root.worldBound.Contains(panel.worldBound.center), Is.True);
            Assert.That(panel.worldBound.height, Is.GreaterThan(200f));
            Assert.That(root.Q<Label>(className: "title").text, Is.EqualTo(game.Texts["places.title"]));
            Assert.That(root.Query(className: "choice").ToList().Count, Is.EqualTo(game.Places.Current.Doors[0].Ways.Count + 1));
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator EveryDoorWorksInBothDirections()
        {
            var slowest = 0f;
            foreach (var place in game.Map.Places)
                foreach (var door in place.Doors)
                    foreach (var way in door.Ways)
                    {
                        yield return Visit(place.Id);
                        var eyes = game.Player.Eyes.transform;
                        var anchor = game.Places.Anchor(door.Anchor).transform;
                        game.Player.Place(Flat(anchor.position), anchor.forward);
                        var found = InteractionFinder.Find(eyes, game.Interactions) as DoorInteraction;
                        Assert.That(found?.Door, Is.SameAs(door), $"{place.Id}: the player cannot use {door.Anchor}");

                        var light = game.Places.Anchor(door.Anchor).GetComponentInChildren<MeshRenderer>();
                        Assert.That(light.bounds.size.y, Is.InRange(1.9f, 2.8f), $"{place.Id}: the light does not fit {door.Anchor}");

                        game.Go(way);
                        yield return Ready();
                        slowest = Mathf.Max(slowest, game.Places.Seconds);
                        var where = $"{place.Id} to {way.Place}";
                        Assert.That(game.Places.Current.Id, Is.EqualTo(way.Place), where);
                        Assert.That(SceneManager.sceneCount, Is.EqualTo(2), where + ": an old place was not removed");
                        Assert.That(Object.FindObjectsByType<Camera>().Length, Is.EqualTo(1), where + ": more than one camera");
                        var arrival = game.Places.Anchor(way.Door).transform;
                        Assert.That(Vector3.Distance(Flat(game.Player.transform.position), Flat(arrival.position)), Is.LessThan(0.1f), where);
                        Assert.That(Vector3.Dot(game.Player.transform.forward, arrival.forward), Is.LessThan(0.3f), where + ": the player looks at the door");
                        Assert.That(InteractionFinder.Find(eyes, game.Interactions), Is.Null, where + ": the door behind the player asks to be used");
                    }
            Debug.Log($"ND slowest place change {slowest:F2} s");
            Assert.That(slowest, Is.LessThan(3f));
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator PlayerCanReachEverythingAndNeverLeaves([ValueSource(nameof(PlaceIds))] string place, [Values] bool running)
        {
            yield return Visit(place);
            var size = Size(game.Places.Current.Scene);
            var player = game.Player;
            var floor = Walkable(player, running);
            player.Place(floor.Values.First(), Vector3.forward); // The game must not run on with the last position of the robot.

            var far = Object.FindObjectsByType<EnvironmentAnchor>()
                .Select(a => (a.name, distance: floor.Values.Min(f => Vector3.Distance(f, Flat(a.transform.position)))))
                .Where(a => a.distance > 1.2f).Select(a => $"{a.name} {a.distance:F1} m").ToList();
            Debug.Log($"ND {place}{(running ? " running" : "")}: highest {string.Join(" ", floor.Values.OrderByDescending(f => f.y).Take(3))}, {floor.Count * Cell * Cell:F0} m2 of floor, far: {string.Join(", ", far)}");
            foreach (var spot in floor.Values)
            {
                Assert.That(spot.x, Is.InRange(-size.x - 0.05f, 0.05f), $"{place}: the player left the place at {spot}");
                Assert.That(spot.z, Is.InRange(-size.z - 0.05f, 0.05f), $"{place}: the player left the place at {spot}");
                Assert.That(spot.y, Is.InRange(-0.1f, 0.25f), $"{place}: the player fell or climbed at {spot}");
            }
            Assert.That(far, Is.Empty, $"{place}: the player cannot get close");
        }

        static Vector3 Size(string scene)
        {
            var file = Directory.GetFiles($"Assets/Art/Environments/{scene}", "*.layout.json").Single();
            var size = ((List<object>)Json.Object(File.ReadAllText(file))["size_m"]).Cast<double>().ToArray();
            return new Vector3((float)size[0], (float)size[2], (float)size[1]); // Blender's order is width, depth, height.
        }

        /// <summary>Walks or runs from cell to cell with the real body of the player until nothing new is found.</summary>
        static Dictionary<Vector2Int, Vector3> Walkable(Player player, bool running)
        {
            var start = player.transform.position;
            var found = new Dictionary<Vector2Int, Vector3> { [Vector2Int.zero] = start };
            var open = new Queue<Vector2Int>(found.Keys);
            while (open.Count > 0 && found.Count < 20000)
            {
                var cell = open.Dequeue();
                foreach (var step in new[] { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right })
                {
                    var next = cell + step;
                    if (found.ContainsKey(next)) continue;
                    player.Place(found[cell], new Vector3(step.x, 0f, step.y));
                    var goal = Flat(start) + new Vector3(next.x, 0f, next.y) * Cell;
                    for (var i = 0; i < 40 && Vector3.Dot(goal - Flat(player.transform.position), player.transform.forward) > 0.01f; i++)
                        player.Walk(Vector2.up, running, Tick);
                    if (Vector3.Distance(Flat(player.transform.position), goal) > Cell * 0.5f) continue;
                    found.Add(next, player.transform.position);
                    open.Enqueue(next);
                }
            }
            return found;
        }
    }
}
#endif
