using CasualPrototype.UI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace CasualPrototype.Editor
{
    /// <summary>只接线加载场景现有组件，不重建场景或覆盖其他组件。</summary>
    [InitializeOnLoad]
    public static class OpeningComicSetup
    {
        private const string ScenePath = "Assets/Scenes/Production/BootstrapLoading_v01.unity";
        private const string Folder = "Assets/Art/UI/Concept/OpeningComic/Portrait_9x19_5/";
        private static readonly string[] Files =
        {
            "Opening_01_9x19_5.png", "Opening_02_9x19_5.png", "Opening_03_9x19_5.png",
            "Opening_04_9x19_5.png", "Opening_05_9x19_5.png", "Opening_06_9x19_5.png"
        };

        static OpeningComicSetup()
        {
            EditorApplication.delayCall += ConfigureOpenScene;
            EditorSceneManager.sceneOpened += OnSceneOpened;
        }

        private static void OnSceneOpened(Scene scene, OpenSceneMode mode) => ConfigureScene(scene);

        [MenuItem("Tools/UI/Connect Opening Comic")]
        public static void ConfigureOpenScene() => ConfigureScene(SceneManager.GetSceneByPath(ScenePath));

        private static void ConfigureScene(Scene scene)
        {
            if (scene.path != ScenePath) return;
            if (!scene.IsValid() || !scene.isLoaded || EditorApplication.isPlayingOrWillChangePlaymode) return;
            RealLoadingScreen loader = null;
            foreach (var root in scene.GetRootGameObjects())
            {
                loader = root.GetComponentInChildren<RealLoadingScreen>(true);
                if (loader != null) break;
            }
            if (loader == null) { Debug.LogError("[OpeningComicSetup] Loading component missing."); return; }
            var serialized = new SerializedObject(loader);
            var background = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/UI/Concept/Login/Login_Background_Concept_v01.png");
            var panelSprite = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/Art/UI/HUD/ui_hud_topbar.png");
            var buttonSprite = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/Art/UI/HUD/ui_hud_timer_capsule.png");
            var panels = serialized.FindProperty("_comicPanels");
            bool matches = panels.arraySize == Files.Length && serialized.FindProperty("_loginBackground").objectReferenceValue == background && serialized.FindProperty("_loginPanelSprite").objectReferenceValue == panelSprite && serialized.FindProperty("_loginButtonSprite").objectReferenceValue == buttonSprite;
            var textures = new Texture2D[Files.Length];
            for (int i = 0; i < Files.Length; i++)
            {
                textures[i] = AssetDatabase.LoadAssetAtPath<Texture2D>(Folder + Files[i]);
                if (textures[i] == null) { Debug.LogError("[OpeningComicSetup] Missing " + Files[i]); return; }
                if (matches && panels.GetArrayElementAtIndex(i).objectReferenceValue != textures[i]) matches = false;
            }
            if (matches) return;
            bool wasDirty = scene.isDirty;
            serialized.FindProperty("_loginBackground").objectReferenceValue = background;
            serialized.FindProperty("_loginPanelSprite").objectReferenceValue = panelSprite;
            serialized.FindProperty("_loginButtonSprite").objectReferenceValue = buttonSprite;
            panels.arraySize = textures.Length;
            for (int i = 0; i < textures.Length; i++) panels.GetArrayElementAtIndex(i).objectReferenceValue = textures[i];
            serialized.ApplyModifiedProperties();
            EditorSceneManager.MarkSceneDirty(scene);
            if (wasDirty)
                Debug.LogWarning("[OpeningComicSetup] Connected in the open scene. Scene had unsaved changes; save it to persist the comic references.");
            else if (!EditorSceneManager.SaveScene(scene))
                Debug.LogError("[OpeningComicSetup] Could not save loading scene.");
            else
                Debug.Log("[OpeningComicSetup] Comic references connected and scene saved.");
        }
    }
}
