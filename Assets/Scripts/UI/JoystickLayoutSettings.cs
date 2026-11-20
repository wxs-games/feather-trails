using System;
using CasualPrototype.WaveSystem;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using static CasualPrototype.UI.StartupSettingsOverlay;

namespace CasualPrototype.UI
{
    public sealed class JoystickLayoutSettings : MonoBehaviour
    {
        private const string Key = "ui_joystick_layout";
        private static string LayoutKey => AccountLevelProgress.CurrentAccountHash is string account
            ? Key + "_account_" + account : Key;
        private const int Custom = 2;
        private static readonly Vector2 DefaultLeft = new Vector2(.2f, .17f);
        public static event Action Changed;

        private RectTransform _preview;
        private RectTransform _move;
        private RectTransform _blink;
        private TMP_Text _status;
        private RectTransform _dragging;
        private int _pointerId;
        private int _mode;
        private RectTransform _settings;
        private VirtualJoystick _joystick;
        private Vector2 _dragOffset;

        public static void Read(Vector2 defaultLeft, out Vector2 move, out Vector2 blink)
        {
            string key = LayoutKey;
            GetPositions(key, PlayerPrefs.GetInt(key), defaultLeft, out move, out blink);
        }

        private static void GetPositions(string key, int mode, Vector2 left, out Vector2 move, out Vector2 blink)
        {
            Vector2 right = new Vector2(1f - left.x, left.y);
            move = mode == 1 ? right : left;
            blink = mode == 1 ? left : right;
            if (mode != Custom) return;
            move = ReadPoint(key + "_move", move);
            blink = ReadPoint(key + "_blink", blink);
        }

        private static Vector2 ReadPoint(string key, Vector2 fallback)
        {
            return Clamp(new Vector2(PlayerPrefs.GetFloat(key + "_x", fallback.x),
                PlayerPrefs.GetFloat(key + "_y", fallback.y)));
        }

        private static Vector2 Clamp(Vector2 point) =>
            new Vector2(Mathf.Clamp(point.x, .16f, .84f), Mathf.Clamp(point.y, .12f, .83f));

        public static void AddEntry(RectTransform settings, TMP_FontAsset font, Vector2 min, Vector2 max,
            Texture2D atlas, VirtualJoystick joystick = null)
        {
            // A live editor shares the gameplay controls' canvas and coordinate space.
            Transform parent = joystick != null ? joystick.MoveVisual.parent : settings;
            var overlay = Rect("JoystickLayoutSettings", parent, Vector2.zero, Vector2.one);
            overlay.gameObject.AddComponent<Image>().color = joystick != null
                ? Color.clear : new Color(.12f, .22f, .18f);
            var editor = overlay.gameObject.AddComponent<JoystickLayoutSettings>();
            editor._settings = settings;
            editor._joystick = joystick;
            editor.Build(overlay, font, atlas);
            Button("JoystickLayout", settings, font, "摇杆布局", min, max, editor.Open);
            overlay.SetAsLastSibling();
            overlay.gameObject.SetActive(false);
        }

        private void Build(RectTransform root, TMP_FontAsset font, Texture2D atlas)
        {
            bool live = _joystick != null;
            _preview = live ? root : Rect("ScreenPreview", root, new Vector2(.08f, .12f), new Vector2(.92f, .79f));
            _move = Handle("移动", true, atlas);
            _blink = Handle("闪现", false, atlas);
            if (live)
            {
                Rect("HeaderShade", root, new Vector2(0f, .805f), Vector2.one)
                    .gameObject.AddComponent<Image>().color = new Color(.10f, .18f, .15f, .92f);
            }
            _status = Label("LayoutStatus", root, font, "", new Vector2(.06f, .895f), new Vector2(.94f, .96f));
            _status.color = Color.white;
            Button("PresetOne", root, font, "预设一", new Vector2(.06f, .82f), new Vector2(.33f, .885f), () => Select(0));
            Button("PresetTwo", root, font, "预设二", new Vector2(.365f, .82f), new Vector2(.635f, .885f), () => Select(1));
            Button("Custom", root, font, "自定义", new Vector2(.67f, .82f), new Vector2(.94f, .885f), SelectCustom);
            Button("Cancel", root, font, "取消", new Vector2(.08f, .035f), new Vector2(.47f, .10f), Close);
            Button("Save", root, font, "保存布局", new Vector2(.53f, .035f), new Vector2(.92f, .10f), Save);
        }

