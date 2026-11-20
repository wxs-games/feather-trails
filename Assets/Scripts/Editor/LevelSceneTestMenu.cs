using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace CasualPrototype.Editor
{
    /// <summary>直接打开并运行指定关卡，不修改玩家的解锁记录。</summary>
    [InitializeOnLoad]
    public static class LevelSceneTestMenu
    {
        private static SceneAsset _previousStart;
        private static bool _testRunning;

        static LevelSceneTestMenu()
        {
            EditorApplication.playModeStateChanged += state =>
            {
                if (state != PlayModeStateChange.EnteredEditMode) return;
                SessionState.EraseBool("CasualPrototype.LevelSceneTest");
                if (!_testRunning) return;
                EditorSceneManager.playModeStartScene = _previousStart;
                _testRunning = false;
            };
        }

        [MenuItem("Tools/关卡测试/直接运行第一关")]
        public static void TestLevel1() => StartTest("Assets/Scenes/Production/Level_01_Grassland.unity");

        [MenuItem("Tools/关卡测试/直接运行第二关")]
        public static void TestLevel2() => StartTest("Assets/Scenes/Production/Level_02_Desert.unity");

        [MenuItem("Tools/关卡测试/直接运行第三关")]
        public static void TestLevel3() => StartTest("Assets/Scenes/Production/Level_03_Ruins.unity");

        private static void StartTest(string path)
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) return;
            var scene = AssetDatabase.LoadAssetAtPath<SceneAsset>(path);
            if (scene == null) { Debug.LogError("关卡场景不存在：" + path); return; }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            EditorSceneManager.OpenScene(path);
            _previousStart = EditorSceneManager.playModeStartScene;
            _testRunning = true;
            SessionState.SetBool("CasualPrototype.LevelSceneTest", true);
            EditorSceneManager.playModeStartScene = scene;
            EditorApplication.isPlaying = true;
        }
    }
}
