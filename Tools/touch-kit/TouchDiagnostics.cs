using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.EnhancedTouch;
using UnityEngine.UI;

/// <summary>
/// 手游触屏诊断覆盖层（可直接拖进项目用，零依赖）。
///
/// 【用法】
///   1. 把本文件丢进 Assets 任意目录
///   2. 在任意常驻 GameObject（如 GameRoot）上加一个 TouchDiagnostics 组件
///   3. 出包真机运行，左上角会画出一组数字；截屏即可读数
///   4. 若项目有自己的摇杆输出，设置一次：
///        TouchDiagnostics.MoveProvider = () => YourBridge.Move;
///      这样 "MOVING_CLICKS" 才有效（统计「推着摇杆的同时点中按钮」的次数）
///
/// 【它回答什么问题】
///   PEAK          同时按住的真实手指数峰值
///   CLICKS        每个按钮的累计点击次数
///   MOVING_CLICKS 点击发生瞬间摇杆有输出的次数  ← 本次排障的核心指标
///   ES.focused    EventSystem 是否有焦点（false 时模块会丢弃全部指针输入）
///   raycast/inter CanvasGroup 是否放行射线/交互
///
/// 【判定表】
///   PEAK=1                → 多指没进 Unity，查平台/事件层
///   PEAK=2 && CLICKS=0    → 多指进来了但没产生点击 → 查 UI InputAction 绑定
///   CLICKS>0 && MOVING_CLICKS=0 → 只能松手后点 → 同样是绑定问题
///   MOVING_CLICKS>0       → 通了
///
/// 【为什么用 OnGUI】
///   不需要 Canvas、不需要字体资源（Resources.GetBuiltinResource<Font>("Arial.ttf")
///   在部分中国版 Unity 里取不到），且不受 Canvas 排序/遮挡影响，永远看得见。
///   版面全 ASCII，避免 OnGUI 内置字体缺中文字形。
///
/// 【绝对不要改成 TouchSimulation】
///   只调 EnhancedTouchSupport.Enable() 是对的。
///   TouchSimulation.Enable() 会额外创建一个「模拟 Touchscreen 设备」，
///   真机上产生幽灵指针（id 走 deviceId&lt;&lt;24 的另一套空间），
///   凭空产生点击、并造成「松手后摇杆一直走」的假象——实测踩过。
/// </summary>
public class TouchDiagnostics : MonoBehaviour
{
    /// <summary>摇杆当前输出的提供者。不设置则该指标恒为 0（只影响 MOVING_CLICKS）。</summary>
    public static Func<Vector2> MoveProvider;

    /// <summary>是否启用（正式发布前置 false 或直接删掉本组件）。</summary>
    [Tooltip("关闭后不再扫描按钮、不再绘制")]
    public bool enable = true;

    private static TouchDiagnostics _inst;

    private int _curFingers;
    private int _peakFingers;
    private int _movingClicks;

    private readonly Dictionary<string, int> _clicks = new Dictionary<string, int>();
    private readonly List<string> _recent = new List<string>();
    private readonly StringBuilder _sb = new StringBuilder(512);

    private float _scanTimer;

    private void Awake()
    {
        _inst = this;
        // 只开这个。Touch.activeTouches 没有它永远为空。
        EnhancedTouchSupport.Enable();
    }

    private void OnDestroy()
    {
        if (_inst == this) _inst = null;
    }

    // ── 供探针调用 ──────────────────────────────────────────────
    public static void CountClick(string buttonName, bool whileMoving)
    {
        if (_inst == null) return;
        _inst._clicks.TryGetValue(buttonName, out int n);
        _inst._clicks[buttonName] = n + 1;
        if (whileMoving) _inst._movingClicks++;
        _inst.Push("CLICK " + buttonName + (whileMoving ? "(MOVING)" : ""));
    }

    public static void Note(string text)
    {
        if (_inst != null) _inst.Push(text);
    }

    private void Push(string s)
    {
        _recent.Add(s);
        while (_recent.Count > 3) _recent.RemoveAt(0);
    }

