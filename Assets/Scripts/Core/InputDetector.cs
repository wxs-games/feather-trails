using UnityEngine;
using UnityEngine.EventSystems;

namespace CasualPrototype.Core
{
    /// <summary>
    /// 输入检测器（DontDestroyOnLoad，全局单一实例）。
    /// 监听触屏点击与鼠标点击，过滤 UI 区域点击，向外抛出 OnScreenClicked 事件。
    /// Update() 内不产生 GC：不使用 LINQ、不拼字符串、不频繁实例化对象。
    /// </summary>
    [DefaultExecutionOrder(-100)]
    public class InputDetector : MonoBehaviour
    {
        public static InputDetector Instance { get; private set; }

        /// <summary>
        /// 点击非 UI 区域时触发，参数为射线击中的世界坐标（地面平面）。
        /// </summary>
        public event System.Action<Vector3> OnScreenClicked;

        /// <summary>
        /// 长按非 UI 区域时触发，参数为按下时的世界坐标。
        /// </summary>
        public event System.Action<Vector3> OnScreenLongPressed;

        [Header("长按")]
        [Tooltip("按住多久触发长按（秒）")]
        [Min(0.1f)]
        [SerializeField]
        private float _longPressDuration = 0.35f;

        [Tooltip("按住后手指移动超过该像素距离则取消长按")]
        [Min(0f)]
        [SerializeField]
        private float _longPressCancelDistance = 40f;

        private bool _pressing;
        private float _pressTime;
        private Vector2 _pressScreenPosition;
        private Vector3 _pressWorldPosition;
        private bool _longPressFired;

        public bool IsPointerOverUI =>
            EventSystem.current != null &&
            (EventSystem.current.IsPointerOverGameObject() ||
             (Input.touchCount > 0 && EventSystem.current.IsPointerOverGameObject(Input.GetTouch(0).fingerId)));

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }

            Instance = this;
            DontDestroyOnLoad(gameObject);
        }

        private void Update()
        {
            if (Input.touchCount > 0)
            {
                var touch = Input.GetTouch(0);
                HandlePointer(
                    touch.phase == TouchPhase.Began,
                    touch.phase == TouchPhase.Ended || touch.phase == TouchPhase.Canceled,
                    touch.position);
                return;
            }

            bool mouseDown = Input.GetMouseButtonDown(0);
            bool mouseUp = Input.GetMouseButtonUp(0);
            bool mouseHeld = Input.GetMouseButton(0);

            // 触屏抬起后 touchCount 归零，这里补一次释放，避免长按状态卡住
            if (_pressing && !mouseDown && !mouseHeld)
            {
                _pressing = false;
                return;
            }

            HandlePointer(mouseDown, mouseUp, Input.mousePosition);
        }

        /// <summary>
        /// 统一处理按下 / 按住 / 抬起：按下立即抛点击移动，按住超过阈值抛长按。
        /// </summary>
        private void HandlePointer(bool down, bool up, Vector2 screenPosition)
        {
            if (down)
            {
                if (IsPointerOverUI || !RaycastScreenPosition(screenPosition, out _pressWorldPosition))
                {
                    return;
                }

                _pressing = true;
                _pressTime = 0f;
                _longPressFired = false;
                _pressScreenPosition = screenPosition;
                OnScreenClicked?.Invoke(_pressWorldPosition);
            }

            if (!_pressing)
            {
                return;
            }

            if (up)
            {
                _pressing = false;
                return;
            }

            _pressTime += Time.deltaTime;

            if (Vector2.Distance(screenPosition, _pressScreenPosition) > _longPressCancelDistance)
            {
                _pressing = false;
                return;
            }

            if (!_longPressFired && _pressTime >= _longPressDuration)
            {
                _longPressFired = true;
                OnScreenLongPressed?.Invoke(_pressWorldPosition);
            }
        }

        /// <summary>
        /// 将屏幕坐标投射到地面平面（Y=0），返回击中点。
        /// 使用 NonAlloc 变体避免 GC。
        /// </summary>
        private bool RaycastScreenPosition(Vector3 screenPos, out Vector3 worldPos)
        {
            worldPos = Vector3.zero;
            var ray = Camera.main.ScreenPointToRay(screenPos);

            var hits = new RaycastHit[1];
            var count = Physics.RaycastNonAlloc(ray, hits);
            if (count > 0)
            {
                worldPos = hits[0].point;
                return true;
            }

            return false;
        }
    }
}
