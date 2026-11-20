# 01-Movement 技术设计

## 箱形障碍接触（R-MOV-008）

移动和敌人绕行复用球形扫掠。扫掠从箱形障碍接触点出发时，可根据探测起点到箱体最近点的水平向量辨别进入、横移和离开。只有零距离且沿箱体边缘或远离箱体的命中可跳过，其他障碍仍按距离参与判断。见 [TC-MOV-008](../../test/cases/01-Movement/TC-MOV-008.md)。

> 关联：requirements.md、Docs/gdd.md、Docs/ldd/wave-survival.md  
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-02

---

## 1. 系统总览（本模块）

手机通过浮动摇杆移动，第二根手指按下地面触发瞬移。PC 左键点击移动，右键点击瞬移。输入由场景中的 `VirtualJoystick` 统一过滤 HUD，移动、贴地与瞬移由 `MovementController` 处理。

相机为固定俯视相机，跟随主角 XZ 平面位置，Y 轴高度固定，不随主角移动而晃动。

摇杆在死区外按剩余行程映射到 0～1。方向和力度即时生效，松手停止；斜擦障碍时，先将当前步长投影到碰撞面的水平切线，再检查该候选路径和地面。跑步播放速率使用实际水平速度，转向使用随时间衰减的旋转插值。

2026-11-20（CR-20261120-06）：摇杆满推行程为外圈半径的 60%，死区仍以外圈半径为基准。手指超过满推距离时，摇杆中心随超出的距离移动。摇杆速度上调时从至少目标速度的 65% 起步，满推量在约 75 ms 内到达；收小输入或松手时立即减速。位移方向直接采用新输入。角色朝向相差 45° 时开始加快调整，90° 及以上使用 1.65 倍。斜擦障碍时，先前进到接触安全边距，再沿水平切线处理剩余步长；如遇第二处障碍，则截取到第二处的接触安全边距。

2026-11-20（CR-20261120-07）：共享鸭子预制体上的 `DuckFootPlacement` 以实际水平速度与动画周期率缩短低速步幅。它记录脚底触地位置并在支撑期保持，急转时脚部稍后跟上身体朝向，并抬脚离开支撑位。支撑权重在移速 2.1 至 3.5 单位/秒之间逐渐退出。单腿可伸长最多 14%。瞬移、击飞和离开跑步状态会清除脚印。校正在动画求值之后、脚步尘粒生成之前执行，作用于腿和脚节点。

2026-11-03（CR-20261103-03）：指定地面碰撞体时，水平位置仍按配置速度移动，每步直接向该碰撞体向下射线采样高度，终点按水平距离判定并在地面位置停止；未配置碰撞体时保持原平地行为。射线未命中时停止当前移动，避免离开地面。场景负责序列化地面引用；本方案不含动画逐脚 IK。

---

## 2. 架构与类图

```
VirtualJoystick (关卡 HUD)
  ├─ 处理触屏手指归属、摇杆力度映射与鼠标按钮
  ├─ 通过 EventSystem 射线检测过滤界面
  └─ 调用 SetJoystickInput、SetTargetScreen 或 TeleportToScreen

MovementController (MonoBehaviour, 挂在主角对象)
  ├─ currentTarget: Vector3
  ├─ isMoving: bool
  ├─ moveSpeed: float (从 CombatConfig SO 读取)
  ├─ Update(): 应用移动输入、扫掠障碍并贴地
  ├─ TeleportToScreen(): 射线点选地面并检查落点
  ├─ 到达目标（距离 < 0.1）：isMoving = false，抛出 OnMoveCompleted
  └─ 播放 Idle/Run 动画（通过 Animator 或 AnimationClip）

CameraController (MonoBehaviour, 挂在主相机)
  ├─ cameraDistance: float = 19 （相机与主角 Y 轴距离）
  ├─ cameraAngle: float = 55 （相机俯视角度，度）
  ├─ target: Transform （主角 transform）
  ├─ LateUpdate(): 维持相机位置在主角上方偏后，始终俯视主角
```

---

## 3. 瞬移反馈

瞬移先按最大距离截取目标，再确认地面与障碍。落点失败时沿原方向最多向近处找 1.25 个单位。成功位移当帧记录离开位置，抛出 `OnTeleported` 并进入冷却。`PlayerSoundEffects` 订阅该事件，播放音效以及起点和落点的青色短环。浮动摇杆的滑块亮度随 `TeleportReadyFraction` 恢复。

成功瞬移时立即面向释放方向。落地后按 `CombatConfig.TeleportFacingHoldSeconds` 保留该朝向 0.16 秒，移动摇杆仍控制位移。时间结束后恢复平滑转向，静止时保留闪现朝向。被冷却或无有效落点拒绝的瞬移不改变朝向。

---

## 4. 数据流

1. `VirtualJoystick` 在玩家移动更新之前采样触屏或鼠标输入。
2. `MovementController` 依据摇杆方向或点击目标计算单帧位移；成功移动后更新朝向与跑步速率。
3. 摇杆松手、正向受阻或点击移动抵达目标时，进入 Idle。点击移动到达目标时发出 `OnMoveCompleted`。

---

## 5. 配置项（ScriptableObject）

### CombatConfig（移动相关）

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| moveSpeed | float | 5 | 主角移动速度（单位/秒） |
| stopDistance | float | 0.1 | 判定到达目标的阈值 |
| rotationSpeed | float | 10（正式关卡 20） | 平滑转向收拢速率（每秒） |
| teleportLandingRecoveryDistance | float | 1.25 | 落点失败时可以向近处搜索的距离 |

### CameraConfig（相机相关，可单独 SO 或硬编码常量）

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| cameraDistance | float | 19 | 相机与主角 Y 轴距离 |
| cameraAngle | float | 55 | 相机俯视角度（度） |

---

## 6. 相机数据流

1. 主角移动 → MovementController 更新 transform.position
2. `CameraController.LateUpdate()` 跟随主角位置加当前相机偏移，以 `1 - pow(1 - smoothFactor, deltaTime * 60)` 算出该帧跟随量。
3. 相机始终俯视主角，不随主角旋转

## 7. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 点击 UI 按钮 | EventSystems 拦截，不触发移动 |
| 点击场景外（天空盒） | 射线未击中地面，忽略该次点击 |
| 游戏暂停 | 摇杆释放，移动及瞬移暂停，瞬移冷却跟随游戏时间 |
| 主角死亡 | isMoving = false，禁用 MovementController；相机停止跟随，保持当前位置 |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-02 | 初稿 | 基于 GDD/LDD 撰写 |
| v1.1 | 2026-11-02 | 补充 CameraController 及相机配置 | G4 开发前发现相机缺失，补全相机跟随逻辑 |
| v1.2 | 2026-11-20 | 记录正式关卡键位、移动节奏与瞬移反馈 | CR-20261120-05 |
| v1.3 | 2026-11-20 | 补充摇杆随手、起跑、折返和多接触滑边 | CR-20261120-06 |
| v1.4 | 2026-11-20 | 补充低速脚掌支撑和急转换步 | CR-20261120-07 |
