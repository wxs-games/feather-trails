using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace CasualPrototype.Editor
{
    /// <summary>
    /// 把 P0-2 生成的 2D HUD 精灵套用到当前场景的 HUD：
    /// 顶栏的倒计时、波次与暂停使用 HudCanvas 预制体的分栏。
    /// HP 爱心仍由 HudHeart3DView 的 3D 心形负责；这里只把 2D Image 锚点保持原位。
    /// </summary>
    public static class HudLayoutSetup
    {
        private const string SpriteFolder = "Assets/Art/UI/HUD/";

        [MenuItem("Tools/HUD/Apply 2D HUD Layout")]
        public static void ApplyMenu()
        {
            Debug.Log("[HudLayoutSetup] " + ApplyToActiveHud());
        }

        /// <summary>对当前激活场景的 HUD 套用布局；返回摘要，便于 execute_code 读取。</summary>
        public static string ApplyToActiveHud()
        {
            var activeScene = SceneManager.GetActiveScene();
            GameObject hud = null;
            foreach (var root in activeScene.GetRootGameObjects())
            {
                if (root.name == "HUD") { hud = root; break; }
            }
            if (hud == null) return "HUD not found in active scene " + activeScene.path;

            var safeArea = hud.transform.Find("SafeArea");
            Transform parent = safeArea != null ? safeArea : hud.transform;

            var topBar = FindChild<Image>(parent, "TopBar");
            var timerText = FindChild<TMP_Text>(parent, "TimerText");
            var waveText = FindChild<TMP_Text>(parent, "WaveText");
            var pauseButton = FindChild<Image>(parent, "PauseButton");
            var hpBar = FindChild<RectTransform>(parent, "HPBar");
            if (topBar == null || timerText == null || waveText == null || pauseButton == null || hpBar == null)
            {
                return "missing HUD elements: top=" + (topBar != null) + " timer=" + (timerText != null)
                       + " wave=" + (waveText != null) + " pause=" + (pauseButton != null) + " hp=" + (hpBar != null);
            }

            var topSprite = LoadSprite("ui_hud_topbar");
            var timerSprite = LoadSprite("ui_hud_timer_capsule");
            var waveSprite = LoadSprite("ui_hud_wave_capsule");
            var pauseSprite = LoadSprite("ui_hud_pause_button");
            if (topSprite == null || timerSprite == null || waveSprite == null || pauseSprite == null)
            {
                return "missing sprites: top=" + (topSprite != null) + " timer=" + (timerSprite != null)
                       + " wave=" + (waveSprite != null) + " pause=" + (pauseSprite != null);
            }

            var darkText = new Color(0.22f, 0.22f, 0.22f, 1f);
            var template = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Prefabs/UI/HudCanvas.prefab").transform;

            // TimerText / WaveText 在 TopBar 预制体实例内，不能改父级；
            // 胶囊改为 TopBar 的子物体并插到文字之前，保证白底在文字后面。

            // 顶栏：1000×160，白色 88% 半透明，九宫格
            SetRect(topBar.rectTransform, new Vector2(0f, 1f), new Vector2(1f, 1f), new Vector2(0.5f, 1f),
                Vector2.zero, new Vector2(-80f, 160f));
            topBar.sprite = topSprite;
            topBar.type = Image.Type.Sliced;
            topBar.color = new Color(1f, 1f, 1f, 0.88f);
            topBar.raycastTarget = false;
            EditorUtility.SetDirty(topBar);

            var timerCapsule = EnsureCapsule(topBar.transform, "TimerCapsule", timerSprite);
            var waveCapsule = EnsureCapsule(topBar.transform, "WaveCapsule", waveSprite);

            int timerIndex = timerText.transform.GetSiblingIndex();
            timerCapsule.transform.SetSiblingIndex(timerIndex);
            waveCapsule.transform.SetSiblingIndex(timerIndex + 1);

            var timerRect = (RectTransform)timerText.transform;
            var waveRect = (RectTransform)waveText.transform;
            CopyRect(FindChild<RectTransform>(template, "TimerText"), timerRect);
            CopyRect(FindChild<RectTransform>(template, "WaveText"), waveRect);
            CopyRect(timerRect, timerCapsule.rectTransform);
            CopyRect(waveRect, waveCapsule.rectTransform);
            timerText.alignment = TextAlignmentOptions.Center;
            timerText.color = darkText;
            timerText.fontSize = 72f;
            EditorUtility.SetDirty(timerText);

            waveText.alignment = TextAlignmentOptions.Center;
            waveText.color = darkText;
            waveText.fontSize = 48f;
            EditorUtility.SetDirty(waveText);

            CopyRect(FindChild<RectTransform>(template, "PauseButton"), pauseButton.rectTransform);
            pauseButton.sprite = pauseSprite;
            pauseButton.type = Image.Type.Sliced;
            pauseButton.color = Color.white;
            EditorUtility.SetDirty(pauseButton);

            var label = FindChild<TMP_Text>(pauseButton.transform, "Label");
            if (label != null)
            {
                label.alignment = TextAlignmentOptions.Center;
                label.color = new Color(0.23f, 0.23f, 0.23f, 1f);
                label.fontSize = 48f;
                EditorUtility.SetDirty(label);
            }

            // HP 行上移到顶栏下方 30px；Heart1-3 是 HPBar 的子物体，会一起移动
            SetRect(hpBar, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(0f, 1f),
                new Vector2(40f, -190f), new Vector2(296f, 88f));
            EditorUtility.SetDirty(hpBar);

            EditorSceneManager.MarkSceneDirty(hud.scene);
            return "HUD layout applied from HudCanvas prefab";
        }

        private static void CopyRect(RectTransform source, RectTransform target) =>
            SetRect(target, source.anchorMin, source.anchorMax, source.pivot, source.anchoredPosition, source.sizeDelta);

        private static Sprite LoadSprite(string fileName)
        {
            return AssetDatabase.LoadAssetAtPath<Sprite>(SpriteFolder + fileName + ".png");
        }

        private static T FindChild<T>(Transform parent, string name) where T : Component
        {
            var all = parent.GetComponentsInChildren<T>(true);
            for (int i = 0; i < all.Length; i++)
            {
                if (all[i].name == name) return all[i];
            }
            return null;
        }

        private static Image EnsureCapsule(Transform parent, string name, Sprite sprite)
        {
            var existing = parent.Find(name);
            if (existing == null && parent.parent != null) existing = parent.parent.Find(name);
            if (existing != null && existing.parent != parent) existing.SetParent(parent, false);
            Image image;
            if (existing != null)
            {
                image = existing.GetComponent<Image>();
            }
            else
            {
                var go = new GameObject(name, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
                go.transform.SetParent(parent, false);
                Undo.RegisterCreatedObjectUndo(go, "Create " + name);
                image = go.GetComponent<Image>();
            }

            image.sprite = sprite;
            image.type = Image.Type.Sliced;
            image.color = Color.white;
            image.raycastTarget = false;
            EditorUtility.SetDirty(image);
            return image;
        }

        private static void SetRect(RectTransform rt, Vector2 anchorMin, Vector2 anchorMax, Vector2 pivot,
            Vector2 anchoredPosition, Vector2 sizeDelta)
        {
            rt.anchorMin = anchorMin;
            rt.anchorMax = anchorMax;
            rt.pivot = pivot;
            rt.anchoredPosition = anchoredPosition;
            rt.sizeDelta = sizeDelta;
            EditorUtility.SetDirty(rt);
        }
    }
}
