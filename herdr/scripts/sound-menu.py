#!/usr/bin/env python3
"""Popup menu to turn herdr notification sounds on or off.

Shows the current state; press 1 (on) or 2 (off), or arrows/j/k + Enter.
q / Esc closes without changing anything. Writes [ui.sound].enabled in
config.toml and reloads the running server.
"""
import os, re, subprocess, sys, termios, tty

CFG = os.path.expanduser("~/.config/herdr/config.toml")
HERDR = os.path.expanduser("~/.local/bin/herdr")
SECTION = re.compile(r"(?m)^\[ui\.sound\]\s*$")
ENABLED = re.compile(r"(?m)^enabled\s*=\s*(true|false)\s*$")


def section_bounds(text):
    sec = SECTION.search(text)
    if not sec:
        return None
    nxt = re.search(r"(?m)^\[", text[sec.end():])
    return sec.end(), sec.end() + nxt.start() if nxt else len(text)


def current_state(text):
    b = section_bounds(text)
    m = ENABLED.search(text[b[0]:b[1]]) if b else None
    return m.group(1) == "true" if m else True  # herdr default: on


def set_state(on):
    with open(CFG) as f:
        text = f.read()
    line = f"enabled = {'true' if on else 'false'}"
    b = section_bounds(text)
    if not b:
        text = text.rstrip("\n") + f"\n\n[ui.sound]\n{line}\n"
    else:
        start, end = b
        body = text[start:end]
        m = ENABLED.search(body)
        body = body[:m.start()] + line + body[m.end():] if m else "\n" + line + body
        text = text[:start] + body + text[end:]
    if not text.endswith("\n"):
        text += "\n"
    with open(CFG, "w") as f:  # in place, keeps the dotfiles symlink
        f.write(text)
    subprocess.run([HERDR, "server", "reload-config"], capture_output=True)


def getkey():
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = os.read(fd, 3).decode(errors="ignore")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ch


def main():
    with open(CFG) as f:
        on = current_state(f.read())
    options = [("Sounds on", True), ("Sounds off", False)]
    sel = 0 if on else 1
    while True:
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.write(f"  Notification sounds: {'ON' if on else 'OFF'}\r\n\r\n")
        for i, (label, _) in enumerate(options):
            mark = "›" if i == sel else " "
            style = "\033[7m" if i == sel else ""
            sys.stdout.write(f"  {mark} {style}{i + 1}. {label}\033[0m\r\n")
        sys.stdout.write("\r\n  \033[2m1/2 or ↑↓ + enter · q to close\033[0m")
        sys.stdout.flush()
        k = getkey()
        if k in ("q", "\x1b", "\x03"):
            return
        if k in ("\x1b[A", "k"):
            sel = 0
        elif k in ("\x1b[B", "j"):
            sel = 1
        elif k in ("1", "2"):
            set_state(options[int(k) - 1][1])
            return
        elif k in ("\r", "\n"):
            set_state(options[sel][1])
            return


if __name__ == "__main__":
    main()
