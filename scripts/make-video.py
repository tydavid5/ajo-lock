#!/usr/bin/env python3
"""Build the redesigned Ajo Lock walkthrough video.

Story: start inside the live ledger, attack the local rule copy, pay the
circle, release once, then return to chain proof. No voice track.
"""
import math
import os
import struct
import subprocess
import wave
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/ajo-lock")
OUT = os.path.join(ROOT, "demo-video")
RAW = os.path.join(OUT, "raw-redesign")
FRAMES = os.path.join(RAW, "bookend-frames")
os.makedirs(FRAMES, exist_ok=True)
W, H, FPS = 1280, 720, 30
BG = (9, 11, 10)
PANEL = (17, 21, 18)
LINE = (40, 48, 42)
INK = (242, 245, 239)
MUTED = (168, 179, 169)
ACCENT = (184, 243, 77)
WHITE = (238, 243, 234)
GREY = (105, 117, 106)


def font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def ease(t):
    return 1 - (1 - max(0, min(1, t))) ** 3


def centered(draw, y, text, fnt, fill):
    width = draw.textlength(text, font=fnt)
    draw.text(((W - width) / 2, y), text, font=fnt, fill=fill)


def logo(draw, cx, cy, r, angle, alpha=1):
    box = [cx - r, cy - r, cx + r, cy + r]
    width = max(7, int(r * 0.11))
    draw.arc(box, start=angle - 90, end=angle + 28, fill=ACCENT, width=width)
    draw.arc(box, start=angle + 48, end=angle + 150, fill=WHITE, width=width)
    draw.arc(box, start=angle + 170, end=angle + 250, fill=GREY, width=width)
    for i, color in enumerate([ACCENT, WHITE, GREY]):
        a = math.radians(angle - 90 + i * 120)
        x = cx + math.cos(a) * r
        y = cy + math.sin(a) * r
        dot = max(10, int(r * 0.17))
        draw.ellipse([x - dot, y - dot, x + dot, y + dot], fill=color)
    draw.ellipse([cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42], fill=(12, 15, 13), outline=LINE, width=2)
    key_r = max(7, int(r * 0.13))
    draw.ellipse([cx - key_r, cy - r * 0.22 - key_r, cx + key_r, cy - r * 0.22 + key_r], fill=ACCENT)
    draw.line([cx, cy - r * 0.08, cx, cy + r * 0.24], fill=ACCENT, width=max(7, int(r * 0.12)))


def background(draw):
    draw.rectangle([0, 0, W, H], fill=BG)
    for x in range(0, W + 1, 72):
        draw.line([x, 0, x, H], fill=(15, 18, 16), width=1)
    for y in range(0, H + 1, 72):
        draw.line([0, y, W, y], fill=(15, 18, 16), width=1)
    draw.rounded_rectangle([54, 46, W - 54, H - 46], radius=28, outline=LINE, width=2)


