# android-ship-kit — 安卓出包与移动端适配工具包

把 Unity 工程从「点 Build 就失败」推到「稳定出包 + 真机验收通过」的一套经验包：
**手册 + 四个载荷 + 一个 CI 模板**。来自一个类塞尔达 2D 手游的真实出包过程。

位置：`<工程根>/Tools/android-ship-kit/`（与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
**不纳入工程 git**，由本工作区（可复用资源库）统一版本化）

## 目录

| 文件 | 作用 | 复制到 |
|---|---|---|
| `AndroidShipHandbook.md` | **主手册**。判断表 + 9 步流程 + 反面清单 | — |
| `BuildScript.cs` | 一键出包、前置检查、versionCode 自增、batchmode 入口 | `Assets/Scripts/Editor/` |
| `MobileSetup.cs` | 工程配置一键固化（包名/架构/方向/图形 API/输入处理） | `Assets/Scripts/Editor/` |
| `MobileRuntime.cs` | 切后台暂停+存档、帧率、不休眠、多点触控 | `Assets/Scripts/` |
| `SafeAreaFitter.cs` | 刘海/圆角/手势条安全区适配 | `Assets/Scripts/UI/` |
| `ci/unity-build.yml` | game-ci 流水线（编译检查 + 手动出包 + 无证守卫） | `.github/workflows/` |

## 怎么用

**首次接入** —— 对 AI 说：

> 读 `<本目录>\AndroidShipHandbook.md`，按它执行。

最短路径：

1. `MobileSetup.cs` → `Assets/Scripts/Editor/`，改顶部三个常量，菜单 `Tools/Setup/Configure Mobile`
2. **重启编辑器**（`activeInputHandler` 改了必须重启才生效）
3. `BuildScript.cs` → `Assets/Scripts/Editor/`，菜单 `Build/检查出包配置` → `Build/出包/Android APK`
4. `MobileRuntime.cs` → `Assets/Scripts/`，挂常驻对象并接两个钩子
5. `SafeAreaFitter.cs` → `Assets/Scripts/UI/`，挂全屏 UI 根节点
6. 需要 CI 时再把 `ci/unity-build.yml` 复制到 `.github/workflows/`

## 四条核心结论

1. **出包失败先查配置，不查代码**：包名三端、ARM64+IL2CPP、`activeInputHandler=1`、
   单图形 API——这四项能解释绝大多数「点 Build 就失败」。
2. **`activeInputHandler=Both` 在 Android 上是硬性拒绝**，不是「更兼容」。
3. **日志不动 + CPU 不动 = ShaderCompiler 死锁**，不是代码死循环。
4. **屏幕适配至少验三种宽高比 + 安全区**，单比例通过不算适配完成。
