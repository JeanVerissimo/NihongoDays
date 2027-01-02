using System;
using System.Linq;
using NihongoDays.Game.Core;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace NihongoDays.Game.Editor
{
    /// <summary>Builds the Windows game with all places.</summary>
    public static class GameBuild
    {
        public const string GameScene = "Assets/Game/Scenes/Game.unity";
        const string OutputPath = "Builds/Game/Nihongo Days.exe";

        [MenuItem("Nihongo Days/Build Game")]
        public static void Build()
        {
            PeopleBuild.Build();
            var map = PlaceMap.Read(Resources.Load<TextAsset>("Content/places").text);
            var places = map.Places.Select(p => $"Assets/Art/Environments/{p.Scene}/Generated/{p.Scene}.unity");
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = places.Prepend(GameScene).ToArray(),
                locationPathName = OutputPath,
                target = BuildTarget.StandaloneWindows64
            });
            if (report.summary.result != BuildResult.Succeeded)
                throw new InvalidOperationException($"The game could not be built: {report.summary.result}");
        }
    }
}
