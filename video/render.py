#!/usr/bin/env python3
"""ShipCheck demo video: VO scenes + live-style terminal reveal + word subtitles."""
import json, math, subprocess, pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).parent
W, H, FPS = 1280, 720, 12
BG = (5, 8, 12); ACC = (0, 255, 170); RED = (255, 70, 90); YEL = (255, 220, 0)
WHITE = (245, 248, 250); MUT = (150, 165, 180); CARD = (13, 20, 28)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FMB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
def font(p, s): return ImageFont.truetype(p, s)

SCENES = [
 dict(kicker="SHIPCHECK", title="LOSE BEFORE\nJUDGING\nSTARTS?", color=RED,
      term=["$ submit entry", "", "judge opens repo...", "  leaked API key  ✗", "  no demo link    ✗", "", "entry dead on arrival"]),
 dict(kicker="THE PROBLEM", title="NOT CODE.\nPACKAGING.", color=YEL,
      term=["why entries lose:", "", "  README, no run steps", "  no tests", "  secret in public repo", "  deadline not counted"]),
 dict(kicker="THE AGENT", title="MODEL CALLS.\nPYTHON SCORES.", color=ACC,
      term=["openminion==0.1.25", "", "forced_tools = [", '  "audit_submission",', '  "deadline_status"]', "", "score: deterministic Python", "model: narrates only"]),
 dict(kicker="LIVE DEMO 1/2 · tools-only audit", title="NO-GO\n15/100", color=RED,
      term=["$ python app.py ./sample-broken-repo", "", "Verdict: NO-GO  Score: 15/100", "[PASS] README exists", "[FAIL] explains what it is", "[FAIL] run instructions", "[FAIL] demo link / video", "[FAIL] tests present", "[FAIL] No leaked secrets", "  -> hardcoded credential in main.py", "[FAIL] .gitignore present", "[FAIL] manifest present"]),
 dict(kicker="LIVE DEMO 2/2 · tools-only audit", title="GO\n100/100", color=ACC,
      term=["$ python app.py .", "", "Verdict: GO  Score: 100/100", "[PASS] README exists", "[PASS] explains what it is", "[PASS] run instructions", "[PASS] demo link / video", "[PASS] tests present", "[PASS] No leaked secrets", "[PASS] .gitignore present", "[PASS] manifest present", "", "Cortensor #5: CRITICAL, ~25h left"]),
 dict(kicker="REAL MODEL RUN · 18 DEC 2026", title="MODEL EMITTED\nTHE TOOL CALL", color=ACC,
      term=["provider: ollama (local shim)", "model: qwen2.5:0.5b", "  Qwen2.5-0.5B Q4_K_M GGUF", "", '{"tool_calls":[{"name":', '  "audit_submission",', '  "arguments":{"repo_path":', '    "./cortensor-shipcheck"}}]}', "", "no API key · zero capital"]),
 dict(kicker="HONEST LIMIT", title="TINY MODEL,\nLABELED.", color=YEL,
      term=["closure judgment unavailable", "turn marked: unverified", "", "deterministic verdict:", "  GO 100/100 vs NO-GO 15/100", "", "pytest: 4/4 passed", "bigger model closes cleanly"]),
 dict(kicker="SHIPCHECK · CORTENSOR HACKATHON #5", title="WILL YOURS\nSURVIVE\nJUDGING?", color=ACC,
      term=["audit before you submit", "", "github.com/sayfmuhammad863/", "  cortensor-shipcheck", "", "GO / NO-GO + score /100", "+ the single top fix"]),
]
VO = json.load(open("/tmp/scenes.json"))

def dur(i):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "format=duration","-of","csv=p=0",str(ROOT/f"vo{i}.mp3")]))

def ease(t): return 1-(1-t)**3

