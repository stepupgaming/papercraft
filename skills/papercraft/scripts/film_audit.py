"""Audit a rendered film shot by shot: what an owner sees in one viewing and an agent misses in three stills.

Finds the cuts (or takes them), then for every shot looks at its first, middle and last frame and reports:
  - void %:    the share of the frame that is empty or one flat slab (a black wall, a bare card, plain ground).
               Each frame is cut into a 16 x 9 grid; a cell is void when its brightness and colour barely vary.
               Blurred but busy areas (bokeh, lit windows, blurred props) still vary and pass.
  - flicker:   solid patches of pixels that flip to another value and straight back, at least twice in 12
               full-size frames, in the middle of the shot. Two coplanar cards z-fighting do this (props lying on
               their sheet at the same height read 0.55-0.8 %). Scattered single pixels (fine print shimmering
               under a moving camera), smooth motion and drifting sparkles do not count; the fastest whip in an
               accepted film read 0.25 %.
It writes contact sheets (one row per shot: start | middle | end, void cells tinted red, flicker pixels magenta)
and a JSON report, and exits non-zero when a shot fails a gate.

    python scripts/film_audit.py film.mp4 [--cuts 7,11,14.2] [--out audit/] [--max-void 30] [--max-flicker 0.4]
                                 [--skip-dark 0.035]

--cuts: the cut times in seconds (the scene's own SHOTS list is the truth; auto-detection can miss a cut between
        two similar shots or split a whip pan). --max-void: % of the frame (default 30: the accepted Cardboard
        Job v3 peaked at 28 %, the rejected v2 at 76 % and v1 at 87 %). --max-flicker: % of the
        frame in flipping patches (default 0.4). Frames darker than --skip-dark (mean
        luminance 0-1) are taken as intentional black and skipped.
Needs ffmpeg/ffprobe on PATH, numpy and Pillow.
"""
import argparse, json, os, subprocess, sys

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError as e:
    sys.exit(f'film_audit.py: needs numpy and Pillow ({e})')

AW, AH = 960, 540          # analysis size
GX, GY = 16, 9             # void grid


def probe(mp4):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=r_frame_rate,width,height:format=duration', '-of', 'json', mp4],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    st = d['streams'][0]
    n, m = st['r_frame_rate'].split('/')
    return float(d['format']['duration']), float(n) / float(m), int(st['width']), int(st['height'])


def frames_at(mp4, t, count=1, w=AW, h=AH):
    """count consecutive frames from time t as float arrays (h, w, 3) in 0-1."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.4f}', '-i', mp4, '-frames:v', str(count),
                          '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    k = len(raw) // (w * h * 3)
    return [np.frombuffer(raw[i * w * h * 3:(i + 1) * w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float32) / 255
            for i in range(k)]


def detect_cuts(mp4, fps, dur):
    """Cut times from a small greyscale pass over every frame: a frame difference far above its neighbours'."""
    w, h = 64, 36
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', f'scale={w}:{h}:flags=area,format=gray',
                          '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))
    cuts, last = [], -1e9
    for i in range(len(d)):
        lo, hi = max(0, i - 8), min(len(d), i + 9)
        nb = np.concatenate([d[lo:i], d[i + 1:hi]])
        base = np.median(nb) if len(nb) else 0
        t = (i + 1) / fps
        if d[i] > 6 and d[i] > 4 * base + 2 and t - last > 0.4 and t < dur - 0.2:
            cuts.append(round(t, 3)); last = t
    return cuts


def luminance(f):
    return f[..., 0] * 0.2126 + f[..., 1] * 0.7152 + f[..., 2] * 0.0722


def void_cells(f):
    """Boolean (GY, GX) grid: True where the cell barely varies in brightness and colour."""
    L = luminance(f)
    ch = f - f.mean(axis=2, keepdims=True)
    cw, chh = AW // GX, AH // GY
    g = np.zeros((GY, GX), bool)
    for j in range(GY):
        for i in range(GX):
            sl = (slice(j * chh, (j + 1) * chh), slice(i * cw, (i + 1) * cw))
            detail = L[sl].std() + 0.5 * ch[sl].std(axis=(0, 1)).mean()
            g[j, i] = detail < 0.022
    return g


def flicker_mask(fr, need=2, block=24, dense=0.3):
    """Solid patches of pixels that change and change straight back (a, b, a) at least `need` times over the
    frames: a block of block x block px counts when over `dense` of its pixels do (z-fighting), so lone
    shimmering pixels do not."""
    h, w = fr[0].shape[:2]
    if len(fr) < 3:
        return np.zeros((h, w), bool)
    cnt = np.zeros((h, w), np.int32)
    L = [luminance(f) for f in fr]
    for la, lb, lc in zip(L, L[1:], L[2:]):
        cnt += (np.abs(lb - la) > 0.06) & (np.abs(lc - lb) > 0.06) & (np.abs(lc - la) < 0.03)
    m = cnt >= need
    hb, wb = h // block, w // block
    d = m[:hb * block, :wb * block].reshape(hb, block, wb, block).mean(axis=(1, 3)) > dense
    out = np.zeros((h, w), bool)
    out[:hb * block, :wb * block] = np.repeat(np.repeat(d, block, 0), block, 1) & m[:hb * block, :wb * block]
    return out


