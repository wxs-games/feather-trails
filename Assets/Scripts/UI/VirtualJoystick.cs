using System.Collections.Generic;
using CasualPrototype.Core;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace CasualPrototype.UI
{
    /// <summary>触屏移动摇杆与桌面鼠标输入。</summary>
    [DefaultExecutionOrder(-50)]
    public sealed class VirtualJoystick : MonoBehaviour
    {
        [SerializeField] private MovementController _movement;
        [SerializeField] private RectTransform _background;
        [SerializeField] private RectTransform _handle;
        [SerializeField] private RectTransform _aimBase;
        [SerializeField] private Vector2 _moveAnchor = new Vector2(0.2f, 0.17f);
        [SerializeField, Range(0f, 0.5f)] private float _deadZone = 0.1f;
        [Tooltip("输入达到满速所需的行程，占外圈半径的比例。")]
        [SerializeField, Range(0.55f, 1f)] private float _fullSpeedRadiusRatio = 0.6f;
        private readonly List<RaycastResult> _uiHits = new List<RaycastResult>(16);
        private PointerEventData _pointerData;
        private EventSystem _pointerEventSystem;
        private Image _backgroundImage;
        private Image _handleImage;
        private Color _readyHandleColor;
        private int _pointerId = int.MinValue;
        private int _aimPointerId = int.MinValue;
        private Image _aimHandle;
        private RectTransform _aimDirection;
        private BlinkSkillGlyph _aimGlyph;
        private float _ignoreMouseUntil;

        internal RectTransform MoveVisual => _background;
        internal RectTransform MoveHandle => _handle;
        internal RectTransform BlinkVisual => _aimBase;

        internal void SetLayoutEditing(bool editing)
        {
            ResetInput();
            SetPreviewVisibility(_background, !editing);
            SetPreviewVisibility(_aimBase, !editing);
        }

        private static void SetPreviewVisibility(RectTransform rect, bool visible)
        {
            if (rect == null) return;
            var group = rect.GetComponent<CanvasGroup>();
            if (group == null) group = rect.gameObject.AddComponent<CanvasGroup>();
            group.alpha = visible ? 1f : 0f;
        }

        private void Awake()
        {
            _backgroundImage = _background != null ? _background.GetComponent<Image>() : null;
            _handleImage = _handle != null ? _handle.GetComponent<Image>() : null;
            if (_backgroundImage != null) _backgroundImage.raycastTarget = false;
            if (_handleImage != null)
            {
                _handleImage.raycastTarget = false;
                _readyHandleColor = _handleImage.color;
            }
            if (_backgroundImage == null || _handleImage == null) return;
            if (_aimBase == null) _aimBase = CreateSkillButton(_backgroundImage);
            _aimHandle = CreateAimImage("BlinkDirection", _aimBase, _handleImage);
            _aimHandle.enabled = false;
            var direction = new GameObject("BlinkAimRay", typeof(RectTransform), typeof(Image)).GetComponent<Image>();
            direction.raycastTarget = false;
            direction.color = new Color(.45f, .9f, 1f, .8f);
            _aimDirection = direction.rectTransform;
            _aimDirection.SetParent(_aimBase, false);
            _aimDirection.pivot = new Vector2(0f, .5f);
            _aimDirection.SetSiblingIndex(0);
            _aimDirection.gameObject.SetActive(false);
            _aimGlyph = _aimBase.GetComponentInChildren<BlinkSkillGlyph>(true);
        }

        private static RectTransform CreateSkillButton(Image background)
        {
            RectTransform button = CreateAimImage("BlinkAim", background.transform.parent, background).rectTransform;
            var glyph = new GameObject("BlinkSkillIcon", typeof(RectTransform), typeof(BlinkSkillGlyph))
                .GetComponent<BlinkSkillGlyph>();
            glyph.rectTransform.SetParent(button, false);
            glyph.rectTransform.anchorMin = new Vector2(.1f, .1f);
            glyph.rectTransform.anchorMax = new Vector2(.9f, .9f);
            glyph.rectTransform.offsetMin = glyph.rectTransform.offsetMax = Vector2.zero;
            glyph.raycastTarget = false;
            return button;
        }

        private void OnEnable()
        {
            JoystickLayoutSettings.Changed += ApplyLayout;
            ApplyLayout();
        }

        private void ApplyLayout()
        {
            ResetInput();
            JoystickLayoutSettings.Read(_moveAnchor, out Vector2 move, out Vector2 blink);
            SetAnchor(_background, move);
            SetAnchor(_aimBase, blink);
        }

        private static void SetAnchor(RectTransform rect, Vector2 anchor)
        {
            if (rect == null) return;
            rect.anchorMin = rect.anchorMax = anchor;
            rect.anchoredPosition = Vector2.zero;
        }

        private static Image CreateAimImage(string name, Transform parent, Image template)
        {
            var image = new GameObject(name, typeof(RectTransform), typeof(Image)).GetComponent<Image>();
            image.rectTransform.SetParent(parent, false);
            image.rectTransform.sizeDelta = template.rectTransform.sizeDelta;
            image.sprite = template.sprite;
            image.color = new Color(0.3f, 0.78f, 1f, template.color.a);
            image.raycastTarget = false;
            return image;
        }

        private void Update()
        {
            UpdateHandleFeedback();
            if (Time.timeScale <= 0f)
            {
                ResetInput();
                return;
            }

            if (Input.touchCount > 0)
            {
                _ignoreMouseUntil = Time.unscaledTime + 0.5f;
                bool releaseOwner = false;
                for (int i = 0; i < Input.touchCount; i++)
                {
                    Touch touch = Input.GetTouch(i);
                    if (touch.phase == TouchPhase.Began) BeginPointer(touch.fingerId, touch.position);
                    else if (touch.fingerId == _aimPointerId)
                        UpdateAim(touch.position, touch.phase);
                    else if (touch.fingerId == _pointerId)
                    {
                        releaseOwner = touch.phase == TouchPhase.Ended || touch.phase == TouchPhase.Canceled;
                        if (!releaseOwner) UpdateInput(touch.position);
                    }
                }
                if (releaseOwner) ResetMovement();
                return;
            }

            if (_pointerId != int.MinValue || _aimPointerId != int.MinValue) ResetInput();
            if (Time.unscaledTime < _ignoreMouseUntil || _movement == null) return;
            if (Input.GetMouseButtonDown(0) && !IsOverUI(Input.mousePosition))
                _movement.SetTargetScreen(Input.mousePosition);
            if (Input.GetMouseButtonDown(1) && !IsOverUI(Input.mousePosition))
                _movement.TeleportToScreen(Input.mousePosition);
        }

        private void BeginPointer(int pointerId, Vector2 screenPosition)
        {
            if (_movement == null || _background == null || _handle == null || IsOverUI(screenPosition)) return;
            if (_aimBase != null && RectTransformUtility.RectangleContainsScreenPoint(_aimBase, screenPosition))
            {
                if (_aimPointerId == int.MinValue)
                {
                    _aimPointerId = pointerId;
                    _aimHandle.enabled = true;
                }
                return;
            }
            if (_pointerId != int.MinValue) return;
            if (!RectTransformUtility.RectangleContainsScreenPoint(_background, screenPosition)) return;
            _pointerId = pointerId;
            UpdateInput(screenPosition);
        }

        private void UpdateAim(Vector2 position, TouchPhase phase)
        {
            if (phase == TouchPhase.Canceled)
            {
                ResetAim();
                return;
            }

            if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(_aimBase, position, null, out Vector2 local)) return;
            float radius = Mathf.Min(_aimBase.rect.width, _aimBase.rect.height) * 0.5f;
            _aimHandle.rectTransform.anchoredPosition = Vector2.ClampMagnitude(local, radius * _fullSpeedRadiusRatio);
            bool aiming = local.sqrMagnitude > radius * radius * _deadZone * _deadZone;
            _aimDirection.gameObject.SetActive(aiming);
            if (aiming)
            {
                _aimDirection.anchoredPosition = Vector2.zero;
                _aimDirection.sizeDelta = new Vector2(radius * 1.2f, radius * .065f);
                _aimDirection.localRotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(local.y, local.x) * Mathf.Rad2Deg);
            }
            if (phase != TouchPhase.Ended) return;
            if (aiming) _movement.TeleportInDirection(local);
            ResetAim();
        }

        private void UpdateInput(Vector2 screenPosition)
        {
            if (_background == null || _handle == null || _movement == null) return;
            if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(_background, screenPosition, null, out Vector2 local)) return;
            float radius = Mathf.Max(1f, Mathf.Min(_background.rect.width, _background.rect.height) * 0.5f);
            float fullSpeedRadius = radius * _fullSpeedRadiusRatio;
            Vector2 handlePosition = Vector2.ClampMagnitude(local, fullSpeedRadius);
            _handle.anchoredPosition = handlePosition;
            float strength = Mathf.InverseLerp(radius * _deadZone, fullSpeedRadius, handlePosition.magnitude);
            _movement.SetJoystickInput(handlePosition.normalized * strength);
        }

        private void UpdateHandleFeedback()
        {
            if (_aimHandle == null || _movement == null) return;
            Color color = new Color(0.3f, 0.78f, 1f, _readyHandleColor.a);
            color.a *= Mathf.Lerp(0.4f, 1f, _movement.TeleportReadyFraction);
            _aimHandle.color = color;
            if (_aimGlyph == null) return;
            float iconAlpha = Mathf.Lerp(.42f, 1f, _movement.TeleportReadyFraction);
            if (_aimPointerId != int.MinValue) iconAlpha *= .35f;
            _aimGlyph.color = new Color(.94f, 1f, 1f, iconAlpha);
        }

        private bool IsOverUI(Vector2 position)
        {
            var system = EventSystem.current;
            if (system == null) return false;
            if (_pointerData == null || _pointerEventSystem != system)
            {
                _pointerData = new PointerEventData(system);
                _pointerEventSystem = system;
            }
            _pointerData.Reset();
            _pointerData.position = position;
            _uiHits.Clear();
            system.RaycastAll(_pointerData, _uiHits);
            for (int i = 0; i < _uiHits.Count; i++)
                if (_uiHits[i].module is GraphicRaycaster) return true;
            return false;
        }

        private void OnDisable()
        {
            JoystickLayoutSettings.Changed -= ApplyLayout;
            ResetInput();
        }
        private void OnApplicationFocus(bool hasFocus)
        {
            if (!hasFocus) ResetInput();
        }

        private void ResetInput()
        {
            ResetMovement();
            ResetAim();
        }

        private void ResetAim()
        {
            _aimPointerId = int.MinValue;
            if (_aimHandle != null)
            {
                _aimHandle.enabled = false;
                _aimHandle.rectTransform.anchoredPosition = Vector2.zero;
            }
            if (_aimDirection != null) _aimDirection.gameObject.SetActive(false);
        }

        private void ResetMovement()
        {
            _pointerId = int.MinValue;
            if (_handle != null) _handle.anchoredPosition = Vector2.zero;
            if (_movement != null) _movement.SetJoystickInput(Vector2.zero);
        }
    }
}
