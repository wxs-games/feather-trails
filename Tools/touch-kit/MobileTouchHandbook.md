# 手游触屏适配手册（Mobile Touch Adapt Handbook）

> **使用方式**：给一个 Unity 手游项目做触屏操控时，对 AI 说——
> 「读 `<本文件所在目录>\MobileTouchHandbook.md`，按它执行」
> 本文件所在目录即工具包根目录，下文称 `KIT_DIR`。
> 位置约定：`<工程根>/Tools/touch-kit/`，与 `Tools/art-pipeline/` 同级；不纳入工程 git，由本工作区（可复用资源库）统一版本化。
>
> **这不是管线**：没有阶段脚本链、没有自动产物，只有下面这份手册和一个可选的诊断组件。
>
> 本工具包来自一个类塞尔达 2D 手游（Unity 2021.3 + Input System 1.4.4 + Android）
> 的真实排障过程：从「按钮点不动」一路走到根因，中间误判 4 次、写坏 3 个诊断工具。
> 下面每一条都是踩出来的，不是查文档抄的。

---

## 0. 三十秒判断表（先看这个，能省掉 90% 的岔路）

| 症状 | 最可能的根因 | 先查什么 |
|---|---|---|
| **单指正常，推着摇杆时其他按钮全失灵** | UI InputAction 触摸绑定错 | `.inputactions` 里 `Point` / `Click` 的 path |
| 按钮完全点不动，单指也一样 | 射线被遮挡 / 该 Graphic 不可见 | 上层是否有全屏透明 Image 抢 raycast |
| 按键偶发失灵，与帧率有关 | 一次性标记被 Update 顺序吃掉 | 标记的清除时机 |
| 角色松手后一直走 | Move 没归零 / Up 事件没到 | 摇杆复位路径 + 看门狗 |
| 攻击键没反应但按钮能点 | 武器/能力未解锁，业务层挡了 | `combat.enabled` / 状态机分支 |
| 敌人贴脸不动、动画停第一帧 | Animator 转移允许自转移 | `Can Transition To Self` |

**只要出现「单指正常、多指失灵」，不要查 Raycaster、不要查 CanvasGroup、
不要查 Layer——那是绑定问题的教科书特征。**

---

## Step 1 架构决策（第一次就要对，返工成本最高）

### 1.1 触屏按钮一律走 UGUI `Button.onClick`，不要用 `OnScreenButton`

`OnScreenStick` 与所有 `OnScreenButton` 写进**同一个虚拟 Gamepad 设备**。
摇杆每帧写 `leftStick` → 该设备每帧产生状态变化 → `WasPressedThisFrame()`
的边沿窗口被持续冲刷 → **表现为「推着摇杆时点任何按钮都没反应，静止时正常」**。

只留一个按钮在虚拟手柄上也会复现。所以：

- 一次性动作（攻击 / 交互 / 切换）：`Button.onClick` → 业务方法
- 摇杆：输出写成**持续值**（`TouchInputBridge.Move`），不写虚拟手柄
- 只有「需要按住连续读取」的动作（蓄力、连射）才保留 `OnScreenButton`
- 改完把原 `OnScreenButton.enabled = false`，否则一次点击走两条通路、重复响应

### 1.2 输入分三层收口

```
物理输入(触屏/键鼠/手柄)
   ↓
GameInput（动作门面，只暴露 Move / AttackPressed / InteractPressed ...）
   ↓
玩家状态机（只读动作，不关心来源）
```

触屏分支塞进 `GameInput` 的「或」里即可，游戏逻辑零改动。
排障价值：可以单独验证「动作层有没有收到」，把问题一刀切成两半。

---

## Step 2 UI InputAction 绑定（本轮真正的根因，务必逐字核对）

`InputSystemUIInputModule` 的动作资产里，触摸相关只允许这两种写法：

```jsonc
// Point：只绑 <Pointer>/position
{ "action": "Point", "path": "<Pointer>/position" }

// Click：鼠标左键 + <Touchscreen>/touch*/press
{ "action": "Click", "path": "<Mouse>/leftButton" }
{ "action": "Click", "path": "<Touchscreen>/touch*/press" }
```

