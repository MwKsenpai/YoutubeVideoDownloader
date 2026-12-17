import hashlib
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
REQ = ROOT / "requirements.txt"
ENV = Path(os.environ["LOCALAPPDATA"]) / "YTCD" / f"py{sys.version_info.major}{sys.version_info.minor}"
PY = ENV / "Scripts/python.exe"
HIDDEN = dict(creationflags=subprocess.CREATE_NO_WINDOW, encoding="utf-8", errors="replace",
              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)


def run(args):
    result = subprocess.run(args, **HIDDEN)
    if result.returncode:
        raise RuntimeError(result.stdout[-1500:] or f"Hibakód: {result.returncode}")


def binaries():
    packages = ENV / "Lib/site-packages"
    return [next(packages.rglob(name), None) for name in ("ffmpeg.exe", "ffprobe.exe", "node.exe")]


def setup(report, update=False):
    marker = ENV / "ready"
    key = hashlib.sha256(REQ.read_bytes() + sys.executable.encode()).hexdigest()
    if not update and PY.exists() and marker.exists() and marker.read_text() == key and all(binaries()):
        try:
            run([PY, "-m", "yt_dlp", "--version"])
            return
        except RuntimeError:
            pass
    report("Környezet előkészítése…")
    marker.unlink(missing_ok=True)
    python = Path(sys.executable).with_name("python.exe")
    run([python, "-m", "venv", ENV])
    report("Függőségek letöltése és telepítése…")
    run([PY, "-m", "pip", "install", "--disable-pip-version-check", "--upgrade",
         "--no-input", "-r", REQ])
    if not all(binaries()):
        raise RuntimeError("Hiányzik az FFmpeg, az FFprobe vagy a Node.js.")
    run([PY, "-m", "yt_dlp", "--version"])
    marker.write_text(key)


def valid_url(url):
    try:
        parts = urlsplit(url)
        host = parts.hostname or ""
        return parts.scheme in ("https", "http") and (
            host in ("youtube.com", "youtu.be", "youtube-nocookie.com")
            or host.endswith((".youtube.com", ".youtube-nocookie.com")))
    except ValueError:
        return False


def download(url, folder, kind, report):
    ffmpeg, _, node = binaries()
    args = [PY, "-X", "utf8", "-m", "yt_dlp", "--ignore-config", "--no-playlist",
            "--no-overwrites", "--windows-filenames", "--newline", "--no-colors",
            "--ffmpeg-location", ffmpeg.parent, "--js-runtimes", f"node:{node}",
            "-P", folder, "-o", "%(title).140B [%(id)s].%(ext)s",
            "--progress-template", "download:PROGRESS %(progress._percent_str)s",
            "--print", "after_move:FILE %(filepath)s"]
    if kind == "MP3":
        args += ["-f", "ba/b", "-x", "--audio-format", "mp3", "--audio-quality", "0"]
    else:
        args += ["-f", "bv[ext=mp4]+ba[ext=m4a]/b[ext=mp4]", "--merge-output-format", "mp4"]
    report("Videó adatainak lekérése…")
    log, output = [], None
    with subprocess.Popen(args + ["--", url], **HIDDEN) as proc:
        for line in proc.stdout:
            line = line.strip()
            if line.startswith("PROGRESS "):
                try:
                    percent = float(line.split()[-1].rstrip("%"))
                    report("Feldolgozás…" if percent >= 100 else f"Letöltés · {percent:.1f}%", percent)
                except ValueError:
                    report("Letöltés…")
            elif line.startswith("FILE "):
                output = Path(line[5:])
            else:
                log = (log + [line])[-6:]
    if proc.returncode or not output or not output.is_file() or output.suffix.lower() != "." + kind.lower():
        raise RuntimeError("\n".join(log)[-1200:] or "Nem található a kész fájl.")
    return output