def intro_frame(i, total):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    background(d)
    t = i / max(1, total - 1)
    a = ease(t * 1.7)
    logo(d, W // 2, 245, int(72 + 28 * a), -38 + 74 * ease(t))
    if t > 0.22:
        centered(d, 405, "Ajo Lock", font(64), INK)
    if t > 0.42:
        centered(d, 492, "The pot pays the right person.", font(31, False), MUTED)
    if t > 0.62:
        centered(d, 548, "Every round.", font(31), ACCENT)
    return img


def outro_frame(i, total):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    background(d)
    t = i / max(1, total - 1)
    logo(d, W // 2, 205, 82, 36 - 36 * ease(t))
    centered(d, 330, "The organizer holds nothing.", font(48), INK)
    centered(d, 410, "Live app  ajo-lock.vercel.app", font(27, False), MUTED)
    centered(d, 456, "Live realm and proof are linked in the app.", font(27, False), MUTED)
    centered(d, 532, "Testnet only. No real money held.", font(23), ACCENT)
    return img


frame_no = 0
for maker, seconds in [(intro_frame, 4), (outro_frame, 5)]:
    count = seconds * FPS
    for i in range(count):
        maker(i, count).save(os.path.join(FRAMES, f"{frame_no:05d}.png"))
        frame_no += 1

# Subtitles are timed to the recorded walkthrough after the 4 second intro.
subs = [
    (0.4, 3.8, "One person should not hold everybody else's ajo money."),
    (4.2, 9.8, "This is the live circle. Seat 1 is next, and missed payments are public."),
    (10.2, 14.2, "Judges need no wallet. Attack it first, then check the chain."),
    (14.4, 19.8, "This lab is a labelled local copy of the realm rules."),
    (20.2, 25.8, "Release early. Refused. The pot is not full."),
    (26.0, 31.8, "Reorder the seats or pay someone else. Both refused."),
    (32.0, 39.8, "Now each member pays 100 ugnot into the pot."),
    (40.0, 45.8, "Release pays seat 0 only. A second release is refused."),
    (46.0, 51.8, "Back on chain, round 2 is open and seats 1 and 2 have missed so far."),
    (52.0, 57.8, "Every refusal and payout links to a real Onyx transaction."),
    (58.0, 61.8, "Testnet only. The organizer holds nothing."),
    (62.2, 66.6, "Ajo Lock. The pot pays the right person, every round."),
]


def ass_time(seconds):
    minutes = int(seconds // 60)
    sec = seconds - minutes * 60
    return f"0:{minutes:02d}:{sec:05.2f}"


ass_path = os.path.join(RAW, "subtitles.ass")
with open(ass_path, "w", encoding="utf-8") as f:
    f.write("[Script Info]\nTitle: Ajo Lock walkthrough\nScriptType: v4.00+\nPlayResX: 1280\nPlayResY: 720\n\n")
    f.write("[V4+ Styles]\n")
    f.write("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n")
    f.write("Style: Default,DejaVu Sans,30,&H00F2F5EF,&H00B8F34D,&H00090B0A,&HCC090B0A,-1,0,0,0,100,100,0,0,3,2,0,2,70,70,34,1\n\n")
    f.write("[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    for start, end, text in subs:
        f.write(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Default,,0,0,0,,{text}\n")

# Clean ambient pulse. No voice, no copied track.
duration = 67
sr = 44100
music_path = os.path.join(RAW, "music.wav")
chords = [(146.83, 220.0, 293.66), (130.81, 196.0, 261.63), (174.61, 261.63, 349.23), (164.81, 246.94, 329.63)]
with wave.open(music_path, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    frames = []
    for n in range(duration * sr):
        t = n / sr
        chord = chords[int(t // 4) % len(chords)]
        fade = min(1, t / 2.5, max(0, (duration - t) / 3.5))
        pad = sum(math.sin(2 * math.pi * f * t) for f in chord) / len(chord)
        pulse_phase = t % 1.0
        pulse = math.sin(2 * math.pi * 73.42 * t) * math.exp(-pulse_phase * 7) * 0.55
        shimmer = math.sin(2 * math.pi * 587.33 * t) * 0.035 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.25 * t))
        left = int(6200 * fade * (0.72 * pad + pulse + shimmer))
        right = int(6200 * fade * (0.72 * pad + pulse * 0.92 + shimmer * 0.8))
        frames.append(struct.pack("<hh", max(-32767, min(32767, left)), max(-32767, min(32767, right))))
    wf.writeframes(b"".join(frames))

final = os.path.join(OUT, "ajo-lock-redesign-walkthrough.mp4")
walk = os.path.join(RAW, "walkthrough.webm")
# Bookend frames are one sequence: first 120 intro, last 150 outro.
filter_complex = (
    "[0:v]trim=start_frame=0:end_frame=120,setpts=PTS-STARTPTS,fps=30,scale=1280:720,format=yuv420p[intro];"
    "[1:v]trim=duration=58,setpts=PTS-STARTPTS,fps=30,scale=1280:720,format=yuv420p[walk];"
    "[0:v]trim=start_frame=120:end_frame=270,setpts=PTS-STARTPTS,fps=30,scale=1280:720,format=yuv420p[outro];"
    "[intro][walk][outro]concat=n=3:v=1:a=0,ass='" + ass_path.replace("'", "\\'") + "'[v]"
)
cmd = [
    "ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "%05d.png"),
    "-i", walk, "-i", music_path,
    "-filter_complex", filter_complex,
    "-map", "[v]", "-map", "2:a",
    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "160k", "-t", str(duration), "-movflags", "+faststart",
    final,
]
subprocess.run(cmd, check=True)
print(final)
