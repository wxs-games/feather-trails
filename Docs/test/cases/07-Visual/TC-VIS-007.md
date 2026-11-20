# TC-VIS-007 · 遗迹守卫三段特效

| 字段 | 内容 |
|---|---|
| 关联需求 | R-VIS-007 |
| 前置条件 | Unity 第三关测试入口，竖屏 540 × 1170 |
| 日期 | 2026-11-20 |

| 步骤 | 实际结果 |
|---|---|
| 推进到第 4 波并观察守卫登场 | 青金符阵与登场粒子随守卫触发。 |
| 推进到蓄力阶段 | 紫色聚能与红圈同时出现。81 个顶点的贴地采样、红圈直径和锁定位置检查通过，石路上完整可辨。 |
| 跑出红圈并推进到砸击 | 金橙冲击波、裂纹、尘土、火星和碎石触发。角色免伤。 |
| 下一次停在红圈内，然后推进至结算 | 角色扣 1 点血。结算时地面效果与粒子全部清除。 |

Unity 编辑器播放模式通过，控制台无错误。证据见 `Assets/Screenshots/Ruins_Boss_VFX_Arrival.png`、`Assets/Screenshots/Ruins_Boss_VFX_Windup.png`、`Assets/Screenshots/Ruins_Boss_VFX_Slam.png`。

悬崖边界回归覆盖东、西、南、北四处，随后回到石柱旁和开阔地继续施放，验证不同顶点数量的网格交替更新。证据见 `Assets/Screenshots/Ruins_Boss_Dodge_Edge.png`。
