using System;
using System.Collections.Generic;
using System.Linq;
using NihongoDays.Game.Core;
using NUnit.Framework;
using UnityEngine;

namespace NihongoDays.Game.Tests
{
    public sealed class CoreTests
    {
        [Test]
        public void JsonReadsEveryKindOfValue()
        {
            var file = Json.Object("{ \"text\": \"おはよう！ \\\"a\\\" \\u3042\\n\", \"number\": -1.5e2, \"yes\": true, \"no\": false, \"none\": null, \"list\": [1, {}, []] }");
            Assert.That(file["text"], Is.EqualTo("おはよう！ \"a\" あ\n"));
            Assert.That(file["number"], Is.EqualTo(-150d));
            Assert.That(file["yes"], Is.True);
            Assert.That(file["no"], Is.False);
            Assert.That(file["none"], Is.Null);
            Assert.That(((List<object>)file["list"]).Count, Is.EqualTo(3));
        }

        [TestCase("{\"a\": 1,}")]
        [TestCase("{\"a\" 1}")]
        [TestCase("{\"a\": \"x}")]
        [TestCase("{\"a\": 1} x")]
        [TestCase("{\"a\": 1, \"a\": 2}")]
        [TestCase("{\"a\": \"\\u12\"}")]
        [TestCase("{\"a\": tru}")]
        [TestCase("[1]")]
        [TestCase("")]
        public void JsonRefusesBrokenFiles(string text) => Assert.Throws<FormatException>(() => Json.Object(text));

        [Test]
        public void JsonNamesTheLineOfAnError() =>
            Assert.That(Assert.Throws<FormatException>(() => Json.Object("{\n\"a\": 1\n\"b\": 2}")).Message, Does.Contain("line 3"));

        [Test]
        public void MissingTextsAppearInEnglishAndAreReported()
        {
            var texts = new Texts(Json.Object("{\"a\": \"Olá\"}"), Json.Object("{\"a\": \"Hello\", \"b\": \"Go to: {place}\"}"));
            var missing = new List<string>();
            texts.Missing += missing.Add;
            Assert.That(texts["a"], Is.EqualTo("Olá"));
            Assert.That(texts.With("b", "place", "X"), Is.EqualTo("Go to: X"));
            Assert.That(texts["c"], Is.EqualTo("c"));
            Assert.That(missing, Is.EqualTo(new[] { "b", "c" }));
        }

        [TestCase("{\"start\": \"x\", \"places\": {}}", "x does not exist")]
        [TestCase("{\"start\": \"a\", \"places\": {\"a\": {\"scene\": \"A\", \"doors\": {\"d\": {}}}}}", "no way out")]
        [TestCase("{\"start\": \"a\", \"places\": {\"a\": {\"scene\": \"A\", \"doors\": {\"d\": {\"b\": \"d\"}}}}}", "b, which does not exist")]
        [TestCase("{\"start\": \"a\", \"places\": {\"a\": {\"scene\": \"A\", \"doors\": {\"d\": {\"b\": \"e\"}}}, \"b\": {\"scene\": \"B\", \"doors\": {\"d\": {\"a\": \"d\"}}}}}", "no door e")]
        [TestCase("{\"start\": \"a\", \"places\": {\"a\": {\"scene\": \"A\", \"doors\": {\"d\": {\"b\": \"d\"}}}, \"b\": {\"scene\": \"B\", \"doors\": {\"d\": {\"b\": \"d\"}}}}}", "does not lead back to a")]
        public void PlaceMapRefusesBrokenDoors(string json, string problem) =>
            Assert.That(Assert.Throws<FormatException>(() => PlaceMap.Read(json)).Message, Does.Contain(problem));

        [Test]
        public void EveryPlaceCanBeReachedAndHasAName()
        {
            var map = PlaceMap.Read(Resources.Load<TextAsset>("Content/places").text);
            var texts = Json.Object(Resources.Load<TextAsset>("Content/languages/en/interface").text);
            var found = new HashSet<string> { map.Start };
            for (var open = new Queue<string>(found); open.Count > 0;)
                foreach (var way in map[open.Dequeue()].Doors.SelectMany(d => d.Ways))
                    if (found.Add(way.Place)) open.Enqueue(way.Place);
            Assert.That(found, Is.EquivalentTo(map.Places.Select(p => p.Id)));
            Assert.That(map.Places.Count(), Is.EqualTo(8));
            foreach (var place in map.Places) Assert.That(texts.ContainsKey(place.NameId), place.NameId);
        }
    }
}
