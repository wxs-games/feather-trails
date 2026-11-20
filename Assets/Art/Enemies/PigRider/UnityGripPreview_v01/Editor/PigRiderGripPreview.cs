using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Weixin.ArtPreview.Editor
{
    public sealed class PigRiderGripPreview : EditorWindow
    {
        public const string Folder = "Assets/Art/Enemies/PigRider/UnityGripPreview_v01";
        public const string ScenePath = Folder + "/PigRider_Grip_Preview.unity";
        private const string PigPath = Folder + "/Pig_Grip_Animated.fbx";
        private const string BikePath = Folder + "/Scooter_Separate.fbx";
        private const string RideName = "Ride_Grip_Hold";
        private const string ReleaseName = "Dismount_Release_Hands";

        [Serializable] private sealed class Manifest { public MaterialInfo[] materials; }
        [Serializable] private sealed class MaterialInfo
        {
            public string name;
            public float[] color;
            public float roughness;
            public float metallic;
            public string texture;
        }

        [SerializeField] private GameObject _rider;
        [SerializeField] private Transform _assembly;
        [SerializeField] private Camera _camera;
        [SerializeField] private AnimationClip _ride;
        [SerializeField] private AnimationClip _release;
        [SerializeField] private float _cameraHeight = 19f;
        [SerializeField] private float _cameraAngle = 55f;
        private Animator _animator;
        private AnimationClip _current;
        private double _started;
        private float _sampleTime;
        private bool _playing;
        private bool _enlarged;
        private int _heading;

        [MenuItem("Tools/Art Preview/Pig Rider Grip")]
        public static void OpenWindow()
        {
            var window = GetWindow<PigRiderGripPreview>("骑车猪预览");
            window.minSize = new Vector2(300f, 250f);
            window.Bind();
            window.Show();
        }

        public static string Build()
        {
            if (EditorApplication.isPlaying)
                throw new InvalidOperationException("Exit Play mode before creating the preview.");
            for (var i = 0; i < SceneManager.sceneCount; i++)
                if (SceneManager.GetSceneAt(i).isDirty)
                    throw new InvalidOperationException("An open scene has unsaved changes; it was preserved.");
            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(ScenePath) != null)
                throw new InvalidOperationException("Preview scene already exists; refusing to rebuild it.");

            ConfigureImporter(PigPath, true);
            ConfigureImporter(BikePath, false);
            var manifest = JsonUtility.FromJson<Manifest>(File.ReadAllText(Folder + "/import_manifest.json"));
            var materials = new Dictionary<string, Material>();
            Directory.CreateDirectory(Folder + "/Materials");
            foreach (var info in manifest.materials)
            {
                var material = new Material(Shader.Find("Standard")) { name = info.name };
                material.color = new Color(info.color[0], info.color[1], info.color[2], info.color[3]).gamma;
                material.SetFloat("_Glossiness", 1f - info.roughness);
                material.SetFloat("_Metallic", info.metallic);
                if (!string.IsNullOrEmpty(info.texture))
                {
                    var path = Folder + "/" + info.texture;
                    var textureImporter = (TextureImporter)AssetImporter.GetAtPath(path);
                    textureImporter.maxTextureSize = 2048;
                    textureImporter.sRGBTexture = true;
                    textureImporter.SaveAndReimport();
                    material.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(path);
                    material.color = Color.white;
                }
                AssetDatabase.CreateAsset(material, Folder + "/Materials/" + info.name + ".mat");
                materials.Add(info.name, material);
            }

            var ride = FindClip(RideName);
            var release = FindClip(ReleaseName);
            var controller = AnimatorController.CreateAnimatorControllerAtPath(Folder + "/PigRider_Grip_Preview.controller");
            var machine = controller.layers[0].stateMachine;
            var rideState = machine.AddState(RideName);
            rideState.motion = ride;
            var releaseState = machine.AddState(ReleaseName);
            releaseState.motion = release;
            machine.defaultState = rideState;

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var assembly = new GameObject("PigRider_Preview_Assembly");
            assembly.transform.rotation = Quaternion.Euler(0f, 90f, 0f);
            var pig = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PigPath));
            pig.name = "Pig_Animated_Separate";
            pig.transform.SetParent(assembly.transform, false);
            var bike = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(BikePath));
            bike.name = "Scooter_Separate";
            bike.transform.SetParent(assembly.transform, false);
            AssignMaterials(pig, materials);
            AssignMaterials(bike, materials);
            var animator = pig.GetComponent<Animator>();
            if (animator == null) animator = pig.AddComponent<Animator>();
            animator.runtimeAnimatorController = controller;
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            foreach (var skin in pig.GetComponentsInChildren<SkinnedMeshRenderer>())
            {
                skin.quality = SkinQuality.Bone4;
                skin.updateWhenOffscreen = true;
            }
            // Save an actual grip pose on the preview instance so it is visible outside Play mode.
            ride.SampleAnimation(pig, 0f);

            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Preview_Ground";
            ground.transform.localScale = Vector3.one * 6f;
            var groundMaterial = new Material(Shader.Find("Standard")) { color = new Color(.29f, .38f, .24f) };
            groundMaterial.SetFloat("_Glossiness", .05f);
            AssetDatabase.CreateAsset(groundMaterial, Folder + "/Materials/Preview_Ground.mat");
            ground.GetComponent<Renderer>().sharedMaterial = groundMaterial;

            var lightObject = new GameObject("Preview_Directional_Light");
            var light = lightObject.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.1f;
            light.shadows = LightShadows.Soft;
            lightObject.transform.rotation = Quaternion.Euler(48f, -35f, 0f);
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(.58f, .60f, .65f);
            RenderSettings.skybox = null;

            var cameraObject = new GameObject("Preview_Main_Camera");
            cameraObject.tag = "MainCamera";
            var camera = cameraObject.AddComponent<Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(.22f, .28f, .19f);
            camera.fieldOfView = 60f;
            camera.nearClipPlane = .1f;
            camera.farClipPlane = 100f;
            cameraObject.AddComponent<AudioListener>();
            ReadCameraSettings(out var height, out var angle);
            SetCamera(camera, height, angle, false);
            EditorSceneManager.SaveScene(scene, ScenePath);
            AssetDatabase.SaveAssets();
            Selection.activeGameObject = assembly;
            OpenWindow();
            return ScenePath;
        }

        private static void ConfigureImporter(string path, bool animated)
        {
            var importer = (ModelImporter)AssetImporter.GetAtPath(path);
            importer.importAnimation = animated;
            importer.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            if (animated)
            {
                importer.animationType = ModelImporterAnimationType.Generic;
                importer.animationCompression = ModelImporterAnimationCompression.Off;
                importer.skinWeights = ModelImporterSkinWeights.Custom;
                importer.maxBonesPerVertex = 4;
                var clips = importer.defaultClipAnimations;
                foreach (var clip in clips)
                {
                    var separator = clip.name.LastIndexOf('|');
                    clip.name = separator >= 0 ? clip.name.Substring(separator + 1) : clip.name;
                    clip.loopTime = clip.name == RideName;
                    clip.lockRootRotation = true;
                    clip.lockRootHeightY = true;
                    clip.lockRootPositionXZ = true;
                }
                importer.clipAnimations = clips;
            }
            importer.SaveAndReimport();
        }

        private static void AssignMaterials(GameObject root, Dictionary<string, Material> materials)
        {
            foreach (var renderer in root.GetComponentsInChildren<Renderer>(true))
            {
                var slots = renderer.sharedMaterials;
                for (var i = 0; i < slots.Length; i++)
                    if (slots[i] != null && materials.TryGetValue(slots[i].name, out var material)) slots[i] = material;
                renderer.sharedMaterials = slots;
            }
        }

        private static AnimationClip FindClip(string name)
        {
            foreach (var asset in AssetDatabase.LoadAllAssetsAtPath(PigPath))
                if (asset is AnimationClip clip && clip.name == name) return clip;
            throw new InvalidOperationException("Missing animation clip: " + name);
        }

        private static void ReadCameraSettings(out float height, out float angle)
        {
            var config = new SerializedObject(AssetDatabase.LoadAssetAtPath<ScriptableObject>("Assets/Settings/Gameplay_CameraConfig.asset"));
            height = config.FindProperty("_cameraDistance").floatValue;
            angle = config.FindProperty("_cameraAngle").floatValue;
        }

        private static void SetCamera(Camera camera, float height, float angle, bool enlarged)
        {
            var vertical = enlarged ? 4.5f : height;
            var target = enlarged ? Vector3.up : Vector3.zero;
            camera.transform.position = target + new Vector3(0f, vertical, -vertical / Mathf.Tan(angle * Mathf.Deg2Rad));
            camera.transform.rotation = Quaternion.Euler(angle, 0f, 0f);
        }

        private void OnEnable()
        {
            EditorApplication.update += Tick;
            EditorApplication.playModeStateChanged += OnPlayModeChanged;
            if (SceneManager.GetActiveScene().path == ScenePath) Bind();
        }

        private void OnDisable()
        {
            EditorApplication.update -= Tick;
            EditorApplication.playModeStateChanged -= OnPlayModeChanged;
            StopSampling();
        }

        private void OnPlayModeChanged(PlayModeStateChange state)
        {
            if (state == PlayModeStateChange.ExitingEditMode) StopSampling();
        }

        private void Bind()
        {
            if (SceneManager.GetActiveScene().path != ScenePath) return;
            foreach (var root in SceneManager.GetActiveScene().GetRootGameObjects())
            {
                if (root.name == "PigRider_Preview_Assembly")
                {
                    _assembly = root.transform;
                    _rider = root.transform.GetChild(0).gameObject;
                    _animator = _rider.GetComponent<Animator>();
                }
                if (root.TryGetComponent<Camera>(out var camera)) _camera = camera;
            }
            _ride = FindClip(RideName);
            _release = FindClip(ReleaseName);
            ReadCameraSettings(out _cameraHeight, out _cameraAngle);
        }

        private void OnGUI()
        {
            if (_rider == null || _camera == null)
            {
                EditorGUILayout.HelpBox("请先打开 PigRider_Grip_Preview 独立场景。", MessageType.Info);
                if (GUILayout.Button("绑定当前预览场景")) Bind();
                return;
            }
            EditorGUILayout.LabelField("骑行：双手始终握把", EditorStyles.boldLabel);
            if (GUILayout.Button("骑行 · 持续握把", GUILayout.Height(32f))) Preview(false);
            if (GUILayout.Button("下车 · 松把抬手（单次）", GUILayout.Height(32f))) Preview(true);
            EditorGUILayout.LabelField("下车预览仅含手部；整人跳车尚未制作。", EditorStyles.wordWrappedLabel);
            EditorGUI.BeginChangeCheck();
            var enlarged = EditorGUILayout.Toggle("放大检查（保持俯视角）", _enlarged);
            if (EditorGUI.EndChangeCheck())
            {
                _enlarged = enlarged;
                SetCamera(_camera, _cameraHeight, _cameraAngle, enlarged);
                UnityEditorInternal.InternalEditorUtility.RepaintAllViews();
            }
            if (GUILayout.Button("转向 45°"))
            {
                _heading = (_heading + 45) % 360;
                _assembly.rotation = Quaternion.Euler(0f, 90f + _heading, 0f);
                UnityEditorInternal.InternalEditorUtility.RepaintAllViews();
            }
            EditorGUILayout.LabelField("当前动作", _current != null ? _current.name : RideName);
            EditorGUILayout.LabelField("动作时间", _sampleTime.ToString("F2") + " 秒");
        }

        public void Preview(bool release)
        {
            if (_rider == null) Bind();
            _current = release ? _release : _ride;
            _started = EditorApplication.timeSinceStartup;
            _sampleTime = 0f;
            _playing = release;
            if (EditorApplication.isPlaying)
            {
                _animator.Play(release ? ReleaseName : RideName, 0, 0f);
                return;
            }
            if (!AnimationMode.InAnimationMode()) AnimationMode.StartAnimationMode();
            Sample();
        }

        private void Tick()
        {
            if (!_playing || _rider == null || EditorApplication.isPlaying) return;
            _sampleTime = Mathf.Min((float)(EditorApplication.timeSinceStartup - _started), _current.length);
            Sample();
            if (_sampleTime >= _current.length) _playing = false;
            Repaint();
        }

        private void Sample()
        {
            AnimationMode.BeginSampling();
            AnimationMode.SampleAnimationClip(_rider, _current, _sampleTime);
            AnimationMode.EndSampling();
            UnityEditorInternal.InternalEditorUtility.RepaintAllViews();
        }

        private void StopSampling()
        {
            _playing = false;
            if (AnimationMode.InAnimationMode()) AnimationMode.StopAnimationMode();
        }
    }
}
