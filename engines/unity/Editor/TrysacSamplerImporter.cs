// Trysac Low-Poly Sampler — Unity 6 (URP) editor importer.
// Drop the TrysacSampler folder into Assets/. On import of Models/*.fbx this script:
//   - keeps scale 1 (the FBX are in metres), disables imported cameras/lights and animation;
//   - turns UCX_* children into MeshColliders (convex) and hides their renderers;
//   - lets Unity build the LODGroup from the _LOD0/_LOD1/_LOD2 mesh names;
//   - assigns one shared material (URP Lit, or Standard without a render pipeline) using Textures/T_Palette_256.png (point filtering).
// Menu "Trysac/Build Sampler Prefabs" saves one prefab per variant under Prefabs/.
// Menu "Trysac/Build Sample Scene From JSON..." places prefabs from Scenes/*.scene.json
// (Blender Z-up (x, y, z) -> Unity Y-up (-x, z, -y), the axes Unity gives the imported FBX,
// with rotation about Y = -rot_z).
#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Trysac.Sampler.Editor
{
    public class TrysacSamplerImporter : AssetPostprocessor
    {
        const string Root = "Assets/TrysacSampler";

        bool Ours => assetPath.Replace('\\', '/').StartsWith(Root + "/Models/");

        void OnPreprocessModel()
        {
            if (!Ours) return;
            var importer = (ModelImporter)assetImporter;
            importer.globalScale = 1f;
            importer.useFileScale = true;
            importer.importCameras = false;
            importer.importLights = false;
            importer.importAnimation = false;
            importer.materialImportMode = ModelImporterMaterialImportMode.None;
            importer.isReadable = false;
        }

        void OnPreprocessTexture()
        {
            if (!assetPath.Replace('\\', '/').EndsWith("TrysacSampler/Textures/T_Palette_256.png")) return;
            var t = (TextureImporter)assetImporter;
            t.filterMode = FilterMode.Point;
            t.mipmapEnabled = false;
            t.textureCompression = TextureImporterCompression.Uncompressed;
        }

        void OnPostprocessModel(GameObject root)
        {
            if (!Ours) return;
            var mat = PaletteMaterial();
            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                if (r.name.StartsWith("UCX_"))
                {
                    var mf = r.GetComponent<MeshFilter>();
                    var col = r.gameObject.AddComponent<MeshCollider>();
                    col.sharedMesh = mf != null ? mf.sharedMesh : null;
                    col.convex = true;
                    Object.DestroyImmediate(r);
                    if (mf != null) Object.DestroyImmediate(mf);
                    continue;
                }
                r.sharedMaterial = mat;
            }
        }

        static Material PaletteMaterial()
        {
            var path = Root + "/Materials/M_TrysacPalette.mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat != null) return mat;
            Directory.CreateDirectory(Root + "/Materials");
            mat = new Material(PipelineShader()) { name = "M_TrysacPalette" };
            SetUp(mat);
            AssetDatabase.CreateAsset(mat, path);
            return mat;
        }

        static Shader PipelineShader()
        {
            var urp = GraphicsSettings.currentRenderPipeline != null
                ? Shader.Find("Universal Render Pipeline/Lit") : null;
            return urp != null ? urp : Shader.Find("Standard");
        }

        static void SetUp(Material mat)
        {
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "/Textures/T_Palette_256.png");
            if (mat.HasProperty("_BaseMap")) mat.SetTexture("_BaseMap", tex);
            if (mat.HasProperty("_MainTex")) mat.SetTexture("_MainTex", tex);
            if (mat.HasProperty("_Smoothness")) mat.SetFloat("_Smoothness", 0f);
            if (mat.HasProperty("_Glossiness")) mat.SetFloat("_Glossiness", 0f);
        }

        // The first import can run before the pipeline's shader or the palette is ready,
        // and a project can change pipeline later: the menu commands set the material again.
        static void RefreshMaterial()
        {
            var mat = PaletteMaterial();
            mat.shader = PipelineShader();
            SetUp(mat);
            EditorUtility.SetDirty(mat);
        }

        [MenuItem("Trysac/Build Sampler Prefabs")]
        public static void BuildPrefabs()
        {
            RefreshMaterial();
            Directory.CreateDirectory(Root + "/Prefabs");
            foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { Root + "/Models" }))
            {
                var p = AssetDatabase.GUIDToAssetPath(guid);
                var model = AssetDatabase.LoadAssetAtPath<GameObject>(p);
                var inst = (GameObject)PrefabUtility.InstantiatePrefab(model);
                PrefabUtility.SaveAsPrefabAsset(inst, $"{Root}/Prefabs/{model.name}.prefab");
                Object.DestroyImmediate(inst);
            }
            AssetDatabase.SaveAssets();
        }

        [System.Serializable] class Placement { public string asset; public string variant; public float x, y, z; public int rot_z; }
        [System.Serializable] class SceneDoc { public string scene; public Placement[] placements; }

        [MenuItem("Trysac/Build Sample Scene From JSON...")]
        static void BuildScene()
        {
            var file = EditorUtility.OpenFilePanel("scene.json", Root + "/Scenes", "json");
            if (!string.IsNullOrEmpty(file)) BuildSceneFrom(file);
        }

        public static GameObject BuildSceneFrom(string file)
        {
            RefreshMaterial();
            var doc = JsonUtility.FromJson<SceneDoc>(File.ReadAllText(file));
            var parent = new GameObject(doc.scene);
            foreach (var p in doc.placements)
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/SM_{p.asset}_{p.variant}.prefab");
                if (prefab == null)
                {
                    Debug.LogWarning($"No prefab for SM_{p.asset}_{p.variant}: run Trysac/Build Sampler Prefabs first.");
                    continue;
                }
                var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent.transform);
                go.transform.position = new Vector3(-p.x, p.z, -p.y);
                go.transform.rotation = Quaternion.Euler(0f, -p.rot_z, 0f);
            }
            return parent;
        }
    }
}
#endif
