# -*- coding: utf-8 -*-
"""
音频质量检查模板：削顶、静音段、峰值、RMS、直流偏移、BGM 循环接缝。

用法：
    python check_audio.py [输出根目录]     # 默认 Assets/Audio

检查对象：
    <输出根>/SFX/*.wav   逐文件体检
    <输出根>/BGM/*.wav   体检 + 循环接缝判定（对目录下每个 wav 都做）

退出码：0 = 全部通过；1 = 存在问题（可直接接进 CI / 出包前卡口）。
仅依赖 numpy。

判据（可改「阈值区」）：
  - 峰值 >= 0.999                  → 触顶，必然削波
  - 连续满幅样本 > 3               → 削顶
  - RMS < 0.02                     → 几乎无声（接错文件/包络写错）
  - |DC 偏移| > 0.02               → 直流偏移，会发闷、占动态余量
  - 循环拼接点跳变 > 内部最大跳变×1.05 → 接缝爆音
"""
import sys
import os
import wave
import numpy as np

# ============================================================
# 阈值区（按项目口味调）
# ============================================================

SR = 44100
PEAK_LIMIT = 0.999          # 峰值触顶判定
CLIP_SAMPLES_MAX = 3        # 允许的满幅样本数
RMS_MIN = 0.02              # 低于此值视为几乎无声
DC_MAX = 0.02               # 直流偏移上限
SEAM_TOLERANCE = 1.05       # 接缝跳变相对内部上限的容差倍数


def load(path):
    with wave.open(path, 'rb') as w:
        assert w.getnchannels() == 1, "期望单声道：%s" % path
        assert w.getsampwidth() == 2, "期望 16bit：%s" % path
        assert w.getframerate() == SR, "期望 %dHz：%s" % (SR, path)
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768.0
    return data


def check(path):
    x = load(path)
    name = os.path.basename(path)
    peak = np.max(np.abs(x))
    rms = np.sqrt(np.mean(x ** 2))
    # 削顶检测：满幅样本数
    clip = int(np.sum(np.abs(x) >= PEAK_LIMIT))
    # 静音检测：最长连续近零段（10ms 为窗口）
    frame = int(SR * 0.01)
    frames = x[:len(x) // frame * frame].reshape(-1, frame)
    quiet = np.max(np.abs(frames), axis=1) < 0.005
    max_quiet = 0
    run = 0
    for q in quiet:
        run = run + 1 if q else 0
        max_quiet = max(max_quiet, run)
    # DC 偏移
    dc = float(np.mean(x))
    return {
        "name": name,
        "dur": len(x) / SR,
        "peak": float(peak),
        "rms": float(rms),
        "clip": clip,
        "maxQuietMs": max_quiet * 10,
        "dc": dc,
        "flags": _flags(peak, rms, clip, dc),
    }


def _flags(peak, rms, clip, dc):
    flag = ""
    if peak >= PEAK_LIMIT:
        flag += " 峰值触顶"
    if clip > CLIP_SAMPLES_MAX:
        flag += " 削顶%d样本" % clip
    if rms < RMS_MIN:
        flag += " 几乎无声"
    if abs(dc) > DC_MAX:
        flag += " DC偏移大"
    return flag


def seam_check(path):
    """
    循环接缝检查：模拟真实循环播放（把音频首尾相接拼两遍），
    在拼接点附近取窗口，看是否存在瞬时跳变（爆音）。

    【关键】不能直接比较「最后一帧 vs 第一帧」——音乐首尾相位本来就不同，
    直接相减必然得到接近峰值的差值，那是误判。
    真实判据：拼接点的逐样本跳变，是否与音频内部已有的典型跳变同量级。
    """
    x = load(path)
    looped = np.concatenate([x, x])          # 真实循环播放的样子
    n = len(x)
    win = int(SR * 0.05)

    # 拼接点位于索引 n，取 [n-win, n+win]
    seg = looped[n - win: n + win]
    seam_jump = float(np.max(np.abs(np.diff(seg))))

    # 基准：音频内部随机位置的最大逐样本跳变
    rng = np.random.default_rng(1)
    typical = []
    for _ in range(200):
        i = rng.integers(win, n - win)
        seg2 = looped[i:i + 2 * win]
        typical.append(np.max(np.abs(np.diff(seg2))))
    typical_max = float(np.max(typical))
    typical_med = float(np.median(typical))

    return seam_jump, typical_max, typical_med


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "Assets/Audio"
    if not os.path.isdir(root):
        print("目录不存在：%s" % root)
        sys.exit(1)

    print("%-24s %7s %8s %8s %6s %9s %8s" % ("文件", "时长", "峰值", "RMS", "削顶", "最长静音", "DC偏移"))
    print("-" * 80)
    problems = []

    for sub in ("SFX", "BGM"):
        d = os.path.join(root, sub)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.lower().endswith(".wav"):
                continue
            r = check(os.path.join(d, f))
            print("%-24s %6.2fs %8.4f %8.4f %6d %7dms %8.4f%s" % (
                r["name"], r["dur"], r["peak"], r["rms"], r["clip"],
                r["maxQuietMs"], r["dc"], r["flags"]))
            if r["flags"]:
                problems.append(r["name"] + r["flags"])

    # BGM 循环接缝：对 BGM 目录下每个 wav 都验（不写死文件名）
    bgm_dir = os.path.join(root, "BGM")
    if os.path.isdir(bgm_dir):
        for f in sorted(os.listdir(bgm_dir)):
            if not f.lower().endswith(".wav"):
                continue
            seam, tmax, tmed = seam_check(os.path.join(bgm_dir, f))
            print("\n[BGM 循环接缝] %s（模拟真实循环播放）" % f)
            print("  拼接点最大逐样本跳变 = %.5f" % seam)
            print("  音频内部最大跳变     = %.5f  (基准上限)" % tmax)
            print("  音频内部中位跳变     = %.5f  (典型值)" % tmed)
            if seam <= tmax * SEAM_TOLERANCE:
                print("  结论：接缝在正常范围内，不会听出爆音")
            else:
                print("  结论：接缝跳变超出音频内部范围，可能听出爆音")
                problems.append("%s 接缝跳变 %.5f > 内部上限 %.5f" % (f, seam, tmax))

    print("\n结论：%s" % ("全部通过" if not problems else "有问题 -> " + "; ".join(problems)))
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
