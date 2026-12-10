"""m0n0 system sounds: short, quiet sine tones, synthesised here.

One timbre (a sine with a soft second partial), one loudness (-20 dBFS),
no reverb. Rising = something arrived or worked, falling = something left
or failed, repeated = needs attention. Written as 16-bit WAV (libcanberra
plays WAV), under the event names of the freedesktop sound naming spec as
Ocean uses them.
"""
import math, os, random, struct, wave

RATE = 48000
PEAK = 0.1  # -20 dBFS
A4 = 440.0
N = {"c5": 523.25, "e5": 659.25, "g5": 783.99, "a5": 880.0, "c6": 1046.5, "e6": 1318.5, "g4": 392.0, "a4": 440.0, "e4": 329.63, "c4": 261.63}


def tone(f, dur, attack=0.004, decay=None):
    n = int(RATE * dur)
    decay = decay or dur / 3.5
    out = []
    for i in range(n):
        t = i / RATE
        env = min(1.0, t / attack) * math.exp(-t / decay)
        tail = min(1.0, (n - i) / (RATE * 0.004))  # no click at the end
        s = math.sin(2 * math.pi * f * t) + 0.18 * math.sin(4 * math.pi * f * t)
        out.append(s * env * tail / 1.18)
    return out


def silence(dur):
    return [0.0] * int(RATE * dur)


def seq(*parts):
    out = []
    for p in parts:
        out += p
    return out


def notes(names, step=0.085, dur=0.16, gap=0.0):
    out = []
    for i, nm in enumerate(names):
        t = tone(N[nm], dur)
        start = int(RATE * i * (step + gap))
        if len(out) < start + len(t):
            out += [0.0] * (start + len(t) - len(out))
        for j, v in enumerate(t):
            out[start + j] += v
    return out


def click(f=2400, dur=0.025):
    return tone(f, dur, attack=0.001, decay=0.005)


def noise(dur=0.18, seed=7):
    rnd = random.Random(seed)
    n = int(RATE * dur)
    out, y = [], 0.0
    for i in range(n):
        y = 0.82 * y + 0.18 * (rnd.random() * 2 - 1)  # gentle low-pass
        env = min(1.0, i / (RATE * 0.003)) * math.exp(-(i / RATE) / (dur / 4))
        out.append(y * 3.0 * env)
    return out


def repeat(x, times, gap):
    out = []
    for i in range(times):
        out += x + (silence(gap) if i < times - 1 else [])
    return out


RISE = lambda: notes(["e5", "a5"])
FALL = lambda: notes(["a5", "e5"])
SOUNDS = {
    "bell": lambda: tone(N["a5"], 0.14),
    "bell-window-system": lambda: tone(N["a5"], 0.12),
    "dialog-information": lambda: notes(["e5", "c6"], step=0.07),
    "dialog-question": lambda: notes(["e5", "g5", "a5"], step=0.07),
    "dialog-warning": lambda: notes(["e5", "e5"], step=0.12, dur=0.11),
    "dialog-warning-auth": lambda: notes(["e5", "e5"], step=0.12, dur=0.11),
    "dialog-error": lambda: notes(["e5", "c5"], step=0.1),
    "dialog-error-serious": lambda: notes(["e5", "c5"], step=0.1),
    "dialog-error-critical": lambda: notes(["e5", "c5", "g4"], step=0.1),
    "completion-success": RISE, "outcome-success": RISE, "complete-media-burn": RISE,
    "completion-partial": lambda: tone(N["e5"], 0.12),
    "completion-rotation": lambda: click(1800, 0.03),
    "completion-fail": FALL, "outcome-failure": FALL, "complete-media-error": FALL,
    "desktop-login": lambda: notes(["c5", "e5", "g5", "c6"], step=0.11, dur=0.3),
    "service-login": lambda: notes(["c5", "g5"], step=0.09),
    "desktop-logout": lambda: notes(["c6", "g5", "e5", "c5"], step=0.11, dur=0.3),
    "service-logout": lambda: notes(["g5", "c5"], step=0.09),
    "device-added": lambda: notes(["g5", "c6"], step=0.06, dur=0.1),
    "device-removed": lambda: notes(["c6", "g5"], step=0.06, dur=0.1),
    "power-plug": lambda: notes(["g5", "c6"], step=0.06, dur=0.1),
    "power-unplug": lambda: notes(["c6", "g5"], step=0.06, dur=0.1),
    "media-insert-request": lambda: repeat(tone(N["g5"], 0.1), 2, 0.08),
    "message-new-instant": lambda: notes(["a5", "e6"], step=0.06, dur=0.12),
    "message-sent-instant": lambda: tone(N["e6"], 0.06),
    "message-attention": lambda: repeat(notes(["a5", "e6"], step=0.06, dur=0.12), 2, 0.1),
    "message-highlight": lambda: notes(["a5", "e6"], step=0.06, dur=0.12),
    "message-contact-in": lambda: notes(["e5", "a5"], step=0.06, dur=0.1),
    "message-contact-out": lambda: notes(["a5", "e5"], step=0.06, dur=0.1),
    "phone-incoming-call": lambda: repeat(notes(["a5", "e6", "a5", "e6"], step=0.06, dur=0.1), 3, 0.5),
    "alarm-clock-elapsed": lambda: repeat(repeat(tone(N["c6"], 0.09), 4, 0.06), 3, 0.45),
    "audio-volume-change": lambda: click(2200, 0.03),
    "button-pressed": lambda: click(),
    "button-pressed-modifier": lambda: click(1600),
    "trash-empty": lambda: noise(),
    "battery-low": lambda: repeat(tone(N["e5"], 0.12), 2, 0.1),
    "battery-caution": lambda: repeat(tone(N["c5"], 0.14), 3, 0.1),
    "battery-full": lambda: notes(["e5", "a5", "e6"], step=0.08),
    "game-over-winner": lambda: notes(["c5", "e5", "g5", "c6", "e6"], step=0.09, dur=0.25),
    "game-over-loser": lambda: notes(["g5", "e5", "c5", "g4"], step=0.14, dur=0.3),
    "theme-demo": lambda: seq(notes(["c5", "e5", "g5", "c6"], step=0.11, dur=0.3), silence(0.3), notes(["e5", "c6"], step=0.07)),
}


def write(path, samples):
    peak = max(1e-9, max(abs(s) for s in samples))
    k = PEAK / peak * 32767
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-32767, min(32767, s * k)))) for s in samples))


def build(out, name="m0n0"):
    base = os.path.join(out, "sounds", name)
    os.makedirs(os.path.join(base, "stereo"), exist_ok=True)
    for ev, fn in SOUNDS.items():
        write(os.path.join(base, "stereo", ev + ".wav"), fn())
    with open(os.path.join(base, "index.theme"), "w") as f:
        f.write("[Sound Theme]\nName=m0n0\nComment=m0n0: short, quiet sine tones\nInherits=freedesktop\n"
                "Directories=stereo\nExample=theme-demo\n\n[stereo]\nOutputProfile=stereo\n")
    return len(SOUNDS)