### 绝对不要写这两条

| 错误写法 | 后果 |
|---|---|
| `Point` 额外绑 `<Touchscreen>/position` | 它是**设备级**控件，父节点是 Touchscreen 本身而非某个 TouchControl。`GetPointerStateIndexFor` 会走 `controlParent is Touchscreen` 分支，`touchId = primaryTouch.touchId` → **所有手指被解析成同一根指针** |
| `Click` 绑 `<Touchscreen>/primaryTouch/press` | 只有主触摸会触发 `OnLeftClickCallback` → **第二根手指的 press 永远读不到，点击根本不会产生** |

两条同时错 = 单指完全正常、多指完全失效。

**注意**：Unity 的 Input Actions 面板里默认生成的可能就是 `primaryTouch/press`，
这是历史遗留，不要因为「是默认值」就当它对。以官方
`InputSystemUIInputModule` 文档注释（`leftClickAction.AddBinding("<Touchscreen>/touch*/press")`）
和 `DefaultInputActions.cs` 为准。

### 同时确认 EventSystem 上的模块配置

- `InputSystemUIInputModule.pointerBehavior = AllPointersAsIs`（枚举值 `2`）
  - 顺序是 `0=SingleMouseOrPenButMultiTouchAndTrack` / `1=SingleUnifiedPointer` / `2=AllPointersAsIs`
  - **别凭记忆猜枚举**，去读 `ExtendedPointerEventData.cs` 里的定义
- `m_ActionsAsset` 非空、`m_PointAction` / `m_LeftClickAction` 指到真实动作
  （空着 = 整个模块静默不工作，且不报错）

---

## Step 3 一次性标记的时序（Update 顺序竞态）

触屏按钮用「帧标记」把点击传给状态机时，**不要**在 `LateUpdate` 里无条件清除：

```csharp
// ✗ 错误：玩家状态机 Update 若排在 EventSystem.Update 之前，
//   本帧点击会在玩家读到之前被擦掉 → 偶发失灵，且与帧率相关
void LateUpdate() => TouchInputBridge.EndFrameClear();

// ✓ 正确：记录置位帧号，只清「上一帧或更早」的标记
public static void PressAttack() { AttackPressed = true; _setFrame = Time.frameCount; }
public static void EndFrameClear()
{
    if (_setFrame < Time.frameCount) AttackPressed = false;
}
```

保证任何 Update 执行顺序下，标记都至少存活一个完整周期。

---

## Step 4 虚拟摇杆实现要点

### 4.1 自己实现指针接口，不要继承 `OnScreenStick` 用 `new` 隐藏

EventSystem 通过 `ExecuteEvents.GetEventHandler<IPointerDownHandler>()`
**按接口**在组件列表上查找并调用。基类已实现这些接口，
派生类用 `new` 隐藏方法**不会改变接口映射表** → 表现为「摇杆拖不动」。

正确做法：`implements IPointerDownHandler, IDragHandler, IPointerUpHandler`。

### 4.2 指针归属校验

```csharp
public void OnPointerDown(PointerEventData e)
{
    if (_pointerId != -1) return;          // 已有手指在控，忽略其他手指
    _pointerId = e.pointerId;
}
public void OnDrag(PointerEventData e)
{
    if (e.pointerId != _pointerId) return; // 不是我的指针，忽略
}
```

### 4.3 复位必须有看门狗，不能只靠 `OnPointerUp`

只依赖 Up 会出这种事：Up 没送达，或抬起时 `pointerId` 与按下时不一致，
`OnPointerUp` 里的 `pointerId != _pointerId` 早退 → `Move` 停在最后的值
→ **松手后角色一直走**。输入类 bug 不能只靠「事件一定会到」。

```csharp
// 每帧校验控制手指是否还在屏上；连续 2 帧判定不在才复位（防单帧读到异常值抖动）
void Update()
{
    if (!_pressed || !_isTouchPointer) { _missing = 0; return; }
    if (IsControllingTouchStillDown()) { _missing = 0; return; }
    if (++_missing < 2) return;
    ResetStick();          // 统一归零点：Up / Disable / 看门狗三条路径共用
}
```