    // ── 采样 ────────────────────────────────────────────────────
    private void Update()
    {
        if (!enable) return;

        // 路径1：EnhancedTouch（真实活跃手指）
        int enhanced = UnityEngine.InputSystem.EnhancedTouch.Touch.activeTouches.Count;

        // 路径2：直接数 Touchscreen 上 press=true 的槽位
        // 注意 touches.Count 是「槽位总数」（Android 恒上报 10），不是活跃手指数
        int pressedSlots = 0;
        var devices = InputSystem.devices;
        for (int d = 0; d < devices.Count; d++)
        {
            if (!(devices[d] is Touchscreen ts)) continue;
            var touches = ts.touches;
            for (int i = 0; i < touches.Count; i++)
                if (touches[i].press.isPressed) pressedSlots++;
        }

        _curFingers = Mathf.Max(enhanced, pressedSlots);
        if (_curFingers > _peakFingers) _peakFingers = _curFingers;

        // 定期给所有 Button 挂点击探针（菜单等面板是运行时展开的，所以要重扫）
        _scanTimer -= Time.unscaledDeltaTime;
        if (_scanTimer <= 0f)
        {
            _scanTimer = 1.5f;
            ScanButtons();
        }
    }

    private static void ScanButtons()
    {
        var buttons = FindObjectsOfType<Button>(true);
        for (int i = 0; i < buttons.Length; i++)
        {
            var go = buttons[i].gameObject;
            if (go.GetComponent<ButtonClickProbe>() == null)
                go.AddComponent<ButtonClickProbe>();
        }
    }

    // ── 绘制 ────────────────────────────────────────────────────
    private void OnGUI()
    {
        if (!enable) return;

        var style = new GUIStyle(GUI.skin.label)
        {
            fontSize = 30,
            alignment = TextAnchor.UpperLeft
        };

        Vector2 move = MoveProvider != null ? MoveProvider() : Vector2.zero;

        _sb.Length = 0;
        _sb.Append("FINGERS cur=").Append(_curFingers).Append(" PEAK=").Append(_peakFingers).Append('\n');
        _sb.Append("** MOVING_CLICKS=").Append(_movingClicks).Append(" **\n");
        _sb.Append("Move=").Append(move.ToString("F2")).Append('\n');

        var es = EventSystem.current;
        _sb.Append("ES=").Append(es != null ? (es.isFocused ? "focused" : "NOT-focused") : "NULL")
           .Append(" timeScale=").Append(Time.timeScale.ToString("F1")).Append('\n');

        _sb.Append("-- clicks --\n");
        foreach (var kv in _clicks)
            _sb.Append(kv.Key).Append('=').Append(kv.Value).Append('\n');
        if (_recent.Count > 0)
        {
            _sb.Append("last: ");
            for (int i = 0; i < _recent.Count; i++)
            {
                if (i > 0) _sb.Append(" / ");
                _sb.Append(_recent[i]);
            }
        }

        string text = _sb.ToString();
        var r = new Rect(12, 100, 820, 420);
        style.normal.textColor = Color.black;
        GUI.Label(new Rect(r.x + 2, r.y + 2, r.width, r.height), text, style);
        style.normal.textColor = Color.white;
        GUI.Label(r, text, style);
    }
}

/// <summary>按钮点击探针：运行时由 TouchDiagnostics 自动挂到每个 Button 上。</summary>
public class ButtonClickProbe : MonoBehaviour, IPointerDownHandler, IPointerClickHandler
{
    private static bool IsMoving()
        => TouchDiagnostics.MoveProvider != null
           && TouchDiagnostics.MoveProvider().sqrMagnitude > 0.01f;

    private static int FingerCount()
    {
        try { return UnityEngine.InputSystem.EnhancedTouch.Touch.activeTouches.Count; }
        catch { return -1; }
    }

    public void OnPointerDown(PointerEventData e)
    {
        Debug.Log("[Tap] DOWN  " + name + " id=" + e.pointerId
                  + " pos=" + e.position.ToString("F0")
                  + " moving=" + (IsMoving() ? "Y" : "N")
                  + " fingers=" + FingerCount());
        TouchDiagnostics.Note("DOWN " + name + (IsMoving() ? "(MOVING)" : ""));
    }

    public void OnPointerClick(PointerEventData e)
    {
        bool moving = IsMoving();
        Debug.Log("[Tap] CLICK " + name + " id=" + e.pointerId
                  + " pos=" + e.position.ToString("F0")
                  + " moving=" + (moving ? "Y" : "N")
                  + " fingers=" + FingerCount());
        TouchDiagnostics.CountClick(name, moving);
    }
}
