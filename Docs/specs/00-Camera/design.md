# 00-Camera 技术设计

> 关联：requirements.md、Docs/gdd.md §三.6
> 版本：v1.0 | 状态：草稿 | 日期：2026-11-03

---

## 1. 系统总览（本模块）

相机模块负责提供可配置的固定俯视跟随相机，与具体游戏逻辑解耦。主角或其他可跟随目标只需实现 `ICameraFollowTarget` 接口，相机即可跟踪。

不依赖 NavMesh、不依赖具体角色类型，纯数学跟随。

---

## 2. 架构与类图

```
CameraConfig (ScriptableObject)
  ├─ cameraDistance: float = 19
  ├─ cameraAngle: float = 55
  ├─ smoothFactor: float = 0.1
  └─ followTarget: Transform

ICameraFollowTarget (接口)
  ├─ Transform FollowTransform { get; }

CameraController (MonoBehaviour, 挂在主相机)
  ├─ _config: CameraConfig
  ├─ _target: Transform
  ├─ _cameraTransform: Transform
  ├─ _offset: Vector3
  ├─ LateUpdate(): 维持相机位置 = target.position + offset，始终俯视目标
  ├─ SetTarget(Transform target): 切换跟随目标
  ├─ RecalculateOffset(): 根据距离与角度重新计算偏移
  └─ OnValidate(): 编辑器中参数变化时重新计算偏移
```

---

## 3. 接口定义

```csharp
public interface ICameraFollowTarget
{
    Transform FollowTransform { get; }
}

public interface ICameraController
{
    void SetTarget(Transform target);
    void SetConfig(CameraConfig config);
    Vector3 CurrentOffset { get; }
}
```

---

## 4. 数据流

1. 主角移动 → `Transform.position` 更新
2. `CameraController.LateUpdate()` 读取目标位置 → `target.position + _offset`
3. `Vector3.Lerp` 平滑插值到目标位置（可设为 1 实现瞬间跟随）
4. 相机旋转设为 `Quaternion.Euler(cameraAngle, 0, 0)`；水平偏移为 `cameraDistance / tan(cameraAngle)`，使相机中心视线对准目标原点
5. 编辑器修改 `CameraConfig` 字段 → `OnValidate()` 重新计算 `_offset`

---

## 5. 配置项（ScriptableObject）

### CameraConfig

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| cameraDistance | float | 19 | 相机与目标在 Y 轴上的距离（单位） |
| cameraAngle | float | 55 | 向下俯角（度），0 为水平、90 为正上方；有效范围 1–89 |
| smoothFactor | float | 0.1 | 平滑跟随系数，0=瞬间，1=不跟随 |

---

## 6. 边界与异常处理

| 情况 | 处理方式 |
|------|---------|
| 目标为 null | LateUpdate 提前返回，相机保持当前位置 |
| 编辑器中参数修改 | `OnValidate()` 自动重新计算偏移，无需运行 |
| 切换跟随目标 | `SetTarget()` 立即更换，下一帧 LateUpdate 生效 |
| 相机被手动移动 | 下一帧 LateUpdate 会重新覆盖位置，以跟随为准 |

---

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|------|------|------|------|
| v1.0 | 2026-11-03 | 初稿 | 从 01-Movement 迁出独立相机模块 |
