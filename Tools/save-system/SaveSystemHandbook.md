# 存档系统手册（Save System Handbook）

> **使用方式**：项目要做存档/读档时，对 AI 说——
> 「读 `<本文件所在目录>\SaveSystemHandbook.md`，按它执行」
> 本文件所在目录即工具包根目录，下文称 `KIT_DIR`。
> 位置约定：`<工程根>/Tools/save-system/`，与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
> 不纳入工程 git，由本工作区（可复用资源库）统一版本化。
>
> **这不是管线**：三个源码类 + 一份手册，没有阶段链。
>
> 本包是**注册表式精简版**：存档系统不认识任何业务系统。
> 源工程那版把 7 个系统的 Capture/Apply 硬编码在 `SaveSystem` 里，
> 每加一个系统就要改三处——那是被本包刻意替换掉的写法。

---

## 0. 三十秒判断表

| 症状 | 最可能的根因 | 先查什么 |
|---|---|---|
| 读档后背包/技能全空 | 存档里存了 SO 引用，JSON 读回来是 null | 是否只存字符串 ID（配 `unity-game-database-kit`） |
| 读档后角色位置漂移 | 用 `transform.position` 写刚体，且没清速度 | 有 `Rigidbody2D` 时写 `body.position` + 清零 velocity |
| 读档报「解析失败」 | 结构变了但版本号没升 / 没写迁移 | `version` 与 `Migrator` |
| 存档写一半断电后打不开 | 直接覆盖正式文件 | 是否走 `WriteAtomic`（先写 .tmp） |
| 新增系统读老档报错 | 参与者没找到自己的段 | `Apply` 里缺段应「保持初始状态」而不是报错 |
| 切后台回来掉进度 | 只接了 `OnApplicationQuit` | 是否接 `OnApplicationPause/Focus`（配 `MobileRuntime`） |
| 关闭 Domain Reload 后参与者重复 | 静态注册表没清 | `[RuntimeInitializeOnLoadMethod(SubsystemRegistration)]` |
| 读档后所有系统都是初始值 | 参与者在 `SaveSystem` 之前注册失败 / SaveKey 为空 | `SaveSystem.ParticipantCount` 与控制台错误 |

---

## Step 1 架构：三件套

```
ISaveParticipant          SaveFile                 SaveSystem
  SaveKey                   version                 注册表 / 写文件 / 切场景 / 版本校验
  CaptureJson()      <--    entries[]: {key,json}   不认识的业务类型为零
  RestoreJson(json)
```

关键取舍：**参与者自己 `JsonUtility.ToJson`**，而不是把 `object` 交给存档系统。
原因是 `JsonUtility` 不能序列化 `object` / 接口 / `Dictionary` / `ScriptableObject` 引用。
各系统自己负责序列化，存档系统只搬字符串。

---

## Step 2 接入一个系统

实现接口（以任务系统为例，完整文件见 `unity-quest-kit` 的 `optional/QuestSaveParticipant.cs`）：

```csharp
public class QuestSaveParticipant : MonoBehaviour, ISaveParticipant
{
    public string SaveKey => "quests";

    public string CaptureJson()
        => JsonUtility.ToJson(QuestManager.Instance.ExportSaveData());

    public void RestoreJson(string json)
    {
        if (string.IsNullOrEmpty(json)) return;
        QuestManager.Instance.ImportSaveData(JsonUtility.FromJson<QuestsData>(json));
    }

    void OnEnable()  => SaveSystem.Register(this);
    void OnDisable() => SaveSystem.Unregister(this);
}
```

挂到与 `SaveSystem` 同一个常驻对象（或任意常驻对象）上即可。

**SaveKey 规则**：小写、复数、语义稳定（`stats` / `inventory` / `exp` / `skills` / `quests` / `player`）。
进过存档后**不能改名**——改名等于老档这一段丢失。

---

## Step 3 存 / 读流程

```csharp
SaveSystem.Instance.SaveGame();   // 手动存
SaveSystem.Instance.LoadGame();   // 手动读
SaveSystem.HasSave;               // 有没有档（决定「继续游戏」按钮是否可点）
```

### 存档流程

1. 建 `SaveFile`（版本、时间、场景名）
2. 遍历注册表，逐个 `CaptureJson()`
3. 组装 `entries[]`，`JsonUtility.ToJson`
4. **原子写入**（见 Step 4）

### 读档流程

1. 读文件 → 校验版本
2. 版本低 → 走 `Migrator`；版本高 → 拒绝（防旧客户端覆盖新档）
3. 存档场景 ≠ 当前场景 → 记下数据，`LoadScene`，等 `sceneLoaded` 再应用
4. 场景一致 → 直接应用

**第 3 步是必须的**：新场景里各管理器的 `Start` 还没跑，此时写数据会被它们初始化覆盖，
表现为「读档后属性回满/任务清空」——而且只在跨场景读档时复现。

