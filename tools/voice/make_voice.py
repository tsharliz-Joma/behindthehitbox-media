"""Narrate a Behind the Hitbox video in Charles's cloned voice.

Run with the voice environment's Python (see README.md):

  ~/cbx/bin/python make_voice.py cards VIDEO.mp4
      Prints the times (seconds) where the on screen text card changes,
      to help time each narration line.

  ~/cbx/bin/python make_voice.py mix VIDEO.mp4 LINES.json REF.mp4 OUT.mp4
      LINES.json is a list of {"start": seconds, "text": "line to say"}.
      REF is Charles's voice clip (any audio or video file).
      Makes each line in his cloned voice, places it at its start time,
      lowers the music under the voice, levels the mix for social (-14 LUFS)
      and writes OUT.mp4 with the original picture untouched.
      Then prints a transcript of every line so you can check the words,
      and warns when a line runs into the next one or past the end.

Charles agreed to have his voice cloned for these narration lines only.
Never use it to say anything else, and never copy the voice clip anywhere
outside the workspace.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

SR = 24000


def sh(*cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def cards(video):
    """Times where the top part of the frame (the text card) changes."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf",
                          "crop=iw:ih*0.3:0:ih*0.03,scale=108:50,format=gray",
                          "-r", "10", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 50, 108).astype(float)
    diffs = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2))
    changes, last = [], -10.0
    for i, d in enumerate(diffs):
        t = (i + 1) / 10
        if d > 3 and t - last > 1.0:
            changes.append(t)
            last = t
    print("Text card changes at:", ", ".join(f"{t:.1f}s" for t in changes))
    print("Video length:", f"{duration(video):.1f}s")


def trim_and_tighten(a, maxgap=0.35):
    """Cut leading and trailing silence and shorten long pauses inside a line."""
    loud = np.where(np.abs(a) > 0.01)[0]
    if len(loud) == 0:
        return a
    a = a[max(loud[0] - int(0.01 * SR), 0): loud[-1] + int(0.1 * SR)]
    w = int(0.02 * SR)
    n = len(a) // w
    quiet = [np.sqrt((a[i * w:(i + 1) * w] ** 2).mean()) < 10 ** (-40 / 20) for i in range(n)]
    keep = np.ones(len(a), bool)
    i = 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) * w > maxgap * SR and 0 < i and j < n:
                keep[i * w + int(maxgap * SR / 2): j * w - int(maxgap * SR / 2)] = False
            i = j
        else:
            i += 1
    return a[keep]


def words(s):
    return re.findall(r"[a-z0-9']+", s.lower().replace("’", "'"))


def mix(video, lines_path, ref, out):
    import torch
    import torchaudio as ta
    from chatterbox.tts import ChatterboxTTS

    lines = json.load(open(lines_path))
    lines.sort(key=lambda x: x["start"])
    vlen = duration(video)
    tmp = tempfile.mkdtemp()
    ref_wav = os.path.join(tmp, "ref.wav")
    sh("ffmpeg", "-y", "-i", ref, "-vn", "-ac", "1", "-ar", str(SR), ref_wav)

    model = ChatterboxTTS.from_pretrained(device="cuda" if torch.cuda.is_available() else "cpu")
    exaggeration = float(os.environ.get("VOICE_EXAGGERATION", "0.55"))
    cfg = float(os.environ.get("VOICE_CFG", "0.5"))

    track = np.zeros(int((vlen + 1) * SR), dtype=np.float32)
    clips = []
    for i, line in enumerate(lines):
        torch.manual_seed(7 + i)
        wav = model.generate(line["text"], audio_prompt_path=ref_wav,
                             exaggeration=exaggeration, cfg_weight=cfg)
        p = os.path.join(tmp, f"line{i}.wav")
        ta.save(p, wav, model.sr)
        a, sr = sf.read(p, dtype="float32")
        assert sr == SR
        a = trim_and_tighten(a)
        start = int(line["start"] * SR)
        track[start:start + len(a)] += a[:len(track) - start]
        clips.append((line, a))

    voice_path = os.path.join(tmp, "voice.wav")
    sf.write(voice_path, track[:int(vlen * SR)], SR)
    sh("ffmpeg", "-y", "-i", video, "-i", voice_path, "-filter_complex",
       "[1:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[vo][sc];"
       "[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=6dB[bg];"
       "[bg][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[duck];"
       "[duck][vo]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
       "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
       "-shortest", out)

    # Check: transcribe each line and flag timing problems.
    from faster_whisper import WhisperModel
    import librosa
    asr = WhisperModel("small", device="cpu", compute_type="int8")
    problems = 0
    print(f"\nWrote {out}\n")
    for i, (line, a) in enumerate(clips):
        end = line["start"] + len(a) / SR
        nxt = lines[i + 1]["start"] if i + 1 < len(lines) else vlen
        segs, _ = asr.transcribe(librosa.resample(a, orig_sr=SR, target_sr=16000), language="en")
        heard = " ".join(s.text.strip() for s in segs)
        want, got = words(line["text"]), words(heard)
        missing = [w for w in want if w not in got]
        flags = []
        if end > nxt:
            flags.append(f"RUNS {end - nxt:.2f}s INTO THE NEXT {'LINE' if i + 1 < len(lines) else 'LOOP'}")
        if len(missing) > max(1, len(want) // 5):
            flags.append("WORDS MAY BE WRONG")
        problems += bool(flags)
        print(f"[{line['start']:.1f}s to {end:.1f}s, next at {nxt:.1f}s] {line['text']}")
        print(f"   heard: {heard}")
        if flags:
            print("   CHECK: " + "; ".join(flags))
        elif end > nxt - 0.15:
            print("   note: almost no pause before the next line (fine, just tight)")
    print("\nAll lines look fine." if not problems else f"\n{problems} line(s) need a look.")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "cards":
        cards(sys.argv[2])
    elif len(sys.argv) >= 6 and sys.argv[1] == "mix":
        mix(*sys.argv[2:6])
    else:
        print(__doc__)
        sys.exit(1)