`IsControllingTouchStillDown()` 有个硬性要求：**遍历所有 Touchscreen，
不能只看 `Touchscreen.current`**。真机上可能同时存在多个触摸设备
（真实触摸屏 + adb 注入产生的虚拟设备），`current` 指向谁取决于最后使用的是谁，
只看它会把正在按住的手指误判成已松开。

pointerId 编码是 `(deviceId << 24) + touchId`，逐槽位重建该 id 比对即可。
**不要用 `pointerId & 0xFF` 反解 touchId**——touchId 超过 255 会被截断。

### 4.4 死区

```csharp
Vector2 normalized = delta / travel;
if (normalized.sqrMagnitude < 0.02f) normalized = Vector2.zero;
```
没有死区，手指微抖会让角色原地抖；死区太大，轻推不动。

### 4.5 输出用「持续值」而非「事件」

摇杆每帧写 `TouchInputBridge.Move`，`GameInput.Move` 与键盘值合并后
`ClampMagnitude` 到 1。移动是持续量，原理上无法冲刷任何按键边沿。

---

## Step 5 诊断方法论（本轮最大的教训，比任何 API 都重要）

### 5.1 铁律：先证明「观测手段本身有效」，再信它的结论

任何「测出来恒为 0 / 恒不变」的结论，**第一反应必须是怀疑观测工具**。

本项目因此连续写坏 3 个诊断件，每次都得出过错误结论：

| 版本 | 写法 | 为什么错 |
|---|---|---|
| v1 | 挂在 EventSystem 上靠 `IPointerDownHandler` 收事件 | EventSystem 没有 Graphic，`GraphicRaycaster` 永不命中 → 恒报 0 事件。据此误判「Android 吞触摸」 |
| v2 | 读 `Touchscreen.touches.Count` | 那是**触摸槽位总数**（Android 上报 maxTouchPoints，恒为 10），不是活跃手指数 |
| v3 | 用 `Touch.activeTouches` 但只调了 `TouchSimulation.Enable()` | `TouchSimulation` 是「用鼠标模拟触摸」，**真机真实触摸不产生 Touch 记录** → 恒为空。必须调 `EnhancedTouchSupport.Enable()` |

### 5.2 自证范式（照抄即可）

1. 用一条**已知输入**驱动，看工具是否有正确反应：
   ```bash
   adb shell input tap 2588 1102
   ```
2. 工具应报 Unity 坐标 `(2588, 178)`，而 `1280 - 1102 = 178` 完全吻合
   → 坐标换算与观测手段**同时**被验证。

先跑这一步，再让它去测真实场景。

### 5.3 量化判定（把「感觉」变成数字）

只统计一个数字就能定性：

```
PEAK   = 同时按住的真实手指数峰值（EnhancedTouch.activeTouches）
CLICKS = 按钮成功点击次数
MOVING_CLICKS = 点击发生瞬间摇杆是否有输出
```

| 组合 | 结论 |
|---|---|
| `PEAK=1` | 多指根本没进 Unity → 查平台/事件层 |
| `PEAK=2 && CLICKS=0` | 多指进来了但没产生点击 → **查 InputAction 绑定** |
| `CLICKS>0 && MOVING_CLICKS=0` | 能点，但只在松手后 → 同上，绑定问题 |
| `MOVING_CLICKS>0` | 通了 |

**验收标准**：`moving=Y` + `fingers=2` + `CLICK` 三者必须同时出现在同一行日志里。

### 5.4 能把数字画在屏幕上，就不要靠日志

日志会被系统刷屏冲掉（16MB 缓冲也可能只剩 900KB 可读），而且需要 USB 连着。
用一个 `OnGUI` 覆盖层把关键数字画在屏幕角落：

- 零依赖：不需要 Canvas、不需要字体资源
  （`Resources.GetBuiltinResource<Font>("Arial.ttf")` 在部分中国版 Unity 取不到）
- 不受 Canvas 排序/遮挡影响
- 真机截图就能读数，**不需要玩家口述，也不需要复现时正好连着线**

直接用 `KIT_DIR\TouchDiagnostics.cs`，已踩完坑。

