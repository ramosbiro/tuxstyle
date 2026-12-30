#!/usr/bin/env python3
"""The moving pictures of the README and of the page, made of docs/reel.js. Needs Chrome and ffmpeg.
   tools/promo.py show|effects|icons [--at 1,2.5] [--fps 16] [--scale 1] OUT.webp  (with --at: OUT is a folder, for stills)"""
import argparse
import http.server
import os
import shutil
import subprocess
import tempfile
import threading
import urllib.parse

HOME = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
p = argparse.ArgumentParser()
p.add_argument("what")
p.add_argument("out")
p.add_argument("--at", default="")
p.add_argument("--fps", type=int, default=16)
p.add_argument("--scale", type=float, default=1)
p.add_argument("--quality", type=int, default=62)
p.add_argument("--more", default="{}")
p.add_argument("--names", default="Fire,Portal,Shatter,Hexagons,Burn,Hologram,Glitch,Code rain,Pixels,Dust,Melt,Old TV,Ice,Lightning,Black hole,Ink,Confetti,Bubbles,Smoke,Ripple,Flipping tiles,Blinds,Heart,Warp speed")
a = p.parse_args()
folder, done, wrong = tempfile.mkdtemp(), threading.Event(), []


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=os.path.join(HOME, "docs"))

    def translate_path(self, path):
        return os.path.join(HOME, "tools", "promo.html") if path.startswith("/promo.html") else super().translate_path(path)

    def do_POST(self):
        body, name = self.rfile.read(int(self.headers["Content-Length"])), self.path
        self.send_response(204)
        self.end_headers()
        if name.startswith("/f/"):
            with open(os.path.join(folder, os.path.basename(name)), "wb") as file:
                file.write(body)
        else:
            if name == "/fail":
                wrong.append(body.decode())
            done.set()

    def log_message(self, *_args): pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
profile = tempfile.mkdtemp(dir=os.path.expanduser("~/.cache"))
chrome = subprocess.Popen(["google-chrome", "--headless=new", "--enable-logging=stderr", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", f"--user-data-dir={profile}", "--remote-debugging-port=0",
                           f"http://127.0.0.1:{server.server_port}/promo.html?what={a.what}&fps={a.fps}&at={a.at}&k={a.scale}&names={urllib.parse.quote(a.names)}&more={urllib.parse.quote(a.more)}"], stderr=subprocess.DEVNULL)
ok = done.wait(1500)
chrome.terminate()
shutil.rmtree(profile, ignore_errors=True)
if wrong or not ok:
    raise SystemExit(wrong or "nothing came")
if a.at:
    os.makedirs(a.out, exist_ok=True)
    for one in os.listdir(folder):
        shutil.copy(os.path.join(folder, one), a.out)
else:
    frames = ["-framerate", str(a.fps), "-i", os.path.join(folder, "%05d.png")]
    how = ["-c:v", "libwebp_anim", "-loop", "0", "-quality", str(a.quality), "-compression_level", "6"] if a.out.endswith(".webp") else ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *frames, *how, a.out], check=True)
shutil.rmtree(folder)