def main():
    win = tk.Tk()
    win.title("YTCD")
    win.resizable(False, False)
    win.iconbitmap(str(ROOT / "ikon.ico"))
    bg = tk.PhotoImage(file=ROOT / "hatter.png")
    logo = tk.PhotoImage(file=ROOT / "kep.png").subsample(12, 12)

    win.geometry("400x600")
    tk.Label(win, image=bg).place(x=0, y=0, relwidth=1, relheight=1)
    tk.Label(win, image=logo).place(x=105, y=15)
    tk.Label(win, text="Add meg a videó url-jét!", bg="black", fg="white",
             font="Arial 13").place(x=90, y=170)
    link = tk.Entry(win, width=40)
    link.place(x=90, y=200)
    kind = tk.StringVar(value="")
    buttons = {}

    def select(fmt):
        kind.set(fmt)
        for name, button in buttons.items():
            button.configure(bg="red" if name == fmt else "white",
                             fg="white" if name == fmt else "black")

    for fmt, y in (("MP3", 269), ("MP4", 300)):
        buttons[fmt] = tk.Button(win, text=fmt, bg="white", font="Arial 10",
                                 command=lambda name=fmt: select(name))
        buttons[fmt].place(x=105, y=y)

    folder = Path.home() / "Downloads"
    if not folder.is_dir():
        folder = Path.home()

    def choose():
        nonlocal folder
        selected = filedialog.askdirectory(initialdir=folder, mustexist=True)
        if selected:
            folder = Path(selected)

    tk.Button(win, text="könyvtár", command=choose, font="Arial 20",
              bg="red", fg="white").place(x=160, y=270)
    events = queue.Queue()

    def report(msg, percent=0):
        events.put(("status", msg, percent))

    def worker(job):
        try:
            result = job()
            events.put(("done", f"Elmentve ide: {result}" if result else "", 100 if result else 0))
        except Exception as exc:
            events.put(("error", str(exc), 0))

    def launch(job):
        start.configure(state="disabled")
        refresh.configure(state="disabled")

        threading.Thread(target=worker, args=(job,), daemon=True).start()

    def begin():
        url, dest, fmt = link.get().strip(), folder, kind.get()
        if not valid_url(url):
            messagebox.showwarning("YTCD", "Adj meg egy érvényes YouTube-linket!")
            return
        if not fmt:
            messagebox.showwarning("YTCD", "Válassz MP3 vagy MP4 formátumot!")
            return
        if not dest.is_dir():
            messagebox.showwarning("YTCD", "Válassz létező mentési mappát!")
            return
        def job():
            setup(report)
            return download(url, dest, fmt, report)
        launch(job)

    start = tk.Button(win, text="Letöltés", command=begin, bg="red", fg="white",
                      font="Arial 40", activebackground="red", activeforeground="white")
    start.place(x=90, y=380)
    status = tk.Label(win, bg="black", fg="white", font="Arial 10 bold",
                      wraplength=390, anchor="w", justify="left")
    bar = ttk.Progressbar(win, length=380)
    bar.place(x=10, y=530)

    def update_tools(event=None):
        if start["state"] == "normal":
            launch(lambda: setup(report, True))

    refresh = tk.Button(win, text="Függőségek frissítése", command=update_tools,
                        bg="red", fg="white", activebackground="red",
                        activeforeground="white", font="Arial 10")
    refresh.place(x=200, y=561, anchor="n")
    win.bind("<Control-r>", update_tools)

    def poll():
        while not events.empty():
            event, msg, value = events.get()
            bar["value"] = value
            status.configure(text=msg if event != "error" else "Hiba történt. Próbáld újra!")
            if msg:
                status.place(x=0, y=220, width=400, height=48)
            else:
                status.place_forget()
            if event != "status":
                start.configure(state="normal")
                refresh.configure(state="normal")

            if event == "error":
                messagebox.showerror("YTCD", msg)
        win.after(100, poll)

    launch(lambda: setup(report))
    poll()
    win.mainloop()


if __name__ == "__main__":
    if "--setup" in sys.argv:
        setup(print)
    else:
        main()



