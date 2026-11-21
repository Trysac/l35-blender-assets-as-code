// Trysac Low-Poly Sampler — Unity 6 (URP) editor importer.
// Drop the TrysacSampler folder into Assets/. On import of Models/*.fbx this script:
//   - keeps scale 1 (the FBX are in metres), disables imported cameras/lights and animation;
//   - turns UCX_* children into MeshColliders (convex) and hides their renderers;
//   - lets Unity build the LODGroup from the _LOD0/_LOD1/_LOD2 mesh names;
//   - assigns one shared URP Lit material using Textures/T_Palette_256.png (point filtering).
// Menu "Trysac/Build Sampler Prefabs" saves one prefab per variant under Prefabs/.
// Menu "Trysac/Build Sample Scene From JSON..." places prefabs from Scenes/*.scene.json
// (Blender Z-up (x, y, z) -> Unity Y-up (x, z, y) with rotation about Y = -rot_z).
// NOTE: written for Unity 6 URP; not yet verified in a real Unity project (needs-miguel).
#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEngine;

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
            var shader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");
            mat = new Material(shader) { name = "M_TrysacPalette" };
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "/Textures/T_Palette_256.png");
            mat.SetTexture("_BaseMap", tex);
            mat.mainTexture = tex;
            mat.SetFloat("_Smoothness", 0f);
            AssetDatabase.CreateAsset(mat, path);
            return mat;
        }

        [MenuItem("Trysac/Build Sampler Prefabs")]
        static void BuildPrefabs()
        {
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
            if (string.IsNullOrEmpty(file)) return;
            var doc = JsonUtility.FromJson<SceneDoc>(File.ReadAllText(file));
            var parent = new GameObject(doc.scene);
            foreach (var p in doc.placements)
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/SM_{p.asset}_{p.variant}.prefab");
                if (prefab == null) continue;
                var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent.transform);
                go.transform.position = new Vector3(p.x, p.z, p.y);
                go.transform.rotation = Quaternion.Euler(0f, -p.rot_z, 0f);
            }
        }
    }
}
#endif