### 5.5 绝对不要开 `TouchSimulation`

`TouchSimulation.Enable()` 会**额外创建一个模拟 Touchscreen 设备**，
真机上产生幽灵指针（id 走 `deviceId<<24` 的另一套空间），
凭空产生点击、并造成「松手后摇杆一直走」的假象。

只测手指数，`EnhancedTouchSupport.Enable()` 就够了。

---

## Step 6 真机构建与安装（小米 MIUI 实测）

```bash
# 1. 出包后先改 versionCode，避免 MIUI 认为「同版本不覆盖」
#    UnityEditor.PlayerSettings.Android.bundleVersionCode = N;

# 2. MIUI 拒绝 adb install（INSTALL_FAILED_USER_RESTRICTED），改走 push + pm install
MSYS_NO_PATHCONV=1 adb push ZeldaLike.apk /data/local/tmp/app.apk
MSYS_NO_PATHCONV=1 adb shell pm install -r -t /data/local/tmp/app.apk

# 3. Git Bash 会把 /data/local/tmp/... 转成 Windows 路径 → 必须 MSYS_NO_PATHCONV=1

# 4. 装完黑屏无日志：先 adb uninstall 再重装
#    （REPLACED but missing application info 状态错乱）

# 5. 抓日志前先把缓冲区开大，否则每秒刷的汇总会冲掉事件明细
adb logcat -G 16M
adb logcat -c
```

给用户的交付副本另推到 `Download`，并触发媒体扫描，否则文件管理器看不到：

```bash
MSYS_NO_PATHCONV=1 adb push app.apk /sdcard/Download/app.apk
MSYS_NO_PATHCONV=1 adb shell "am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Download/app.apk"
```

---

## Step 7 顺带常踩的两个非触屏坑

### 7.1 能力解锁导致「按键没反应」

「能力即钥匙」类设计（攻击需先捡剑）下，`playerCombat.enabled == false` 时
攻击键**完全无反应**，且不报错。

排障顺序应把**业务门控放在输入链路之前**：先打一行
`bow.enabled / combat.enabled / CanAttack`，再去看指针。本轮为此绕了两天。

### 7.2 Animator 的 `Can Transition To Self`

`AnyState → 攻击状态` 的转移若勾了 `Can Transition To Self`，
条件一为真就**每帧重新进入该状态、把动画重置到第 0 帧** →
永远到不了伤害帧的动画事件 → 敌人不动、不掉血、动画停在首帧。

症状极具迷惑性（看着像状态机/动画事件丢了）。改法：

- 取消 `Can Transition To Self`
- 攻击状态加超时看门狗（动画事件万一不到也能自己退出）
- 看门狗的计时字段放**敌人自己身上**，不要放 `AttackState.Instance` 单例里
  （单例是所有单位共享的，多只同时攻击会互相覆盖）

---

## Step 8 反面清单（本项目实际走过的岔路，不要重走）

1. 把「按钮点不动」归因到 `GraphicRaycaster` / CanvasGroup / Layer 遮挡
   —— 单指正常时这些都不成立
2. 凭记忆判断 `activeInputHandler` 枚举含义，把 `1`（Input System）改成 `2`（Both）
   —— Unity 2021 是 `Old=0 / New=1 / Both=2`，原值本来就是对的
3. 相信一个「恒报 0」的诊断件，直接得出「平台层吞触摸」的结论
4. 用 `Touchscreen.touches.Count` 当活跃手指数
5. 在诊断件里开 `TouchSimulation`，制造幽灵指针后又去追查「松手不停」
6. 只验证单指就宣布修好 —— 多指才是这类 bug 的唯一判据
7. 把「玩家还没捡到武器」当成输入 bug 查了两天

**一句话**：每一条都源于「跳过自证、直接下结论」。
先把观测手段验证一遍，再谈结论。

---

## 附：本工具包的内容

| 文件 | 作用 |
|---|---|
| `MobileTouchHandbook.md` | 本手册，AI 按它执行 |
| `TouchDiagnostics.cs` | 可直接拖进项目的触屏诊断组件（OnGUI 覆盖层，已踩完坑） |