        private RectTransform Handle(string title, bool movement, Texture2D atlas)
        {
            var rect = Rect(title, _preview, Vector2.zero, Vector2.zero);
            var image = rect.gameObject.AddComponent<Image>();
            if (_joystick != null)
            {
                var source = (movement ? _joystick.MoveVisual : _joystick.BlinkVisual).GetComponent<Image>();
                image.sprite = source.sprite;
                image.color = source.color;
            }
            else image.color = Color.clear;
            var icon = Rect("Icon", rect, Vector2.zero, Vector2.one);
            var glyph = icon.gameObject.AddComponent<BlinkSkillGlyph>();
            glyph.Configure(atlas, movement);
            if (_joystick != null)
            {
                float inset = movement ? (1f - _joystick.MoveHandle.sizeDelta.x / _joystick.MoveVisual.sizeDelta.x) * .5f : .1f;
                icon.anchorMin = Vector2.one * inset;
                icon.anchorMax = Vector2.one * (1f - inset);
            }
            var trigger = rect.gameObject.AddComponent<EventTrigger>();
            AddTrigger(trigger, EventTriggerType.BeginDrag, data =>
            {
                if (_mode != Custom || _dragging != null) return;
                _dragging = rect;
                _pointerId = data.pointerId;
                _dragOffset = rect.anchoredPosition;
                if (RectTransformUtility.ScreenPointToLocalPointInRectangle(rect, data.position, data.pressEventCamera, out var local))
                    _dragOffset = local;
            });
            AddTrigger(trigger, EventTriggerType.Drag, data => Drag(rect, data));
            AddTrigger(trigger, EventTriggerType.EndDrag, data =>
            {
                if (_dragging == rect && _pointerId == data.pointerId) _dragging = null;
            });
            return rect;
        }

        private static void AddTrigger(EventTrigger trigger, EventTriggerType type, Action<PointerEventData> handler)
        {
            var entry = new EventTrigger.Entry { eventID = type };
            entry.callback.AddListener(data => handler((PointerEventData)data));
            trigger.triggers.Add(entry);
        }

        private void Open()
        {
            if (_joystick != null)
            {
                _settings.gameObject.SetActive(false);
                _joystick.SetLayoutEditing(true);
            }
            gameObject.SetActive(true);
            transform.SetAsLastSibling();
            Canvas.ForceUpdateCanvases();
            Select(PlayerPrefs.GetInt(LayoutKey));
        }

        private void Close()
        {
            if (_joystick != null)
            {
                _joystick.SetLayoutEditing(false);
                _settings.gameObject.SetActive(true);
            }
            gameObject.SetActive(false);
        }

        private void SelectCustom()
        {
            if (_joystick != null) Select(Custom);
            else _status.text = "进入关卡后可在暂停设置中自定义";
        }

        private void Select(int mode)
        {
            _dragging = null;
            _mode = mode;
            GetPositions(LayoutKey, mode, DefaultLeft, out Vector2 move, out Vector2 blink);
            Position(_move, move);
            Position(_blink, blink);
            _status.text = mode == Custom
                ? (_joystick != null ? "拖动摇杆调整位置" : "已保存自定义布局")
                : mode == 1 ? "预设二 · 右手移动" : "预设一 · 左手移动";
        }

        private void Position(RectTransform handle, Vector2 point)
        {
            handle.anchorMin = handle.anchorMax = point;
            handle.anchoredPosition = Vector2.zero;
            handle.sizeDelta = _joystick != null
                ? (handle == _move ? _joystick.MoveVisual : _joystick.BlinkVisual).rect.size
                : Vector2.one * (_preview.rect.width * .25f);
        }

        private void Drag(RectTransform handle, PointerEventData data)
        {
            if (_joystick == null || _dragging != handle || _pointerId != data.pointerId ||
                !RectTransformUtility.ScreenPointToLocalPointInRectangle(_preview, data.position, data.pressEventCamera, out var local)) return;
            Rect bounds = _preview.rect;
            if (bounds.width <= 0f || bounds.height <= 0f) return;
            Vector2 point = Clamp(UnityEngine.Rect.PointToNormalized(bounds, local - _dragOffset));
            Vector2 half = handle.rect.size * .5f;
            point.x = Mathf.Clamp(point.x, half.x / bounds.width, 1f - half.x / bounds.width);
            point.y = Mathf.Clamp(point.y, .10f + half.y / bounds.height, .805f - half.y / bounds.height);
            Vector2 other = (handle == _move ? _blink : _move).anchorMin;
            Vector2 separation = Vector2.Scale(point - other, bounds.size);
            Vector2 clearance = half + (handle == _move ? _blink : _move).rect.size * .5f;
            if (separation.sqrMagnitude < Mathf.Pow(Mathf.Max(clearance.x, clearance.y), 2f)) return;
            Position(handle, point);
        }

        private static void SavePoint(string key, Vector2 point)
        {
            PlayerPrefs.SetFloat(key + "_x", point.x);
            PlayerPrefs.SetFloat(key + "_y", point.y);
        }

        private void Save()
        {
            string key = LayoutKey;
            if (_mode == Custom)
            {
                SavePoint(key + "_move", _move.anchorMin);
                SavePoint(key + "_blink", _blink.anchorMin);
            }
            PlayerPrefs.SetInt(key, _mode);
            PlayerPrefs.Save();
            Close();
            Changed?.Invoke();
        }
    }
}
