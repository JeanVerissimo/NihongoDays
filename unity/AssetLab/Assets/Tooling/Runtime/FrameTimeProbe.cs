using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Unity.Profiling;
using Unity.Profiling.LowLevel.Unsafe;
using UnityEngine;

namespace NihongoDays.Tooling
{
    /// <summary>
    /// Records frame times in a player build. Inactive unless the player is
    /// started with: -ndProbe "path/to/result.json"
    /// With -ndProbeTurn the camera turns once around during the samples, to see every side of a room.
    /// </summary>
    public sealed class FrameTimeProbe : MonoBehaviour
    {
        const int WarmupFrames = 300;
        const int SampleFrames = 2000;

        string _outputPath;
        double _secondsToFirstScene;

        [Serializable]
        struct Result
        {
            public string gpu;
            public string graphicsApi;
            public int width;
            public int height;
            public int samples;
            public int gpuSamples;
            public double cpuFrameMsMedian;
            public double cpuFrameMsP95;
            public double gpuFrameMsMedian;
            public double gpuFrameMsP95;
            public double secondsToFirstScene;
            public long drawCallsMax;
            public long trianglesMax;
            public double systemMemoryMb;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void StartIfRequested()
        {
            var args = Environment.GetCommandLineArgs();
            var index = Array.IndexOf(args, "-ndProbe");
            if (index < 0 || index + 1 >= args.Length) return;

            var host = new GameObject(nameof(FrameTimeProbe));
            DontDestroyOnLoad(host);
            var probe = host.AddComponent<FrameTimeProbe>();
            probe._outputPath = args[index + 1];
            probe._secondsToFirstScene = Time.realtimeSinceStartupAsDouble;
        }

        IEnumerator Start()
        {
            Application.runInBackground = true;
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = -1;

            for (var i = 0; i < WarmupFrames; i++) yield return null;

            var cpu = new List<double>(SampleFrames);
            var gpu = new List<double>(SampleFrames);
            var timing = new FrameTiming[1];
            var turn = Array.IndexOf(Environment.GetCommandLineArgs(), "-ndProbeTurn") >= 0 ? Camera.main : null;
            var drawCalls = DrawCallCounters();
            using var triangles = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count");
            using var memory = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "System Used Memory");
            long drawCallsMax = -1, trianglesMax = 0;
            for (var i = 0; i < SampleFrames; i++)
            {
                if (turn != null) turn.transform.Rotate(0f, 360f / SampleFrames, 0f, Space.World);
                FrameTimingManager.CaptureFrameTimings();
                yield return null;
                if (drawCalls.Count > 0) drawCallsMax = Math.Max(drawCallsMax, drawCalls.Sum(c => c.LastValue));
                trianglesMax = Math.Max(trianglesMax, triangles.LastValue);
                if (FrameTimingManager.GetLatestTimings(1, timing) == 0) continue;
                cpu.Add(timing[0].cpuFrameTime);
                // The GPU time is 0 when the driver has no result for the frame.
                if (timing[0].gpuFrameTime > 0) gpu.Add(timing[0].gpuFrameTime);
            }

            foreach (var counter in drawCalls) counter.Dispose();

            var result = new Result
            {
                gpu = SystemInfo.graphicsDeviceName,
                graphicsApi = SystemInfo.graphicsDeviceType.ToString(),
                width = Screen.width,
                height = Screen.height,
                samples = cpu.Count,
                gpuSamples = gpu.Count,
                cpuFrameMsMedian = Percentile(cpu, 0.5),
                cpuFrameMsP95 = Percentile(cpu, 0.95),
                gpuFrameMsMedian = Percentile(gpu, 0.5),
                gpuFrameMsP95 = Percentile(gpu, 0.95),
                secondsToFirstScene = _secondsToFirstScene,
                drawCallsMax = drawCallsMax,
                trianglesMax = trianglesMax,
                systemMemoryMb = Math.Round(memory.LastValue / 1e6, 1)
            };
            File.WriteAllText(_outputPath, JsonUtility.ToJson(result, true));
            Application.Quit(cpu.Count > 0 ? 0 : 1);
        }

        /// <summary>
        /// Unity counts the draw calls of each kind separately, so the total is the sum of all kinds.
        /// Since 6.7 there is also a counter with the total, which must not be added again.
        /// </summary>
        static List<ProfilerRecorder> DrawCallCounters()
        {
            var handles = new List<ProfilerRecorderHandle>();
            ProfilerRecorderHandle.GetAvailable(handles);
            return handles.Select(ProfilerRecorderHandle.GetDescription)
                .Where(d => d.Category == ProfilerCategory.Render && d.Name.EndsWith(" Draw Calls Count"))
                .Select(d => ProfilerRecorder.StartNew(d.Category, d.Name))
                .ToList();
        }

        static double Percentile(List<double> values, double fraction)
        {
            if (values.Count == 0) return -1;
            values.Sort();
            return values[(int)((values.Count - 1) * fraction)];
        }
    }
}
