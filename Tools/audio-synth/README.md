# audio-synth — 程序化音频合成工具包

零素材生成 8-bit / 像素风 BGM 与音效，并做数值化质检。
来自一个类塞尔达 2D 手游：12 个音效 + 1 首循环 BGM，全部由代码合成。

位置：`<工程根>/Tools/audio-synth/`（与 `Tools/art-pipeline/`、`Tools/touch-kit/` 同级；
**不纳入工程 git**，由本工作区（可复用资源库）统一版本化）

## 目录

| 文件 | 作用 |
|---|---|
| `AudioSynthHandbook.md` | **主手册**。判断表 + 7 步流程 + 已知坑 + 反面清单 |
| `synth_audio.py` | 合成器：加法合成 / Karplus-Strong / 方波 / 带限噪声 |
| `check_audio.py` | 质检：削顶、静音、峰值、RMS、DC 偏移、循环接缝（带退出码） |

## 快速开始

```bash
# 1) 生成（默认输出 Assets/Audio）
python Tools/audio-synth/synth_audio.py

# 2) 质检（0=通过，1=有问题）
python Tools/audio-synth/check_audio.py Assets/Audio
```

产物：

```
Assets/Audio/
├── SFX/   SFX_SwordSwing.wav … 共 12 个
└── BGM/   BGM_PastoralTheme.wav（约 9.2s，无缝循环）
```

## 改成自己的项目

改 `synth_audio.py` 顶部配置区：

```python
SR = 44100                    # 采样率
SEED = 20261018               # 固定种子
DEFAULT_OUT = "Assets/Audio"  # 输出根目录
BGM_NAME = "BGM_PastoralTheme"
```

加音效：写一个返回波形的函数，注册进 `SFX_REGISTRY` 即可。

## 三条核心结论

1. **循环接缝不要用交叉淡化**——「多留尾拍、只取前 N 拍」才是对的。
2. **判定爆音不能比末帧与首帧**——要比拼接点跳变与音频内部典型跳变。
3. **固定随机种子**——否则产物不可复现，无法回归。
