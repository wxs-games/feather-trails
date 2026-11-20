using System;
using System.Security.Cryptography;
using System.Text;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace CasualPrototype.UI
{
    /// <summary>本机演示账号，仅用于原型，不是线上认证。</summary>
    public sealed class LocalLoginView : MonoBehaviour
    {
        private TMP_InputField _account;
        private TMP_InputField _password;
        private TMP_Text _message;
        private Action<string> _success;
        private GameObject _eventSystem;
        private GameObject _migrationPanel;
        private string _pendingAccount;

        public static string AccountKey(string value)
        {
            using (var sha = SHA256.Create())
                return BitConverter.ToString(sha.ComputeHash(Encoding.UTF8.GetBytes(value))).Replace("-", "");
        }

        public static bool TryShow(Transform parent, TMP_Text fontSource, Texture2D background, Sprite panelSprite, Sprite buttonSprite, Action<string> success)
        {
            if (parent == null || fontSource == null || fontSource.font == null) return false;
            var root = new GameObject("LocalLogin", typeof(RectTransform), typeof(LocalLoginView));
            root.transform.SetParent(parent, false);
            var view = root.GetComponent<LocalLoginView>();
            view._success = success;
            view.Build(fontSource.font, background, panelSprite, buttonSprite);
            return true;
        }

        private void Build(TMP_FontAsset font, Texture2D background, Sprite panelSprite, Sprite buttonSprite)
        {
            Bounds((RectTransform)transform, Vector2.zero, Vector2.one);
            if (EventSystem.current == null)
                _eventSystem = new GameObject("LoginEventSystem", typeof(EventSystem), typeof(StandaloneInputModule));
            var overlay = gameObject.AddComponent<RawImage>();
            overlay.texture = background;
            overlay.color = background != null ? Color.white : new Color(0.12f, 0.32f, 0.16f, 1f);
            if (background != null) { var fit = gameObject.AddComponent<AspectRatioFitter>(); fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent; fit.aspectRatio = (float)background.width / background.height; }
            var safe = Rect("SafeArea", transform, Vector2.zero, Vector2.one);
            safe.gameObject.AddComponent<SafeAreaFitter>();
            var panel = Rect("Card", safe, new Vector2(0.07f, 0.08f), new Vector2(0.93f, 0.53f));
            var cardImage = panel.gameObject.AddComponent<Image>(); cardImage.sprite = panelSprite;
            cardImage.type = panelSprite != null && panelSprite.border.sqrMagnitude > 0f ? Image.Type.Sliced : Image.Type.Simple;
            cardImage.color = panelSprite != null ? Color.white : new Color(1f, 0.93f, 0.67f, 1f);
            Label("Title", panel, font, "欢迎来到冒险", new Vector2(0.06f, 0.82f), new Vector2(0.94f, 0.97f), 60);
            _account = Input("Account", panel, font, "请输入账号", 0.62f, false);
            _password = Input("Password", panel, font, "请输入密码", 0.46f, true);
            _message = Label("Message", panel, font, "请先注册，再使用账号登录", new Vector2(0.06f, 0.34f), new Vector2(0.94f, 0.43f), 29);
            Button("Register", panel, font, buttonSprite, "注册账号", new Vector2(0.07f, 0.15f), new Vector2(0.48f, 0.30f), Register);
            Button("Login", panel, font, buttonSprite, "登录", new Vector2(0.52f, 0.15f), new Vector2(0.93f, 0.30f), Login);
            Label("Note", panel, font, "本机体验账号", new Vector2(0.08f, 0.03f), new Vector2(0.92f, 0.12f), 25);
            var scrim = Rect("LegacyProgressOverlay", safe, Vector2.zero, Vector2.one);
            scrim.gameObject.AddComponent<Image>().color = new Color(0.12f, 0.18f, 0.08f, 0.68f);
            var migration = Rect("LegacyProgressChoice", scrim, new Vector2(0.07f, 0.34f), new Vector2(0.93f, 0.66f));
            migration.gameObject.AddComponent<Image>().color = new Color(1f, 0.96f, 0.84f, 1f);
            Label("Title", migration, font, "发现旧版关卡进度", new Vector2(0.06f, 0.73f), new Vector2(0.94f, 0.94f), 44);
            Label("Description", migration, font, "本机旧进度已解锁第2关。\n如果这是你的进度，请选择恢复。\n旧进度只能归给一个账号。", new Vector2(0.08f, 0.37f), new Vector2(0.92f, 0.72f), 30);
            Button("Fresh", migration, font, null, "从第1关开始", new Vector2(0.06f, 0.09f), new Vector2(0.47f, 0.29f), () => FinishLegacyChoice(false));
            Button("Restore", migration, font, null, "恢复旧进度", new Vector2(0.53f, 0.09f), new Vector2(0.94f, 0.29f), () => FinishLegacyChoice(true));
            _migrationPanel = scrim.gameObject; _migrationPanel.SetActive(false);
        }

        private bool Credentials(out string account, out string password)
        {
            account = _account.text.Trim(); password = _password.text;
            if (!string.IsNullOrEmpty(account) && !string.IsNullOrWhiteSpace(password)) return true;
            _message.text = "请输入账号和密码"; return false;
        }

        private void Register()
        {
            string account, password;
            if (!Credentials(out account, out password)) return;
            string key = "prototype_account_" + AccountKey(account);
            if (PlayerPrefs.HasKey(key)) { _message.text = "该账号已注册，请登录"; return; }
            PlayerPrefs.SetString(key, AccountKey(password));
            CasualPrototype.WaveSystem.AccountLevelProgress.InitializeNewAccount(AccountKey(account));
            _message.text = "注册成功，请点击登录";
        }

        private void Login()
        {
            string account, password;
            if (!Credentials(out account, out password)) return;
            string key = "prototype_account_" + AccountKey(account);
            if (!PlayerPrefs.HasKey(key)) { _message.text = "账号尚未注册"; return; }
            if (PlayerPrefs.GetString(key) != AccountKey(password)) { _message.text = "密码不正确"; return; }
            CasualPrototype.WaveSystem.AccountLevelProgress.SetAccount(AccountKey(account));
            if (CasualPrototype.WaveSystem.AccountLevelProgress.RequiresLegacyChoice())
            {
                _pendingAccount = account;
                _migrationPanel.SetActive(true);
                return;
            }
            CompleteLogin(account);
        }

        private void FinishLegacyChoice(bool restore)
        {
            CasualPrototype.WaveSystem.AccountLevelProgress.ResolveLegacyChoice(restore);
            CompleteLogin(_pendingAccount);
        }

        private void CompleteLogin(string account)
        {
            if (_eventSystem != null) Destroy(_eventSystem);
            gameObject.SetActive(false); Destroy(gameObject); _success(account);
        }

        private static TMP_InputField Input(string name, Transform parent, TMP_FontAsset font, string placeholder, float y, bool secret)
        {
            var rect = Rect(name, parent, new Vector2(0.07f, y), new Vector2(0.93f, y + 0.13f));
            rect.gameObject.AddComponent<Image>().color = Color.white;
            var viewport = Rect("Viewport", rect, new Vector2(0.04f, 0.06f), new Vector2(0.96f, 0.94f));
            viewport.gameObject.AddComponent<RectMask2D>();
            var text = Label("Text", viewport, font, "", Vector2.zero, Vector2.one, 34);
            text.alignment = TextAlignmentOptions.MidlineLeft;
            var hint = Label("Placeholder", viewport, font, placeholder, Vector2.zero, Vector2.one, 34);
            hint.alignment = TextAlignmentOptions.MidlineLeft; hint.color = new Color(0.45f, 0.41f, 0.32f);
            var field = rect.gameObject.AddComponent<TMP_InputField>();
            field.textViewport = viewport; field.textComponent = (TextMeshProUGUI)text; field.placeholder = hint;
            field.lineType = TMP_InputField.LineType.SingleLine;
            field.contentType = secret ? TMP_InputField.ContentType.Password : TMP_InputField.ContentType.Standard;
            field.characterLimit = 48;
            return field;
        }

        private static void Button(string name, Transform parent, TMP_FontAsset font, Sprite sprite, string title, Vector2 min, Vector2 max, UnityEngine.Events.UnityAction action)
        {
            var rect = Rect(name, parent, min, max);
            var image = rect.gameObject.AddComponent<Image>(); image.sprite = sprite;
            image.type = sprite != null && sprite.border.sqrMagnitude > 0f ? Image.Type.Sliced : Image.Type.Simple;
            image.color = sprite != null ? Color.white : new Color(1f, 0.64f, 0.12f);
            rect.gameObject.AddComponent<Button>().onClick.AddListener(action);
            Label("Text", rect, font, title, Vector2.zero, Vector2.one, 36);
        }

        private static TMP_Text Label(string name, Transform parent, TMP_FontAsset font, string value, Vector2 min, Vector2 max, float size)
        {
            var rect = Rect(name, parent, min, max); var label = rect.gameObject.AddComponent<TextMeshProUGUI>();
            label.font = font; label.text = value; label.fontSize = size; label.enableAutoSizing = true;
            label.fontSizeMin = size * 0.6f; label.fontSizeMax = size; label.alignment = TextAlignmentOptions.Center;
            label.color = new Color(0.28f, 0.15f, 0.06f); label.raycastTarget = false; return label;
        }

        private static RectTransform Rect(string name, Transform parent, Vector2 min, Vector2 max)
        {
            var go = new GameObject(name, typeof(RectTransform)); go.transform.SetParent(parent, false);
            var rect = (RectTransform)go.transform; Bounds(rect, min, max); return rect;
        }
        private static void Bounds(RectTransform r, Vector2 min, Vector2 max)
        {
            r.anchorMin = min; r.anchorMax = max; r.offsetMin = Vector2.zero; r.offsetMax = Vector2.zero;
        }
    }
}
