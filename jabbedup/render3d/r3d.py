"""Render a three.js scene frame by frame in headless Chrome, draw 2D captions on top, encode to MP4.

render3d(scene, overlay, dur, out, events)  -> video
check3d(scene, overlay, times, prefix)      -> PNG check frames
overlay(c, t, info) draws captions with the 2D engine; info = whatever the scene's renderAt returned.
"""
import asyncio, base64, json, os, subprocess, sys
sys.path.insert(0, '/home/claude/vids')
os.environ.setdefault('BTH_BRAND', 'boxing')
import engine as E
import numpy as np
import skia

ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files']


async def _run(scene, times, on_frame, extra=''):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
        pg = await b.new_page(viewport={'width': 400, 'height': 400})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'file:///home/claude/three/scene.html?s={scene}&w={E.W}&h={E.H}{extra}')
        try:
            await pg.wait_for_function('window.ready === true', timeout=180000)
        except Exception:
            print('\n'.join(errs))
            raise
        for i, t in enumerate(times):
            res = await pg.evaluate(
                f"(() => {{ const info = window.renderAt({t}); "
                f"return [JSON.stringify(info || {{}}), document.getElementById('c').toDataURL('image/png')]; }})()")
            if errs:
                raise RuntimeError('\n'.join(errs))
            on_frame(i, t, json.loads(res[0]), base64.b64decode(res[1].split(',')[1]))
        await b.close()


def _compose(png, overlay, t, info, surf):
    c = surf.getCanvas()
    img = skia.Image.MakeFromEncoded(skia.Data.MakeWithCopy(png))
    c.clear(skia.ColorBLACK)
    c.drawImage(img, 0, 0)
    E.FRAME = int(round(t * E.FPS))
    overlay(c, t, info)


def check3d(scene, overlay, times, prefix, extra=''):
    surf = skia.Surface(E.W, E.H)

    def on(i, t, info, png):
        _compose(png, overlay, t, info, surf)
        surf.makeImageSnapshot().save(f'{prefix}_{t:05.2f}.png', skia.kPNG)
    asyncio.run(_run(scene, times, on, extra))


def render3d(scene, overlay, dur, out, events=None, extra=''):
    tmp = out.replace('.mp4', '.video.tmp.mp4')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{E.W}x{E.H}',
           '-r', str(E.FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = skia.Surface(E.W, E.H)
    info_ = skia.ImageInfo.Make(E.W, E.H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    arr = np.zeros((E.H, E.W, 4), dtype=np.uint8)
    n = int(round(dur * E.FPS))

    def on(i, t, info, png):
        _compose(png, overlay, t, info, surf)
        surf.readPixels(info_, arr)
        pr.stdin.write(arr.tobytes())
        if i % 90 == 0:
            print(f'frame {i}/{n}', flush=True)
    asyncio.run(_run(scene, [i / E.FPS for i in range(n)], on, extra))
    pr.stdin.close()
    if pr.wait() != 0:
        raise RuntimeError('ffmpeg video failed')
    if events is not None:
        wav = out.replace('.mp4', '.wav')
        E.write_audio(events, dur, wav)
        tmp2 = out.replace('.mp4', '.tmp.mp4')
        r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-i', wav, '-map', '0:v', '-map', '1:a',
                            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp2])
        if r.returncode != 0:
            raise RuntimeError('ffmpeg mux failed')
        os.replace(tmp2, out)
        os.remove(tmp)
        os.remove(wav)
    else:
        os.replace(tmp, out)
