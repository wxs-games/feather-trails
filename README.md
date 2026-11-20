# 羽迹 · Feather Trails

《羽迹》是一款开发中的 Unity 竖屏生存闯关游戏。小鸭为了找回戴红帽的乌龟伙伴，穿过草原、沙漠和遗迹庭院。玩家可以自由走位，用闪现避开小怪的围堵，在遗迹庭院迎战守卫。

## 打开工程

1. 克隆仓库，在 Unity Hub 中添加仓库根目录。
2. 使用 **Unity 2022.3.62f3c1** 打开工程，等待资源导入。测试 Android 时，在 Unity Hub 为该版本安装 **Android Build Support**、**Android SDK & NDK Tools** 和 **OpenJDK**。
3. 打开 `Assets/Scenes/Production/BootstrapLoading_v01.unity` 并进入 Play。注册并登录本机测试账号。该账号第一次进入时播放开场漫画，之后直接进入游戏主界面。

游戏以 **9:19.5 竖屏**为布局基准。在 Unity 的 Game 视图可选等比例的 **6:13** 预设。

## 操作

| 平台 | 移动 | 闪现 |
| --- | --- | --- |
| 手机 | 拖动带鸭掌图标的摇杆 | 按住冲刺小鸭按钮，拖动瞄准，松手释放。拖回中心松手可取消。 |
| PC / Unity 编辑器 | 鼠标左键点击地面 | 鼠标右键点击目标地点 |

在关卡内打开「暂停 → 设置 → 摇杆布局」，可以切换左右手预设，或在暂停的关卡画面上自定义位置。布局与关卡进度按本机账号保存。

## 单独测试关卡

在 Unity 中直接打开对应场景，然后进入 Play，可跳过登录和前置关卡。

| 关卡 | 场景 |
| --- | --- |
| 第 1 关 · 草原 | [Level_01_Grassland.unity](Assets/Scenes/Production/Level_01_Grassland.unity) |
| 第 2 关 · 沙漠 | [Level_02_Desert.unity](Assets/Scenes/Production/Level_02_Desert.unity) |
| 第 3 关 · 遗迹庭院 | [Level_03_Ruins.unity](Assets/Scenes/Production/Level_03_Ruins.unity) |

## Android 测试包

打开 `File → Build Settings`，切换到 Android。构建场景列表以 `BootstrapLoading_v01` 为首场景。选择 `Build` 生成 APK，或连接设备后用 `Build And Run` 安装测试。APK、Unity 缓存和本机设置由 [Git 忽略规则](.gitignore) 排除。

## 项目资料

- [游戏设计文档](Docs/gdd.md)
- [关卡设计文档](Docs/ldd/wave-survival.md)
- [美术规范](Docs/art/art-bible.md)
- [制作流程与阶段门禁](Docs/process/README.md)
