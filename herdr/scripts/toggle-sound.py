#!/usr/bin/env python3
"""Toggle herdr's [ui.sound] enabled flag, reload config, and show a toast."""
import os, re, subprocess, datetime

HERDR = os.path.expanduser("~/.local/bin/herdr")
LOG = os.path.expanduser("~/.config/herdr/toggle-sound.log")

def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{datetime.datetime.now():%F %T} {msg}\n")

log("invoked")

CFG = os.path.expanduser("~/.config/herdr/config.toml")

with open(CFG) as f:
    text = f.read()

sec = re.search(r"(?m)^\[ui\.sound\]\s*$", text)
if not sec:
    # No section yet: sound is on by default, so turning it off.
    new_state = False
    text = text.rstrip("\n") + "\n\n[ui.sound]\nenabled = false\n"
else:
    # Section body runs until the next table header.
    start = sec.end()
    nxt = re.search(r"(?m)^\[", text[start:])
    end = start + nxt.start() if nxt else len(text)
    body = text[start:end]
    m = re.search(r"(?m)^enabled\s*=\s*(true|false)\s*$", body)
    current = (m.group(1) == "true") if m else True
    new_state = not current
    line = f"enabled = {'true' if new_state else 'false'}"
    body = body[:m.start()] + line + body[m.end():] if m else "\n" + line + body
    text = text[:start] + body + text[end:]

# Write in place (keeps the dotfiles symlink intact).
with open(CFG, "w") as f:
    f.write(text)

r = subprocess.run([HERDR, "server", "reload-config"], capture_output=True, text=True)
log(f"set enabled={new_state}; reload rc={r.returncode} {r.stdout.strip()} {r.stderr.strip()}")
r = subprocess.run([HERDR, "notification", "show",
                "Sounds on" if new_state else "Sounds off",
                "--sound", "done" if new_state else "none"], capture_output=True, text=True)
log(f"notify rc={r.returncode} {r.stderr.strip()}")
