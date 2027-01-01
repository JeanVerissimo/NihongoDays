using System;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>
    /// Builds the Windows player used for performance measurements. From the command line,
    /// -ndScene path measures that scene instead of the ones in the build settings.
    /// </summary>
    public static class ProbeBuild
    {
        const string OutputPath = "Builds/Probe/AssetLab.exe";

        [MenuItem("Nihongo Days/Build Performance Player")]
        public static void Build()
        {
            var arguments = Environment.GetCommandLineArgs();
            var at = Array.IndexOf(arguments, "-ndScene");
            var scenes = at >= 0
                ? new[] { arguments[at + 1] }
                : EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray();
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = scenes,
                locationPathName = OutputPath,
                target = BuildTarget.StandaloneWindows64
            });
            if (report.summary.result != BuildResult.Succeeded)
                throw new InvalidOperationException($"Player build failed: {report.summary.result}");
        }
    }
}
