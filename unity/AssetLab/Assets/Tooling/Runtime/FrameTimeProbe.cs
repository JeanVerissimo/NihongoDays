using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace NihongoDays.Tooling
{
    /// <summary>
    /// Records frame times in a player build. Inactive unless the player is
    /// started with: -ndProbe "path/to/result.json"
    /// </summary>
    public sealed class FrameTimeProbe : MonoBehaviour
    {
        const int WarmupFrames = 300;
        const int SampleFrames = 2000;

        string _outputPath;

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
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void StartIfRequested()
        {
            var args = Environment.GetCommandLineArgs();
            var index = Array.IndexOf(args, "-ndProbe");
            if (index < 0 || index + 1 >= args.Length) return;

            var host = new GameObject(nameof(FrameTimeProbe));
            DontDestroyOnLoad(host);
            host.AddComponent<FrameTimeProbe>()._outputPath = args[index + 1];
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
            for (var i = 0; i < SampleFrames; i++)
            {
                FrameTimingManager.CaptureFrameTimings();
                yield return null;
                if (FrameTimingManager.GetLatestTimings(1, timing) == 0) continue;
                cpu.Add(timing[0].cpuFrameTime);
                // The GPU time is 0 when the driver has no result for the frame.
                if (timing[0].gpuFrameTime > 0) gpu.Add(timing[0].gpuFrameTime);
            }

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
                gpuFrameMsP95 = Percentile(gpu, 0.95)
            };
            File.WriteAllText(_outputPath, JsonUtility.ToJson(result, true));
            Application.Quit(cpu.Count > 0 ? 0 : 1);
        }

        static double Percentile(List<double> values, double fraction)
        {
            if (values.Count == 0) return -1;
            values.Sort();
            return values[(int)((values.Count - 1) * fraction)];
        }
    }
}
