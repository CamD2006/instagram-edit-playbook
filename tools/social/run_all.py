"""run_all.py : onepass analysis (+ contact sheet) for every clip not yet done; X first. Safe to run several."""
import os, sys, glob, subprocess
import _paths  # noqa: F401
import config
D = config.SOCIAL_DIR
T = os.path.dirname(os.path.abspath(__file__))
def done(b): return os.path.exists(f"{D}/analysis/{b}.json") and os.path.exists(f"{D}/sheets/{b}.jpg")
while True:
    clips = sorted(glob.glob(f"{D}/x_*.mp4")) + sorted(glob.glob(f"{D}/ig_*.mp4")) + sorted(glob.glob(f"{D}/tt_*.mp4"))
    did = False
    for c in clips:
        b = os.path.basename(c)[:-4]
        if done(b): continue
        try: fd = os.open(f"{D}/.lock_{b}", os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.close(fd)
        except FileExistsError: continue
        try:
            if not os.path.exists(f"{D}/analysis/{b}.json"):
                subprocess.run([sys.executable, f"{T}/onepass.py", c, f"{D}/analysis"], capture_output=True)
            if not os.path.exists(f"{D}/sheets/{b}.jpg"):
                subprocess.run([sys.executable, f"{T}/sheet.py", c, f"{D}/sheets/{b}.jpg"], capture_output=True)
            if not os.path.exists(f"{D}/analysis/{b}.json"):
                open(f"{D}/analysis/{b}.json", "w").write('{"file": "%s.mp4", "error": "analysis failed"}' % b)
        finally:
            try: os.remove(f"{D}/.lock_{b}")
            except FileNotFoundError: pass
        did = True
        break
    if not did: break
print("worker done")
