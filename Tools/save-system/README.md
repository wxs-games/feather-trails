# save-system — 注册表式存档

存档系统只做文件读写、场景延迟恢复、版本迁移；各系统通过 `ISaveParticipant` 自己存取。

位置：`<工程根>/Tools/save-system/`（与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
**不纳入工程 git**，由本工作区（可复用资源库）统一版本化）

## 目录

| 文件 | 作用 |
|---|---|
| `SaveSystemHandbook.md` | **主手册**：架构、接入、原子写入、版本迁移、坑、反面清单 |
| `ISaveParticipant.cs` | 参与者契约（SaveKey / CaptureJson / RestoreJson） |
| `SaveFile.cs` | 存档文件结构（version / sceneName / entries） |
| `SaveSystem.cs` | 注册表、原子写入、场景延迟恢复、版本迁移 |

## 快速开始

```csharp
// 1) 三个 .cs 复制到 Assets/Scripts/Core/，SaveSystem 挂常驻根对象

// 2) 有状态的系统实现参与者
public class StatsSaveParticipant : MonoBehaviour, ISaveParticipant
{
    public string SaveKey => "stats";
    public string CaptureJson() => JsonUtility.ToJson(StatsManager.Instance.Export());
    public void RestoreJson(string json) => StatsManager.Instance.Import(JsonUtility.FromJson<StatsData>(json));
    void OnEnable()  => SaveSystem.Register(this);
    void OnDisable() => SaveSystem.Unregister(this);
}

// 3) 存 / 读
SaveSystem.Instance.SaveGame();
SaveSystem.Instance.LoadGame();
```

## 四条核心结论

1. **参与者自己 ToJson**——`JsonUtility` 不能序列化 `object`/接口/字典。
2. **先写 .tmp 再替换**——最坏只丢最新一次存档，旧档必须完好。
3. **跨场景读档要等 `sceneLoaded`**，否则会被新场景初始化覆盖。
4. **版本低走迁移、版本高拒绝**，否则旧客户端会静默损坏新档。
