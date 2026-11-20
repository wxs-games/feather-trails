using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.SceneManagement;

namespace CasualPrototype.Editor
{
    /// <summary>
    /// 一键搭建 01-Movement 原型场景（Gameplay）。
    /// 在 Unity 编辑器菜单中执行：Tools/CasualPrototype/Setup Movement Prototype Scene
    /// </summary>
    public class PrototypeSceneSetup : MonoBehaviour
    {
        [MenuItem("Tools/CasualPrototype/Setup Movement Prototype Scene")]
        public static void SetupMovementScene()
        {
            // 1. 新建场景
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Debug.Log($"[PrototypeSceneSetup] 创建场景: {scene.name}");

            // 2. 创建地面平面
            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Ground";
            ground.transform.position = Vector3.zero;
            ground.transform.localScale = Vector3.one * 20f;
            var groundRenderer = ground.GetComponent<Renderer>();
            groundRenderer.material.color = new Color(0.3f, 0.5f, 0.3f); // 草地绿
            Debug.Log("[PrototypeSceneSetup] 地面已创建");

            // 3. 创建 CombatConfig SO 资产（移动模块使用）
            var coreResourcesDir = "Assets/Scripts/Core/Resources";
            if (!AssetDatabase.IsValidFolder(coreResourcesDir))
            {
                AssetDatabase.CreateFolder("Assets/Scripts/Core", "Resources");
            }

            var combatConfigPath = $"{coreResourcesDir}/CombatConfig.asset";
            var combatConfig = AssetDatabase.LoadAssetAtPath<Core.CombatConfig>(combatConfigPath);
            if (combatConfig == null)
            {
                combatConfig = ScriptableObject.CreateInstance<Core.CombatConfig>();
                AssetDatabase.CreateAsset(combatConfig, combatConfigPath);
                Debug.Log($"[PrototypeSceneSetup] 创建 CombatConfig: {combatConfigPath}");
            }

            // 4. 创建 CameraConfig SO 资产（独立相机模块使用）
            var cameraResourcesDir = "Assets/Scripts/Camera/Resources";
            if (!AssetDatabase.IsValidFolder(cameraResourcesDir))
            {
                AssetDatabase.CreateFolder("Assets/Scripts/Camera", "Resources");
            }

            var cameraConfigPath = $"{cameraResourcesDir}/CameraConfig.asset";
            var cameraConfig = AssetDatabase.LoadAssetAtPath<Camera.CameraConfig>(cameraConfigPath);
            if (cameraConfig == null)
            {
                cameraConfig = ScriptableObject.CreateInstance<Camera.CameraConfig>();
                AssetDatabase.CreateAsset(cameraConfig, cameraConfigPath);
                Debug.Log($"[PrototypeSceneSetup] 创建 CameraConfig: {cameraConfigPath}");
            }

            // 5. 创建主相机（使用独立 CameraController）
            var cameraGO = new GameObject("MainCamera");
            cameraGO.tag = "MainCamera";
            var camera = cameraGO.AddComponent<UnityEngine.Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.2f, 0.3f, 0.4f);
            var cameraController = cameraGO.AddComponent<Camera.CameraController>();
            cameraController.SetConfig(cameraConfig);

            // 6. 创建主角（胶囊体占位）
            var player = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            player.name = "Player";
            player.transform.position = new Vector3(0f, 1f, 0f);
            var movementController = player.AddComponent<Core.MovementController>();
            var movementSettings = new SerializedObject(movementController);
            movementSettings.FindProperty("_combatConfig").objectReferenceValue = combatConfig;
            movementSettings.ApplyModifiedPropertiesWithoutUndo();

            // 7. 相机跟随主角
            cameraController.SetTarget(player.transform);

            // 初始相机位置
            cameraGO.transform.position = player.transform.position + cameraController.CurrentOffset;
            cameraGO.transform.rotation = Quaternion.Euler(55f, 0f, 0f);

            // 8. 创建 InputDetector（DontDestroyOnLoad，挂在空对象）
            var inputDetectorGO = new GameObject("InputDetector");
            inputDetectorGO.AddComponent<Core.InputDetector>();

            // 9. 保存场景
            var sceneDir = "Assets/Scenes/Testing";
            if (!AssetDatabase.IsValidFolder(sceneDir))
            {
                if (!AssetDatabase.IsValidFolder("Assets/Scenes")) AssetDatabase.CreateFolder("Assets", "Scenes");
                AssetDatabase.CreateFolder("Assets/Scenes", "Testing");
            }
            EditorSceneManager.SaveScene(scene, $"{sceneDir}/Gameplay.unity");
            Debug.Log("[PrototypeSceneSetup] 场景已保存: " + sceneDir + "/Gameplay.unity");

            // 10. 刷新资源数据库
            AssetDatabase.Refresh();
            Debug.Log("[PrototypeSceneSetup] 场景搭建完成");
        }
    }
}
