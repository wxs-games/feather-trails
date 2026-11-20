# 测试用例（Test Case）

## 用例基本信息

| 字段 | 内容 |
|---|---|
| 用例 ID / 标题 | TC-MOV-007 / 起伏地面贴地点击移动 |
| 模块 / 需求追溯 | 01-Movement / R-MOV-007 |
| 优先级 / 类型 | P0 / 功能 |
| 自动化 | Unity Editor Play 内真实鼠标输入与编辑器观察器采样 |
| 前置条件 | Gameplay 使用 Relief_Ground，玩家指定该网格碰撞体，速度配置 5 |
| 测试数据 | Unity 2022.3.62f3c1；2026-11-03 |

## 步骤与预期

| # | 操作 | 预期结果 | 实际结果 | 通过 |
|---|---|---|---|---|
| 1 | 两次点击不同地面位置 | 命中起伏地面并向点击位置移动，到达后停止 | 两次输入均命中并到达，记录误差均为 0 | [x] |
| 2 | 采样角色移动时地面与根节点高度 | 角色根节点跟随碰撞表面，无可测高度差 | 观察器累计采样期间 Y 范围 -0.09174～0.09313，最大根节点高度差 0.000000（六位小数） | [x] |
| 3 | 退出 Play 并检查保存及恢复 | 立体地面和引用保留，备份可恢复平地 | 场景 dirty=false，地面引用正确；备份平地启用、地面引用为空；控制台 Error=0 | [x] |

## 预期汇总

两次点击可在起伏地面正确移动、到达、停止，角色根节点贴合指定地面碰撞表面。

## 实际结果与证据

| 项 | 内容 |
|---|---|
| 执行日期 / 执行人 | 2026-11-03 / Codex |
| 构建/提交 | Unity Editor Play；工作区非 Git 仓库 |
| 结果 | 编辑器鼠标专项通过；真实 Android、性能、逐脚 IK、运动中改向未作为本次证明 |
| 证据 | `Assets/Art/Environment/Ground/relief_gameplay_trace_v03.txt`、`relief_gameplay_v03.png`、`Docs/reviews/G4-2026-11-03.md` §17 |
| 缺陷 ID | 无本次实测缺陷；真机性能待测 |

## 备注

高度误差为角色根节点相对碰撞表面，并非脚部网格接触误差；测试采样累计包含静止帧，Y 变化及两次到达由轨迹记录提供。

## Android 真机追加（2026-11-03）

| 项 | 内容 |
|---|---|
| 设备 | OPPO `25053RT47C`（onyx），Android 16，`arm64-v8a`（`abilist32` 为空） |
| 包 | `com.DefaultCompany.Weixin` v0.1，`armeabi-v7a`，Android Debug 签名 |
| APK | `%TEMP%\WeixinReliefDevice_20261103.apk`，SHA-256 `b0e5411b94e69ac19c6c2b59015c6d184e437db81d6a342f3ca4ee89193ce3b5`，`result=Succeeded errors=0` |
| 安装 | `adb install -r` 覆盖成功，保留数据 |
| 运行状态 | Unity 2022.3.62f3c1，Vulkan / Adreno 825，竖屏 1280×2772，无 Error / Exception |
| 移动验证 | `adb shell input swipe` 注入后角色朝向 / 位移 / 动画切换正常，相机跟随；**标注为系统注入，非真实手指硬件触摸** |
| 起伏可见性 | 真机与编辑器截图均显示地面视觉近平坦（Y 范围 ±0.09，近 90° 俯视不可辨） |
| 未覆盖 | 真实手指触摸时延、逐脚 IK 接触、满载性能、长时位移一致性 |
| 证据 | `Scene_Acceptance_20261103/Device_Relief_{Idle,MoveRight,MoveUp}_20261103.png` |

结果：真机安装与触摸移动功能通过；起伏视觉可辨识性与性能未在本用例内证明。

## Android 真机坐标采样追加（2026-11-03 第二轮）

| 项 | 内容 |
|---|---|
| 目的 | 前轮 swipe 注入只能观察到朝向/动画变化，缺游戏内坐标证据；本轮以临时探针（DeviceTraceProbe）在真机采集主角世界坐标轨迹 |
| 设备/包 | 小米 `25053RT47C`，Android 16，1280×2772；`com.DefaultCompany.Weixin` v0.1，Debug 签名，`adb install -r` 覆盖安装 |
| APK | `%TEMP%\WeixinReliefTrace_20261103.apk`（Development，含临时探针），`result=Succeeded errors=0`，137,350,369 字节 |
| 注入 | `adb shell input touchscreen tap` —— **系统注入，非真实手指硬件触摸** |
| 点击到达 | 两次 tap 均产生 MOVE_START→MOVE_END，终点坐标与目标完全一致（水平误差 0；F4 轮含 Y 轴误差 0） |
| 速度 | 8.511 单位/1.700s=5.01、6.762/1.367=4.95，与 CombatConfig.MoveSpeed=5 吻合 |
| 贴地（真机） | F4 采样：起点 Y=0.1036 → 终点 Y=-0.0194；路径 Y 序列 0.1144→0.0801→0.0241→0→0.0193→0.0413→0→-0.0194，随起伏连续变化，量级与编辑器采样一致 |
| 注入→响应时延 | 两次 MOVE_START 的 wall 时间均早于 adb 命令返回时刻（约 -125ms/-145ms），响应发生在注入完成瞬间；该口径不含真实触摸硬件路径 |
| 性能（Profiler 直连，含 Profiler 开销） | 300 帧：avgFrame=33.41ms（≈30 FPS）、maxFrame=50.38ms、minFps=19.9；GPU 计时器设备不上报。负载仅 1 角色+地面，不满足 NF-VIS-001 满载条件；30 FPS 紧凑分布疑为系统帧率策略（工程未设置 targetFrameRate） |
| 内存 | TOTAL PSS≈390MB、Native Heap≈37.9MB、EGL mtrack≈28MB（运行中） |
| 工程恢复 | 探针组件已移除、脚本已删除、场景与备份 SHA256 一致（A6512384…363）、控制台 Error=0 |
| 未覆盖 | 运动中改向、真实手指时延、逐脚 IK、满载性能 |
| 证据 | `Assets/Art/Environment/Ground/relief_device_trace_20261103.txt` 及同目录 4 张截图；`Docs/reviews/G4-2026-11-03.md` §19 |

结果：真机点击移动到达与起伏贴地（根节点）通过（系统注入口径）；性能部分完成（当前负载 30 FPS，满载未验证）。