def tint(f, cells, flick):
    im = (f * 255).astype(np.uint8).copy()
    cw, chh = AW // GX, AH // GY
    for j in range(GY):
        for i in range(GX):
            if cells[j, i]:
                sl = (slice(j * chh, (j + 1) * chh), slice(i * cw, (i + 1) * cw))
                im[sl] = (im[sl] * 0.55 + np.array([200, 30, 30]) * 0.45).astype(np.uint8)
    if flick is not None:
        im[flick] = [255, 0, 255]
    return Image.fromarray(im)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mp4'); ap.add_argument('--cuts', default=None); ap.add_argument('--out', default=None)
    ap.add_argument('--max-void', type=float, default=30.0); ap.add_argument('--max-flicker', type=float, default=0.4)
    ap.add_argument('--skip-dark', type=float, default=0.035)
    a = ap.parse_args()
    dur, fps, VW, VH = probe(a.mp4)
    cuts = [float(x) for x in a.cuts.split(',')] if a.cuts else detect_cuts(a.mp4, fps, dur)
    bounds = [0.0] + sorted(c for c in cuts if 0 < c < dur) + [dur]
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.mp4)), 'audit')
    os.makedirs(out, exist_ok=True)
    print(f'{a.mp4}: {dur:.2f} s at {fps:g} fps, {len(bounds) - 1} shots')
    shots, rows, fails = [], [], 0
    for k, (s, e) in enumerate(zip(bounds, bounds[1:])):
        pad = min(0.12, (e - s) / 4)
        times = [s + pad, (s + e) / 2, e - pad - 1 / fps]
        row, info = [], {'shot': k + 1, 'start': round(s, 2), 'end': round(e, 2), 'frames': []}
        for n, t in enumerate(times):
            f = frames_at(a.mp4, t)[0]
            dark = luminance(f).mean() < a.skip_dark
            cells = void_cells(f)
            fl = None
            if n == 1:      # flicker at full size: z-fighting is fine-grained and comes and goes
                big = flicker_mask(frames_at(a.mp4, max(s, t - 6 / fps), 12, VW, VH))
                fl = np.array(Image.fromarray(big.astype(np.uint8) * 255).resize((AW, AH), Image.NEAREST)) > 0
            fi = {'t': round(t, 2), 'dark': bool(dark), 'void_pct': 0.0 if dark else round(100 * cells.mean(), 1)}
            if fl is not None:
                fi['flicker_pct'] = round(100 * big.mean(), 3)
            info['frames'].append(fi)
            row.append(tint(f, cells if not dark else np.zeros_like(cells), fl))
        vmax = max(x['void_pct'] for x in info['frames'])
        flk = info['frames'][1].get('flicker_pct', 0)
        problems = []
        if vmax > a.max_void:
            problems.append(f'void {vmax:.0f}%')
        if flk > a.max_flicker:
            problems.append(f'flicker {flk:.3f}%')
        info['problems'] = problems
        fails += bool(problems)
        shots.append(info); rows.append((info, row))
        print(f'  shot {k + 1:2d} {s:6.2f}-{e:6.2f}  void {"/".join(str(x["void_pct"]) for x in info["frames"]):>16}'
              f'  flicker {flk:.3f}%  ' + ('; '.join(problems) if problems else 'ok'))
    # contact sheets, 8 shots a page, every frame in the video's own shape (a 9:16 Short is judged tall, never squashed
    # into 16:9 cells: that hid Paper Town v1's 16:9 staging)
    tw, th = (480, round(480 * VH / VW)) if VW >= VH else (round(480 * VW / VH), 480)
    try:
        font = ImageFont.truetype('arial.ttf', 18)
    except OSError:
        font = ImageFont.load_default()
    pages = []
    per = 8 if VW >= VH else 4     # tall frames: 4 shots a page keeps the sheet readable
    for p in range(0, len(rows), per):
        chunk = rows[p:p + per]
        sheet = Image.new('RGB', (tw * 3 + 230, th * len(chunk)), (24, 24, 28))
        dr = ImageDraw.Draw(sheet)
        for r, (info, row) in enumerate(chunk):
            for c, im in enumerate(row):
                sheet.paste(im.resize((tw, th)), (230 + c * tw, r * th))
            txt = f"shot {info['shot']}\n{info['start']:.2f}-{info['end']:.2f}s\n" + '\n'.join(info['problems'] or ['ok'])
            dr.multiline_text((10, r * th + 10), txt, fill=(255, 120, 120) if info['problems'] else (200, 220, 200), font=font)
        path = os.path.join(out, f'audit_{p // per + 1}.jpg')
        sheet.save(path, quality=85); pages.append(path)
    rep = {'mp4': a.mp4, 'duration': dur, 'fps': fps, 'cuts': bounds[1:-1], 'shots': shots, 'sheets': pages}
    with open(os.path.join(out, 'audit.json'), 'w') as fh:
        json.dump(rep, fh, indent=1)
    print('sheets: ' + ', '.join(pages))
    print(f'{fails} shot(s) fail a gate' if fails else 'all shots pass the void and flicker gates')
    print('Look at every sheet anyway: the gates catch empty frames and z-fighting, not leftovers, doubled signs, '
          'text cut by the frame or a hero hidden behind a prop.')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
