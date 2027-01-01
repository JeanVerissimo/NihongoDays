using System;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>Builds the Windows player used for performance measurements.</summary>
    public static class ProbeBuild
    {
        const string OutputPath = "Builds/Probe/AssetLab.exe";

        [MenuItem("Nihongo Days/Build Performance Player")]
        public static void Build()
        {
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
                locationPathName = OutputPath,
                target = BuildTarget.StandaloneWindows64
            });
            if (report.summary.result != BuildResult.Succeeded)
                throw new InvalidOperationException($"Player build failed: {report.summary.result}");
        }
    }
}
