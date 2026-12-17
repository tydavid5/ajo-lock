#!/usr/bin/env python3
"""Motion pitch for Ajo Lock. No AI voice, synthesized clean tone track."""
import math, os, subprocess, wave, struct
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
OUT = os.path.expanduser("~/workspace/ajo-lock/demo-video")
os.makedirs(OUT, exist_ok=True)
FRAMES = os.path.join(OUT, "frames")
os.makedirs(FRAMES, exist_ok=True)

BG = (7, 19, 13); PANEL = (13, 32, 22); LINE = (30, 58, 42)
INK = (238, 247, 240); MUTED = (167, 196, 176); ACCENT = (53, 208, 127)
GOLD = (242, 193, 78); RED = (255, 122, 107)

def font(size, bold=True):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def ease(t):
    return 1 - (1 - t) ** 3

def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= maxw:
            cur = trial
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_block(d, x, y, text, f, color, maxw, lh=None, alpha=1.0):
    lh = lh or int(f.size * 1.25)
    c = tuple(int(BG[i] + (color[i] - BG[i]) * alpha) for i in range(3))
    for line in wrap(d, text, f, maxw):
        d.text((x, y), line, font=f, fill=c)
        y += lh
    return y

def ring(d, cx, cy, r, angle, color=ACCENT, width=10):
    d.arc([cx-r, cy-r, cx+r, cy+r], start=angle, end=angle+300, fill=color, width=width)
    d.ellipse([cx-16, cy-16, cx+16, cy+16], fill=GOLD)

SCENES = [
    ("problem", 4.0),
    ("freeze", 4.0),
    ("release", 4.5),
    ("cheat", 5.0),
    ("pay", 4.5),
    ("proof", 4.0),
    ("end", 3.5),
]

def draw_scene(name, t, frame_no):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    a = ease(min(1, t * 2.2))
    ring(d, 1130, 120, 52, frame_no * 3)
    d.text((70, 56), "AJO LOCK", font=font(26), fill=GOLD)
    if name == "problem":
        y = text_block(d, 70, 150, "One person holding the ajo pot can delay, divert, or rewrite who gets paid next.", font(52), INK, 980, alpha=a)
        text_block(d, 70, y + 24, "In a rotating savings circle, one person holds everyone's money. Delay, diversion, and a quietly changed payout order are all one decision away.", font(30, False), MUTED, 900, alpha=a)
    elif name == "freeze":
        y = text_block(d, 70, 140, "So the order freezes at start.", font(58), INK, 980, alpha=a)
        names = ["Seat 0  Ada", "Seat 1  Bola", "Seat 2  Chidi"]
        for i, n in enumerate(names):
            yy = y + 36 + i * 86
            slide = int((1 - ease(min(1, max(0, t * 2 - i * 0.25)))) * 120)
            d.rounded_rectangle([70 + slide, yy, 760 + slide, yy + 66], 16, fill=PANEL, outline=GOLD if i == 0 else LINE, width=3)
            d.text((100 + slide, yy + 16), n, font=font(30), fill=INK)
        text_block(d, 820, y + 60, "No reorder function exists.", font(30), ACCENT, 360, alpha=a)
    elif name == "pay":
        y = text_block(d, 70, 140, "Every member pays the realm.", font(58), INK, 980, alpha=a)
        paid = min(3, int(t * 3.2) + (1 if t > 0.15 else 0))
        names = ["Ada", "Bola", "Chidi"]
        for i, n in enumerate(names):
            x = 70 + i * 380
            d.rounded_rectangle([x, y + 50, x + 340, y + 220], 18, fill=PANEL, outline=ACCENT if i < paid else LINE, width=3)
            d.text((x + 28, y + 80), n, font=font(34), fill=INK)
            d.text((x + 28, y + 140), "paid 100 ugnot" if i < paid else "missed so far", font=font(26), fill=ACCENT if i < paid else RED)
        text_block(d, 70, y + 270, f"Pot held: {paid * 100} of 300 ugnot. Missed payments are public.", font(32), GOLD, 1000, alpha=a)
    elif name == "cheat":
        y = text_block(d, 70, 130, "Try to cheat it.", font(58), INK, 980, alpha=a)
        cheats = [
            "Release early  ->  refused, pot is not full",
            "Reorder seats  ->  refused, order is frozen",
            "Pay someone else  ->  refused, no recipient parameter",
            "Release twice  ->  refused, turn already advanced",
        ]
        for i, c in enumerate(cheats):
            if t * 4.4 > i + 0.4:
                yy = y + 40 + i * 78
                d.rounded_rectangle([70, yy, 1130, yy + 60], 14, fill=(40, 18, 14), outline=RED, width=2)
                d.text((100, yy + 14), c, font=font(28), fill=INK)
    elif name == "release":
        y = text_block(d, 70, 150, "The pot pays one person only.", font(58), INK, 980, alpha=a)
        grow = ease(min(1, t * 1.6))
        d.rounded_rectangle([70, y + 60, 70 + int(1000 * grow), y + 150], 18, fill=ACCENT)
        d.text((100, y + 82), "300 ugnot to Ada, seat 0", font=font(36), fill=(4, 21, 11))
        text_block(d, 70, y + 200, "Anyone can trigger Release. Nobody can change where it goes. Next round, Bola. Then Chidi.", font(30, False), MUTED, 940, alpha=a)
    elif name == "proof":
        y = text_block(d, 70, 140, "Proof, not promises.", font(58), INK, 980, alpha=a)
        lines = [
            "Realm tests: full rotation in frozen order",
            "Cheat refusals tested, refund after deadline tested",
            "Live circle state readable with no wallet",
            "Retention: one real ajo group trial, usage reported at month 3 and 6",
        ]
        for i, line in enumerate(lines):
            d.text((70, y + 44 + i * 62), "-  " + line, font=font(30, False), fill=MUTED)
    elif name == "end":
        ring(d, 640, 260, 110, frame_no * 4, width=16)
        y = text_block(d, 240, 430, "Ajo Lock", font(76), INK, 800, alpha=a)
        text_block(d, 240, y + 10, "The organizer holds nothing.", font(34, False), ACCENT, 800, alpha=a)
    return img

frame_no = 0
for name, dur in SCENES:
    n = int(dur * FPS)
    for i in range(n):
        img = draw_scene(name, i / n, frame_no)
        img.save(os.path.join(FRAMES, f"{frame_no:05d}.png"))
        frame_no += 1

total = frame_no / FPS
# Clean synthesized tone track: soft pulse chords, no voice.
sr = 44100
samples = []
chords = [(220, 277, 330), (196, 247, 294), (175, 220, 262), (196, 247, 330)]
for i in range(int(total * sr)):
    t = i / sr
    chord = chords[int(t // 4) % len(chords)]
    env = 0.5 + 0.5 * math.sin(2 * math.pi * 0.5 * t)
    v = sum(math.sin(2 * math.pi * f * t) for f in chord) / len(chord)
    samples.append(int(9000 * env * v))
with wave.open(os.path.join(OUT, "tone.wav"), "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(b"".join(struct.pack("<h", s) for s in samples))

subprocess.run([
    "ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "%05d.png"),
    "-i", os.path.join(OUT, "tone.wav"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
    os.path.join(OUT, "ajo-lock-demo.mp4"),
], check=True, capture_output=True)
print("video seconds", round(total, 1), "frames", frame_no)
