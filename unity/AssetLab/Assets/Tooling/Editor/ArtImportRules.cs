using System;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace NihongoDays.Tooling.Editor
{
    /// <summary>Applies the production standards to every file in Assets/Art.</summary>
    public sealed class ArtImportRules : AssetPostprocessor
    {
        public const string Root = "Assets/Art/";

        const string ColliderPrefix = "COL_";

        public override uint GetVersion() => 2;

        static bool IsArtModel(string path) =>
            path.StartsWith(Root, StringComparison.Ordinal) && path.EndsWith(".fbx", StringComparison.OrdinalIgnoreCase);

        static string MaterialPath(string name) => $"{Root}Materials/{name}.ndmat";

        void OnPreprocessModel()
        {
            if (!IsArtModel(assetPath)) return;
            var importer = (ModelImporter)assetImporter;
            importer.globalScale = 1f;
            importer.useFileScale = true;
            importer.bakeAxisConversion = false;
            importer.preserveHierarchy = true;
            importer.importCameras = false;
            importer.importLights = false;
            importer.importVisibility = false;
            importer.importAnimation = false;
            importer.animationType = ModelImporterAnimationType.None;
            importer.importNormals = ModelImporterNormals.Import;
            importer.importTangents = ModelImporterTangents.CalculateMikk;
            importer.generateSecondaryUV = false; // Blender supplies UV1.
            importer.isReadable = false;
            importer.addCollider = false;
            importer.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;

            // In a fresh clone Unity may reach the model before its materials, which
            // leaves the links empty. This makes it import the model again afterwards.
            foreach (var link in importer.GetExternalObjectMap().Keys.Where(k => k.type == typeof(Material)))
                context.DependsOnArtifact(MaterialPath(link.name));
        }

        void OnPostprocessModel(GameObject root)
        {
            if (!IsArtModel(assetPath)) return;
            foreach (var filter in root.GetComponentsInChildren<MeshFilter>())
                if (filter.name.StartsWith(ColliderPrefix, StringComparison.Ordinal))
                    ConvertToCollider(filter);
        }

        static void ConvertToCollider(MeshFilter filter)
        {
            var mesh = filter.sharedMesh;
            var host = filter.gameObject;
            Object.DestroyImmediate(host.GetComponent<MeshRenderer>());
            Object.DestroyImmediate(filter);
            if (host.name.Contains("_box_"))
            {
                var box = host.AddComponent<BoxCollider>();
                box.center = mesh.bounds.center;
                box.size = mesh.bounds.size;
                Object.DestroyImmediate(mesh);
            }
            else
            {
                var collider = host.AddComponent<MeshCollider>();
                collider.convex = true;
                collider.sharedMesh = mesh;
            }
        }

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Root + "Textures/", StringComparison.Ordinal)) return;
            var importer = (TextureImporter)assetImporter;
            var isNormal = assetPath.EndsWith("_Normal.png", StringComparison.Ordinal);
            importer.textureType = isNormal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            importer.sRGBTexture = assetPath.EndsWith("_BaseColor.png", StringComparison.Ordinal)
                                   || assetPath.EndsWith("_Emission.png", StringComparison.Ordinal);
            importer.alphaIsTransparency = false;
            importer.mipmapEnabled = true;
            importer.maxTextureSize = 2048;
            importer.textureCompression = TextureImporterCompression.CompressedHQ;
        }

        /// <summary>
        /// Points new models at the shared .ndmat materials. Unity stores the links
        /// in the .meta file, so this runs once per model and not again after cloning.
        /// </summary>
        static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] moved, string[] movedFrom)
        {
            foreach (var path in imported.Where(IsArtModel))
            {
                var model = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                if (model == null) continue;
                var importer = (ModelImporter)AssetImporter.GetAtPath(path);
                var embedded = model.GetComponentsInChildren<Renderer>()
                    .SelectMany(r => r.sharedMaterials)
                    .Where(m => m != null && AssetDatabase.GetAssetPath(m) == path)
                    .Distinct();
                var linked = false;
                foreach (var material in embedded)
                {
                    var shared = AssetDatabase.LoadAssetAtPath<Material>(MaterialPath(material.name));
                    if (shared == null)
                    {
                        Debug.LogError($"{path}: no shared material named {material.name}");
                        continue;
                    }
                    importer.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), material.name), shared);
                    linked = true;
                }
                if (linked) importer.SaveAndReimport();
            }
        }
    }
}