def draw_scene(idx, t, total):
    sc = SCENES[idx]; p = t/total
    img = Image.new("RGB",(W,H),BG); d = ImageDraw.Draw(img,"RGBA")
    # moving glow grid
    off = int((t*18) % 64)
    for x in range(-64+off, W, 64): d.line([(x,0),(x,H)], fill=(18,30,40), width=1)
    for y in range(0, H, 64): d.line([(0,y),(W,y)], fill=(14,24,32), width=1)
    zoom = 1 + 0.05*ease(min(p*1.4,1))
    # kicker pill
    d.rounded_rectangle([56,44,56+22+len(sc["kicker"])*13,86],21,outline=sc["color"],width=2)
    d.text((78,54), sc["kicker"], font=font(FB,20), fill=sc["color"])
    # giant title, slides in + slight zoom via font size
    slide = int((1-ease(min(t*2.2,1)))*-70)
    ts = int(76*zoom)
    while ts > 30 and max(d.textlength(l, font=font(FB,ts)) for l in sc["title"].split("\n")) > 555:
        ts -= 4
    d.multiline_text((56+slide,120), sc["title"], font=font(FB,ts), fill=WHITE, spacing=6)
    # terminal card right
    x0,y0,x1,y1 = 640,120,1224,560
    d.rounded_rectangle([x0,y0,x1,y1],18,fill=CARD,outline=(40,60,75),width=2)
    for j,c in enumerate([RED,YEL,ACC]):
        d.ellipse([x0+22+j*30,y0+18,x0+38+j*30,y0+34],fill=c)
    d.text((x0+130,y0+16),"terminal — live audit",font=font(FR,17),fill=MUT)
    lines = sc["term"]
    shown = max(1, int(ease(min(p*1.25,1))*len(lines)+0.999))
    ty = y0+62
    for ln in lines[:shown]:
        col = WHITE
        if ln.startswith("[PASS]") or ln.startswith("Verdict: GO"): col=ACC
        if ln.startswith("[FAIL]") or "NO-GO" in ln or "✗" in ln: col=RED
        if ln.startswith("$"): col=YEL
        d.text((x0+26,ty), ln[:52], font=font(FMB if col!=WHITE else FM,19), fill=col)
        ty += 30
    if int(t*2)%2==0:
        d.rectangle([x0+26,ty+2,x0+40,ty+24],fill=ACC)
    # progress bar
    d.rectangle([0,H-6,W,H],fill=(25,35,45))
    d.rectangle([0,H-6,int(W*p),H],fill=sc["color"])
    # subtitle: current phrase, word highlight by proportional timing
    words = VO[idx].split()
    weights = [len(w)+2 for w in words]; tot=sum(weights)
    acc=0; cur=0
    for j,wgt in enumerate(weights):
        if p < (acc+wgt)/tot: cur=j; break
        acc+=wgt
    else: cur=len(words)-1
    # window of ~9 words around cur
    start=max(0,min(cur-4,len(words)-9)); chunk=words[start:start+9]
    f=font(FB,30)
    widths=[d.textlength(w+" ",font=f) for w in chunk]
    x=(W-sum(widths))/2; y=H-92
    d.rounded_rectangle([x-22,y-14,x+sum(widths)+14,y+52],14,fill=(0,0,0,190))
    for j,w in enumerate(chunk):
        col=YEL if start+j==cur else WHITE
        d.text((x,y),w,font=f,fill=col); x+=widths[j]
    return img

frames_dir = ROOT/"frames"; frames_dir.mkdir(exist_ok=True)
for old in frames_dir.glob("*.png"): old.unlink()
n=0; durations=[]
for i in range(len(SCENES)):
    total=dur(i)+0.35; durations.append(total)
    nf=int(total*FPS)
    for k in range(nf):
        draw_scene(i,k/FPS,total).save(frames_dir/f"f{n:05d}.png"); n+=1
    print(i, round(total,2), "frames", n)
print("total", sum(durations), "frames", n)
# concat VO with 0.35s pads
inputs=[]; filt=""
for i in range(len(SCENES)):
    inputs += ["-i", str(ROOT/f"vo{i}.mp3")]
    filt += f"[{i}:a]apad=pad_dur=0.35[a{i}];"
filt += "".join(f"[a{i}]" for i in range(len(SCENES))) + f"concat=n={len(SCENES)}:v=0:a=1[vo]"
subprocess.run(["ffmpeg","-y","-v","error",*inputs,"-filter_complex",filt,"-map","[vo]",
                str(ROOT/"vo-full.wav")],check=True)
subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i",str(frames_dir/"f%05d.png"),
                "-i",str(ROOT/"vo-full.wav"),"-c:v","libx264","-pix_fmt","yuv420p","-crf","20",
                "-c:a","aac","-b:a","160k","-shortest",str(ROOT/"shipcheck-demo.mp4")],check=True)
print("done", ROOT/"shipcheck-demo.mp4")
