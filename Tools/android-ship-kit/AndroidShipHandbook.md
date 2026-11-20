# Android 出包与移动端适配手册（Android Ship Handbook）

> **使用方式**：给一个 Unity 项目做安卓出包/移动端适配时，对 AI 说——
> 「读 `<本文件所在目录>\AndroidShipHandbook.md`，按它执行」
> 本文件所在目录即工具包根目录，下文称 `KIT_DIR`。
> 位置约定：`<工程根>/Tools/android-ship-kit/`，与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
> 不纳入工程 git，由本工作区（可复用资源库）统一版本化。
>
> **这不是管线**：没有阶段脚本链、没有自动产物，是「一份手册 + 四个可复制载荷 + 一个 CI 模板」。
>
> 内容来自一个类塞尔达 2D 手游（Unity 2021.3.45f2c1 中国版 + Android，IL2CPP + Gradle）
> 从「点 Build 就报错」到「稳定出包 + 真机验收」的全过程。下面每条都对应一次真实失败。

---

## 0. 三十秒判断表

| 症状 | 最可能的根因 | 先查什么 |
|---|---|---|
| 出包直接 Cancelling，提示 Active Input Handling | 配成了 Both，Android 不支持 | `ProjectSettings.asset` 的 `activeInputHandler`，必须是 `1` |
| 报 `CS0234`，说找不到 UnityEditor | 运行时代码误引用 `UnityEditor` | `Assets/Scripts/**` 里 grep `UnityEditor`（Editor 子目录除外） |
| 卡在 Shader 编译，日志不动、CPU 也不动 | 双图形 API 把编译进程池顶满后死锁 | `GetGraphicsAPIs(Android).Length`，收窄为单 Vulkan |
| BuildPipeline 直接失败，没给有用信息 | Android 包名为空（只配了 Standalone） | `applicationIdentifier` 三端都要写 |
| 装到 64 位手机提示不兼容 | 只勾了 ARMv7 | `AndroidTargetArchitectures` 要含 ARM64，且后端必须 IL2CPP |
| 装完打开白屏 | Build Settings 没有启用场景 | `EditorBuildSettings.scenes` |
| `adb install` 被拒 | 国产 ROM 的安装管控 | 改 `push` + `pm install -r -t` |
| 覆盖安装后还是旧界面 | versionCode 没递增 | `bundleVersionCode` |
| 切后台回来角色自己往前跑/掉进度 | 没处理 Pause/Focus | 运行时 `OnApplicationPause` + 自动存档 |
| 刘海屏/挖孔屏上按钮被切 | 没用安全区 | `Screen.safeArea` → `SafeAreaFitter` |

---

## Step 1 工程配置：一次配好，之后幂等

装 `MobileSetup.cs` → `Assets/Scripts/Editor/`，改顶部三个常量（公司名/产品名/包名），
然后执行菜单 **Tools/Setup/Configure Mobile**。重复执行结果一致，可安全纳入版本管理。

它固化的配置（都是新工程默认值不可用的项）：

| 项 | 值 | 为什么 |
|---|---|---|
| 包名 | `com.<公司>.<应用>` | **三端都要写**（Android/iOS/Standalone）。只配 Standalone 是最常见的出包失败原因 |
| 架构 | `ARMv7 + ARM64` | 只勾 ARMv7 装不上 64 位设备；ARM64 必须 IL2CPP |
| 脚本后端 | IL2CPP / Release | Mono 不支持 ARM64 |
| 托管裁剪 | Low | 先求稳；上架前再评估 Medium |
| minSdk | 23 | 覆盖足够老设备，且避开 22 以下的权限模型差异 |
| targetSdk | Auto | 跟随安装的 SDK；上架前按商店要求固定 |
| 方向 | 横屏锁定（LandscapeLeft 起步） | 2D 俯视玩法横屏可玩性更好；竖屏只在明确需要时开 |
| 图形 API | **只留 Vulkan** | 见 Step 3 的死锁 |
| Active Input Handling | `1`（Input System New） | Both 在 Android 上是硬性拒绝 |
| ColorSpace | Linear | 项目实测观感更好；低端机若不达标改 Gamma |
| 帧率 | 60 上限 + vSync 0 | 移动端 vSync 会显著增加耗电与发热 |
| 启动屏 | 关闭 | 小体积项目没必要 |

> **`activeInputHandler` 没有公开 C# API**，只能改 `ProjectSettings.asset` 文本，
> 且**改完必须重启编辑器**才生效——这一点代码绕不过去，脚本里要明确提示。

