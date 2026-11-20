# URP Toon Lit Shader（NiloCat）

| 项 | 值 |
|---|---|
| 上游 | https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample |
| 收录版本 | 无版本号（示例仓库，取默认分支快照） |
| commit | `fbe276e0df1d1f9379e13581c20b6a080a1a6977` |
| 许可 | MIT（本目录 `LICENSE`） |
| 最低 Unity | URP 7.2+ —— 本工程 2021.3 对应 URP 12，可用 |
| 体积 | 0.3 MB |
| 社区数据 | 7,822 ★，2026-07-02 仍有提交（2026-10-19 查询） |

## 解决什么问题

URP 自带的 `Lit` 是写实向 PBR。做二次元 / 卡通风格时，需要的是：

- **阶梯化的明暗**（不是连续的 Lambert 渐变，而是 2~3 档硬过渡）
- **描边**（外扩法线做 outline，且要随距离稳定）
- **高光可控**（卡通高光是一块形状，不是 GGX 分布）

这份 shader 是中文圈 URP 卡通渲染**引用最多的教学实现**：代码可读、注释完整、
只有 4 个 `.hlsl` + 1 个 `.shader`，改起来不费劲。

## 与本资源库的关系

若做 3D 版，这是**渲染风格的起点**；本项目 2D 美术是像素/手绘风，
转 3D 时最省事的路线就是"低模 + 卡通着色 + 描边"，而不是 PBR。

## 装配

复制 `package\` 到 `<工程根>\Assets\ThirdParty\URPToonLit\`
（不是 UPM 包，走 `Assets\ThirdParty\`）。

前提：工程使用 **URP**（`Assets → Create → Rendering → URP Asset`），
内置渲染管线（Built-in）**不适用**。

## 最小可用示例

1. 新建材质，Shader 选 `NiloCat/SimpleURPToonLitOutlineExample`
2. 拖一张 `_BaseMap`
3. `Outline Width` 给 `0.5~1.5`（按模型尺寸调），`Outline Color` 给深色
4. `Shade Step`（明暗分界）给 `0.5` 左右，`Indirect Light` 补环境光

## 注意

- **描边是法线外扩**，模型法线不连续（硬边、UV 接缝）处会断线；
  要么模型开 `Smooth Normals`，要么用后处理描边替代。
- 示例 shader **没有接入 SRP Batcher 的完整优化**，大量同材质角色时注意 DrawCall。
- 它不是完整光照方案（无阴影级联调优、无头发各向异性），是"入门 + 可改"的基线。
- 只收 shader，不含示例贴图与场景（上游仓库主体是演示工程，那些素材没必要进本库）。