---

## Step 4 原子写入

```csharp
File.WriteAllText(path + ".tmp", json);
if (File.Exists(path)) File.Delete(path);
File.Move(path + ".tmp", path);
```

移动设备上进程随时可能被杀（切后台、低内存）。
直接覆盖正式文件时，写到一半被杀就会留下半截 JSON → 存档彻底打不开。

先写 `.tmp` 保证：**最坏情况是丢最新一次存档，旧档仍然完整**。

> 更严格的跨平台原子替换需要平台 API；对游戏来说「旧档不丢」比「绝对原子」更重要。

---

## Step 5 版本迁移

```csharp
// 结构变更时：CurrentVersion +1，并写一条迁移
SaveSystem.Migrator = file =>
{
    if (file.version < 2)
    {
        // 例：老档没有 player 段，补一个默认位置
        file.entries.Add(new SaveEntry { key = "player", json = "{}" });
    }
    return true;   // false = 无法迁移，拒绝读取
};
```

规则：

- **只加字段**：给默认值即可，通常不用升版本
- **删/改字段**：升版本 + 写迁移
- **改 SaveKey**：必须在迁移里把老 key 的内容搬到新 key
- **版本高于当前**：拒绝读取。否则新档的字段会被旧代码丢掉，下次保存就永久损坏

---

## Step 6 触发时机

| 时机 | 谁负责 |
|---|---|
| 菜单手动存/读 | UI 调 `SaveGame/LoadGame` |
| 退出游戏 | `SaveSystem.OnApplicationQuit`（`autoSaveOnQuit`） |
| 切后台 | `MobileRuntime`（`OnApplicationPause` + `OnApplicationFocus` 都接） |
| 关卡节点自动存 | 业务自己调 `SaveGame` |

手机端**必须**接切后台存档：进程被系统回收时不会触发 `OnApplicationQuit`。

---

## Step 7 已知坑（实际踩过）

### 7.1 `JsonUtility` 的四条硬限制

不能序列化：`Dictionary`、接口、`object`、`ScriptableObject` 引用、顶层数组。
解法分别是：平行列表、具体类型、参与者自己 ToJson、只存 ID、包一层对象。

### 7.2 场景未加载完就应用

见 Step 3 第 3 步。跨场景读档必须延迟到 `sceneLoaded`。

### 7.3 刚体位置写错

```csharp
var body = player.GetComponent<Rigidbody2D>();
body.position = new Vector2(x, y);
body.velocity = Vector2.zero;         // 不清会从存档点继续漂移
body.angularVelocity = 0f;
```

只写 `transform.position` 在 2D 物理里会被下一帧物理步覆盖。

### 7.4 单个参与者抛异常毁掉整档

`CaptureJson` 要 try/catch：一个系统出错只丢它自己那段，不能整份存档失败。
`RestoreJson` 同理——某段数据损坏不应阻止其它系统恢复。

### 7.5 重复 SaveKey

两个参与者用同一个 key，读档时后者覆盖前者，且不报错。
存档阶段用 `HashSet` 去重并 `LogError`，当场暴露。

### 7.6 关闭 Domain Reload 后静态注册表残留

Project Settings → Editor → Enter Play Mode Options 关掉 Domain Reload 时，
静态字段不会重置。用 `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]`
手动清空，否则参与者会重复注册。

### 7.7 新手系统读老档

老档没有新系统的段是**正常现象**，应该「保持初始状态 + 打一条 Log」，
而不是当成错误。反过来，`RestoreJson` 收到 `null/""` 也必须能安全返回。

---

## Step 8 反面清单

1. 存档里存 `ScriptableObject` 引用或 `Dictionary`
2. 直接覆盖正式存档文件（不做 .tmp）
3. 跨场景读档不等 `sceneLoaded`
4. 用 `transform.position` 设置刚体位置且不清速度
5. 结构改了不升 `version`、不写迁移
6. 读取比自己版本高的存档
7. 让旧客户端覆盖新档（静默丢字段）
8. 一个系统抓取失败就让整份存档失败
9. SaveKey 随手改名
10. 只接 `OnApplicationQuit`，指望手机切后台也会触发

---

## 附：本工具包的内容

| 文件 | 作用 |
|---|---|
| `SaveSystemHandbook.md` | 本手册 |
| `README.md` | 快速开始 |
| `ISaveParticipant.cs` | 参与者契约 |
| `SaveFile.cs` | 存档文件结构（版本/时间/场景/条目） |
| `SaveSystem.cs` | 注册表、原子写入、场景延迟恢复、版本迁移 |

> 三个 `.cs` 是**源码模板**，复制进 `Assets/Scripts/Core/` 后由 Unity 编译。
> 配套：`unity-game-database-kit`（字符串 ID ↔ SO）、`unity-quest-kit`（参与者示例）、
> `unity-android-ship-kit` 的 `MobileRuntime`（切后台存档）。
