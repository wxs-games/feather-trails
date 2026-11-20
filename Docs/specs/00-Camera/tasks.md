# 00-Camera 任务清单

> 关联：requirements.md、design.md
> 版本：v1.0 | 日期：2026-11-03

---

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|----|------|------|------|--------|------|--------|------|----------|------|
| T-CAM-001 | 00-Camera | 创建 CameraConfig SO 并添加相机参数字段 | 功能 | P0 | 2h | | | SO 资产存在，字段可在 Inspector 修改 | 待办 |
| T-CAM-002 | 00-Camera | 定义 ICameraFollowTarget 与 ICameraController 接口 | 功能 | P0 | 2h | | | 接口可被其他系统实现 | 待办 |
| T-CAM-003 | 00-Camera | 实现 CameraController，固定俯视跟随目标 | 功能 | P0 | 6h | T-CAM-001, T-CAM-002 | LateUpdate 跟随目标，角度固定，零 GC | 待办 |
| T-CAM-004 | 00-Camera | 相机零 GC 检查（Profiler） | 性能 | P2 | 2h | T-CAM-003 | LateUpdate() 分配内存为 0 | 待办 |
| T-CAM-005 | 00-Camera | 编写 TC-CAM-001~005 测试用例并执行 | 测试 | P0 | 2h | T-CAM-003 | 所有测试用例通过 | 待办 |