---

## Step 2 出包：优先走脚本，不手点 Build Settings

装 `BuildScript.cs` → `Assets/Scripts/Editor/`，提供：

- 菜单 `Build/出包/Android APK (内测)`
- 菜单 `Build/出包/Android AAB (上架)`
- 菜单 `Build/检查出包配置`
- 命令行入口 `BuildScript.BuildApkBatch`（batchmode）

脚本强制做的四件事（手点最容易漏的）：

1. **切平台**：`activeBuildTarget != Android` 时先切，切完提示再执行一次（切平台会重启域）。
2. **场景列表非空**：空列表出包 = 白屏，Unity 不一定报错。
3. **versionCode 自增**：`AndroidPlayerSettings.bundleVersionCode` 走反射读写（Android 模块是条件程序集，直接引用会在没装模块的机器上编译失败）。
4. **保留符号表**：`androidCreateSymbols` 枚举值各版本不一致，按 `Public / DebugInfo / Full` 名称候选反射设置，否则线上崩溃拿不到可解析堆栈。

产物命名：`<产品名>_v<版本>_c<versionCode>_<yyyyMMdd_HHmm>.apk`，输出到**工程根/Builds/**。

### 为什么还要 batchmode 入口

GUI 模式下有两类情况会让出包永远不开始：

- 编辑器正在全量重编译，构建请求在编译中断时丢失；
- MCP/插件把主线程卡住（实测：序列化 Animator 抛异常后主循环再也不回来），
  此时菜单命令只是投递委托，**永远不执行且没有任何提示**。

batchmode 不依赖编辑器主循环是否健康：

```bat
Unity.exe -quit -batchmode -nographics -projectPath <工程根> ^
          -executeMethod BuildScript.BuildApkBatch -logFile <日志路径>
```

**batchmode 必须用明确退出码**（0 成功 / 1 失败），否则外层脚本分不清成败。

---

## Step 3 四个硬性卡点（全部实测踩过）

### 3.1 Active Input Handling = Both 被 Android 拒绝

```
Active Input Handling is set to Both, this is unsupported on Android ... Cancelling
```

Unity 2021 枚举：`0=Old / 1=New / 2=Both`。新工程常默认 Both，
工程一旦用了 `com.unity.inputsystem`，正确值就是 `1`。改成 `2` 不会更兼容，只会被拒。

### 3.2 运行时代码引用 UnityEditor → CS0234

IDE 自动补全常把 `using static UnityEditor.Timeline.Actions.MenuPriority` 之类塞进运行时脚本，
本文件一次没用。编辑器里不报错，出 Android 包时必炸。

规避：`Assets/Scripts/Editor/` 之外不允许出现 `UnityEditor`。CI 里加一条纯文本 grep 就能守住（见 Step 7）。

### 3.3 双图形 API → ShaderCompiler 死锁

原本配 `Vulkan + GLES3`（覆盖新旧设备的常见做法）。32 核机器上每个内置 shader 编译两遍，
`UnityShaderCompiler` 并行进程数顶满后**死锁**。

判据（三条同时成立）：

- ShaderCompiler 进程数**稳定**在一个高位（本项目是 32）
- 20 秒内这些进程 CPU **零增长**
- 构建日志**不再增长**，而 Unity 的 Responding 仍是 True（假象）

处置：收窄为单 API。Vulkan 覆盖率已足够；确需兼容极老设备再单独评估，不要双开。
出包前脚本会拦：`GetGraphicsAPIs(Android).Length > 1` 直接中止。

### 3.4 僵尸 ShaderCompiler 残留

上一次切平台留下的 `UnityShaderCompiler.exe` 可能僵死，`BuildPlayer` 会一直等它们的 IPC 而永不返回。
出包前粗筛：进程数 > 32 直接中止并提示先全部结束。

```powershell
Get-Process UnityShaderCompiler | Stop-Process -Force
```

### 3.5 包名 / 架构缺失

新工程 `applicationIdentifier` 只有 Standalone 条目 → Android 包名为空 → BuildPipeline 直接失败。
架构只有 ARMv7 → 64 位设备装不上。两项都已在 Step 1 覆盖。

---

## Step 4 真机安装（国产 ROM 实测）

```bash
# 1) versionCode 必须先递增，否则 MIUI 认为「同版本不覆盖」
#    （BuildScript 已自动 +1）

# 2) MIUI 拒绝 adb install（INSTALL_FAILED_USER_RESTRICTED）→ 改走 push + pm install
MSYS_NO_PATHCONV=1 adb push app.apk /data/local/tmp/app.apk
MSYS_NO_PATHCONV=1 adb shell pm install -r -t /data/local/tmp/app.apk

# 3) Git Bash 会把 /data/local/tmp/... 转成 Windows 路径 → 必须 MSYS_NO_PATHCONV=1

# 4) 装完黑屏且无日志：先 adb uninstall 再重装
#    （REPLACED but missing application info 状态错乱）

# 5) 抓日志前先扩缓冲，否则每秒刷的汇总会冲掉事件明细
adb logcat -G 16M
adb logcat -c
```

给用户的交付副本另推到 `Download`，并触发媒体扫描，否则文件管理器看不到：

```bash
MSYS_NO_PATHCONV=1 adb push app.apk /sdcard/Download/app.apk
MSYS_NO_PATHCONV=1 adb shell "am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Download/app.apk"
```

> 能力边界：production build 下 `adb root` 不可用，`sendevent` 写 input 设备被 SELinux 拒绝。
> 涉及多指等真机手势，命令无法复现，直接请人点。

---

## Step 5 运行时适配（`MobileRuntime.cs`）

挂到常驻对象（如 GameRoot），两个静态钩子按工程赋值：

```csharp
MobileRuntime.AutoSaveRequest = () => YourSaveSystem.Instance.SaveGame();
MobileRuntime.UiPausedProvider = () => YourDialogManager.Instance.IsInDialog;
```

它处理四件事：

1. **切后台暂停 + 自动存档**
   - `OnApplicationPause(true)` 存档；回来时**只解除「切后台造成的」暂停**，
     不能把玩家自己打开的面板顺手关了 → 用 `UiPausedProvider` 判断。
   - 部分安卓机型（分屏/画中画）只触发 `OnApplicationFocus` 不触发 Pause → **两个回调都要接**，
     否则这部分机型切出去不存档、回来掉进度。
2. **帧率**：`Application.targetFrameRate = 60` + `vSyncCount = 0`。
   放代码里而不是 PlayerSettings，因为编辑器与各平台 QualitySettings 的 vSync 行为不一致。
3. **不休眠**：`Screen.sleepTimeout = NeverSleep`（战斗中被锁屏很糟）。
4. **后台行为**：`runInBackground = false`，省电且降低被系统回收的概率。

> 多点触控：新 Input System 下是默认能力。旧代码里的 `Input.multiTouchEnabled`
> 在 New 模式下可能抛 `InvalidOperationException`，载荷里已 try/catch 包住。

---

## Step 6 屏幕适配

### 6.1 CanvasScaler 用「按高度匹配」

本项目全 Canvas：`ScaleWithScreenSize` + `1920x1080` + `MatchWidthOrHeight = 1`（匹配高度）。

理由：横屏 2D 游戏里**纵向可视范围**是玩法关键（上下不能裁掉），
按高度匹配能保证不同宽高比下纵向一致，超宽屏只是左右多看到一点。
反过来匹配宽度，超宽屏会上下裁切，UI 容易顶出屏幕。

### 6.2 安全区

挂 `SafeAreaFitter.cs` 到全屏 UI 根节点。它把 `Screen.safeArea` 归一化后写进锚点，
并在分辨率/安全区变化时自动重算。编辑器里用 `simulateInEditor` + `simulatedSafeArea`
预览刘海内缩，不用每次都出包。

### 6.3 多宽高比验收（必做）

至少在三个比例下过一遍，截图存档：

| 比例 | 代表设备 | 看什么 |
|---|---|---|
| 16:9 | 1080x1920 老机型 | 基准布局 |
| 19.5:9 | 主流全面屏 | 左右是否多出可玩区域、UI 是否贴边 |
| 4:3 | 平板/折叠屏展开 | 是否会裁切、留白是否可接受 |

再加一张**模拟刘海安全区**的截图。判据：所有可点控件都在安全区内、面板能完整显示。

### 6.4 全屏面板必须自带关闭按钮

本项目踩过：商店面板在小屏上超出屏幕，而关闭入口恰好在被裁掉的区域 → 面板关不掉、流程卡死。
修法两条同时做：面板尺寸随屏幕收缩（`ContentSizeFitter` / 锚点拉伸）+ **独立于内容区的关闭按钮**。

---

## Step 7 CI（可选，`ci/unity-build.yml`）

### 7.1 双 job 分层

| job | 触发 | 用途 | 耗时 |
|---|---|---|---|
| `compile-check` | 每次 push / PR | 只打开工程 + 编译脚本，抓 `error CS` | 1~2 分钟 |
| `build-apk` | 手动 `workflow_dispatch` | 完整 IL2CPP 出包 + 归档 | 3~6 分钟 |

不要每次提交都完整出包：IL2CPP 的 CPU 成本远高于编译检查的收益。

### 7.2 三个容易忽略的点

1. **中国版 Unity 的授权**：game-ci 的激活流程按国际版设计，2021.3.45f2c1（china_unity 分支）能否激活未验证。
   没配 `UNITY_LICENSE` / `UNITY_EMAIL` 时，job 用 `if` **显式跳过**而不是让它变红——
   避免出现「看起来坏了，其实只是缺配置」的假哨兵。有自建 Licensing Server 时用 `unityLicensingServer` 接入。
2. **Library 缓存**：冷编译极慢，缓存 `Library` 是收益最高的一项优化；key 用
   `hashFiles('Packages/manifest.json', 'ProjectSettings/ProjectVersion.txt')`。
3. **LFS**：美术资源走 LFS 时 `checkout` 必须 `lfs: true`，否则拉到的是几十字节的指针文件。

### 7.3 无许可证时的降级守卫

纯文本扫描，5 分钟内跑完，兜住最容易犯的两个错：

- 运行时代码泄漏 `UnityEditor` 引用（Android 必 CS0234）
- 超过 1MB 的 png/jpg/wav 没有走 LFS

### 7.4 CI 出包复用同一入口

`buildMethod: BuildScript.BuildApkBatch`。不要在 workflow 里另写一套构建参数，
否则本地与 CI 的校验逻辑会漂移。

---

## Step 8 出包验收清单

出包后逐项确认，全过才算可交付：

- [ ] `Build/检查出包配置` 无报错
- [ ] APK/AAB 大小在预期区间（本项目 IL2CPP 空场景级约 41~42MB）
- [ ] 包内 `lib/arm64-v8a` 与 `lib/armeabi-v7a` 的 `libil2cpp.so` 都在
- [ ] `mapping.txt` 与 `*.symbols.zip` 已归档（线上崩溃还原用）
- [ ] versionCode 比上一版大
- [ ] 真机安装成功、冷启动不白屏
- [ ] 三种宽高比 + 安全区截图全部通过
- [ ] 切后台再回来：进度在、角色不动、面板状态正确

---

## Step 9 反面清单

1. 手点 Build Settings 出包，忘记切平台 / 忘记场景 / 忘记升 versionCode
2. 把 `activeInputHandler` 改成 Both 企图「兼容两套输入」，结果 Android 直接拒绝
3. 为了让老设备兼容而同时开 Vulkan + GLES3，结果 ShaderCompiler 死锁
4. 看到「日志不动」先怀疑代码，没先看 ShaderCompiler 进程数与 CPU
5. 运行时代码里留 `using UnityEditor`，本地编辑器一切正常，出包才炸
6. 只配 Standalone 包名就出 Android 包
7. 只勾 ARMv7，64 位真机装不上
8. 覆盖安装后用界面判断新旧，而不是看 versionCode
9. 只测一种分辨率；或只测 16:9 就宣布适配完成
10. 面板在小屏超出屏幕且关闭按钮在可视区外 → 功能直接卡死
11. 切后台只接 `OnApplicationPause`，漏掉只触发 `OnApplicationFocus` 的机型
12. CI 里另写一套 BuildPipeline 参数，与本地脚本逻辑漂移

---

## 附：本工具包的内容

| 文件 | 作用 | 安装位置 |
|---|---|---|
| `AndroidShipHandbook.md` | 本手册 | — |
| `BuildScript.cs` | 一键出包 + 前置检查 + batchmode 入口 | `Assets/Scripts/Editor/` |
| `MobileSetup.cs` | 工程配置一键固化（幂等） | `Assets/Scripts/Editor/` |
| `MobileRuntime.cs` | 切后台暂停/存档、帧率、休眠 | `Assets/Scripts/`（挂常驻对象） |
| `SafeAreaFitter.cs` | 安全区适配 | `Assets/Scripts/UI/` |
| `ci/unity-build.yml` | game-ci 流水线模板 | `.github/workflows/` |

> 四个 `.cs` 都是**载荷**：放在 `Tools/` 下不会被编译（Unity 只编译 `Assets/`），
> 要用时复制进去；`ci/unity-build.yml` 同理，复制到 `.github/workflows/` 才生效。
