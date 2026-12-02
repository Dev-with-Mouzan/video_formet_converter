"""
Al-Hadi Mobile - Simple desktop video converter (ffmpeg based)
- Change format (MP4, MKV, WebM, AVI, MOV, GIF)
- Reduce resolution (only reduces, never increases)
- Reduce file size (quality level)
- Extract audio from video (MP3, AAC/M4A, WAV, OGG)
"""
import os
import re
import sys
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_DIR = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
BASE_DIR = getattr(sys, "_MEIPASS", APP_DIR)

VIDEO_FORMATS = ["MP4", "MKV", "WebM", "AVI", "MOV", "GIF"]
AUDIO_FORMATS = ["MP3", "M4A (AAC)", "WAV", "OGG"]
RESOLUTIONS = ["Original (do not change)", "1080p", "720p", "480p", "360p", "240p", "144p"]
QUALITIES = {
    "High (good quality, less reduction)": 23,
    "Medium (balanced)": 28,
    "Low (small file)": 33,
    "Very Low (smallest file)": 38,
}
AUDIO_BITRATES = ["192k", "128k", "96k", "64k"]
SPEED_PRESETS = {
    "Fast (quick conversion)": "fast",
    "Medium (balanced)": "medium",
    "Slow (best quality)": "slow",
}
VIDEO_EXTS = (".mp4", ".mkv", ".webm", ".avi", ".mov", ".flv", ".wmv", ".m4v", ".mpg", ".mpeg", ".3gp", ".ts", ".gif")
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def find_ffmpeg():
    names = ["ffmpeg.exe", "ffmpeg"]
    for d in (os.path.join(BASE_DIR, "bin"), os.path.join(APP_DIR, "bin"), BASE_DIR, APP_DIR):
        for n in names:
            p = os.path.join(d, n)
            if os.path.isfile(p):
                return p
    return shutil.which("ffmpeg")


def build_command(ffmpeg, src, dst, fmt, is_audio, height, crf, abitrate, speed="fast"):
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-progress", "pipe:1", "-nostats", "-i", src]
    if is_audio:
        cmd += ["-vn"]
        if fmt == "MP3":
            cmd += ["-c:a", "libmp3lame", "-b:a", abitrate]
        elif fmt.startswith("M4A"):
            cmd += ["-c:a", "aac", "-b:a", abitrate]
        elif fmt == "OGG":
            cmd += ["-c:a", "libvorbis", "-b:a", abitrate]
        else:
            cmd += ["-c:a", "pcm_s16le"]
    else:
        vf = []
        if height:
            # Only reduce: if video is already smaller, keep it as is
            vf.append(f"scale=-2:'min(ih,{height})'")
        if fmt == "GIF":
            vf.append("fps=12")
            cmd += ["-vf", ",".join(vf), "-an"]
        else:
            if vf:
                cmd += ["-vf", ",".join(vf)]
            if fmt == "WebM":
                cmd += ["-c:v", "libvpx-vp9", "-crf", str(crf + 2), "-b:v", "0", "-row-mt", "1", "-deadline", "good", "-cpu-used", "4",
                        "-c:a", "libopus", "-b:a", abitrate]
            elif fmt == "AVI":
                q = max(2, min(31, int((crf - 15) * 0.6)))
                cmd += ["-c:v", "mpeg4", "-q:v", str(q), "-c:a", "libmp3lame", "-b:a", abitrate]
            else:  # MP4, MKV, MOV
                cmd += ["-c:v", "libx264", "-preset", speed, "-crf", str(crf), "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", abitrate]
                if fmt in ("MP4", "MOV"):
                    cmd += ["-movflags", "+faststart"]
    cmd.append(dst)
    return cmd


def ext_for(fmt):
    return {"M4A (AAC)": ".m4a"}.get(fmt, "." + fmt.lower())


def unique_path(path):
    base, ext = os.path.splitext(path)
    n, p = 1, path
    while os.path.exists(p):
        p = f"{base}_{n}{ext}"
        n += 1
    return p


def probe_duration(ffmpeg, src):
    try:
        r = subprocess.run([ffmpeg, "-hide_banner", "-i", src], capture_output=True, text=True,
                           creationflags=NO_WINDOW)
        m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.?\d*)", r.stderr)
        if m:
            h, mi, s = m.groups()
            return int(h) * 3600 + int(mi) * 60 + float(s)
    except Exception:
        pass
    return 0


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Al-Hadi Mobile")
        self.geometry("720x640")
        self.minsize(680, 600)
        self.configure(bg="#FFF8E1")
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self._apply_style()
        self.ffmpeg = find_ffmpeg()
        self.files = []
        self.proc = None
        self.cancel = False
        self.running = False
        self._build_ui()
        if not self.ffmpeg:
            messagebox.showerror("ffmpeg not found",
                                 "ffmpeg.exe not found. Please place it in the 'bin' folder or install ffmpeg.")

    def _apply_style(self):
        cream = "#FFF8E1"
        cream_dark = "#FFECB3"
        green = "#4CAF50"
        green_dark = "#388E3C"
        green_light = "#C8E6C9"
        text_dark = "#1B5E20"
        self.style.configure(".", background=cream, foreground=text_dark, font=("Segoe UI", 10))
        self.style.configure("TFrame", background=cream)
        self.style.configure("TLabel", background=cream, foreground=text_dark)
        self.style.configure("TLabelFrame", background=cream, foreground=text_dark)
        self.style.configure("TLabelFrame.Label", background=cream, foreground=text_dark)
        self.style.configure("TButton", background=green, foreground="white", borderwidth=0, focusthickness=0, padding=6)
        self.style.map("TButton", background=[("active", green_dark), ("disabled", "#CCCCCC")], foreground=[("disabled", "#888888")])
        self.style.configure("TEntry", fieldbackground="white", foreground=text_dark, bordercolor=green, lightcolor=green, darkcolor=green)
        self.style.configure("TCombobox", fieldbackground="white", background=green, foreground=text_dark, bordercolor=green, lightcolor=green, darkcolor=green)
        self.style.configure("TRadiobutton", background=cream, foreground=text_dark)
        self.style.configure("TCheckbutton", background=cream, foreground=text_dark)
        self.style.configure("TProgressbar", troughcolor=cream_dark, background=green, bordercolor=green, lightcolor=green, darkcolor=green)
        self.style.configure("TScrollbar", background=green_dark, troughcolor=cream, arrowcolor="white", bordercolor=green)

    def _build_ui(self):
        pad = {"padx": 10, "pady": 5}
        cream = "#FFF8E1"
        top = ttk.LabelFrame(self, text="1. Select files")
        top.pack(fill="both", expand=False, **pad)
        self.listbox = tk.Listbox(top, height=7, selectmode="extended", bg="white", fg="#1B5E20", selectbackground="#4CAF50", selectforeground="white", borderwidth=0, highlightthickness=0)
        self.listbox.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        sb = ttk.Scrollbar(top, command=self.listbox.yview)
        sb.pack(side="left", fill="y", pady=8)
        self.listbox.config(yscrollcommand=sb.set)
        btns = ttk.Frame(top)
        btns.pack(side="left", padx=8, pady=8)
        ttk.Button(btns, text="Add files...", command=self.add_files).pack(fill="x", pady=2)
        ttk.Button(btns, text="Remove selected", command=self.remove_selected).pack(fill="x", pady=2)
        ttk.Button(btns, text="Remove all", command=self.clear_files).pack(fill="x", pady=2)

        opt = ttk.LabelFrame(self, text="2. Settings")
        opt.pack(fill="x", **pad)
        opt.columnconfigure(1, weight=1)

        self.mode = tk.StringVar(value="video")
        mrow = ttk.Frame(opt)
        mrow.grid(row=0, column=0, columnspan=2, sticky="w", padx=8, pady=4)
        ttk.Radiobutton(mrow, text="Video → Video", variable=self.mode, value="video", command=self._mode_changed).pack(side="left", padx=(0, 15))
        ttk.Radiobutton(mrow, text="Video → Audio (audio only)", variable=self.mode, value="audio", command=self._mode_changed).pack(side="left")

        ttk.Label(opt, text="Output format:").grid(row=1, column=0, sticky="w", padx=8, pady=4)
        self.fmt = ttk.Combobox(opt, state="readonly", values=VIDEO_FORMATS)
        self.fmt.current(0)
        self.fmt.grid(row=1, column=1, sticky="ew", padx=8, pady=4)

        ttk.Label(opt, text="Resolution (to reduce):").grid(row=2, column=0, sticky="w", padx=8, pady=4)
        self.res = ttk.Combobox(opt, state="readonly", values=RESOLUTIONS)
        self.res.current(0)
        self.res.grid(row=2, column=1, sticky="ew", padx=8, pady=4)

        ttk.Label(opt, text="Quality / Size:").grid(row=3, column=0, sticky="w", padx=8, pady=4)
        self.qual = ttk.Combobox(opt, state="readonly", values=list(QUALITIES))
        self.qual.current(1)
        self.qual.grid(row=3, column=1, sticky="ew", padx=8, pady=4)

        ttk.Label(opt, text="Audio bitrate:").grid(row=4, column=0, sticky="w", padx=8, pady=4)
        self.abr = ttk.Combobox(opt, state="readonly", values=AUDIO_BITRATES)
        self.abr.current(1)
        self.abr.grid(row=4, column=1, sticky="ew", padx=8, pady=4)

        ttk.Label(opt, text="Conversion speed:").grid(row=5, column=0, sticky="w", padx=8, pady=4)
        self.speed = ttk.Combobox(opt, state="readonly", values=list(SPEED_PRESETS))
        self.speed.current(0)
        self.speed.grid(row=5, column=1, sticky="ew", padx=8, pady=4)

        self.note = ttk.Label(opt, foreground="#555",
                              text="Note: this software only reduces resolution/size, never increases.")
        self.note.grid(row=6, column=0, columnspan=2, sticky="w", padx=8, pady=(2, 8))

        out = ttk.LabelFrame(self, text="3. Save location")
        out.pack(fill="x", **pad)
        self.outdir = tk.StringVar(value="")
        self.same_dir = tk.BooleanVar(value=True)
        ttk.Checkbutton(out, text="Save in the same folder as the original file", variable=self.same_dir, command=self._dir_changed).grid(row=0, column=0, columnspan=2, sticky="w", padx=8, pady=4)
        self.dir_entry = ttk.Entry(out, textvariable=self.outdir, state="disabled")
        self.dir_entry.grid(row=1, column=0, sticky="ew", padx=(8, 4), pady=(0, 8))
        self.dir_btn = ttk.Button(out, text="Select folder...", command=self.pick_dir, state="disabled")
        self.dir_btn.grid(row=1, column=1, padx=(0, 8), pady=(0, 8))
        out.columnconfigure(0, weight=1)

        run = ttk.Frame(self)
        run.pack(fill="x", **pad)
        self.start_btn = ttk.Button(run, text="▶  Convert", command=self.start)
        self.start_btn.pack(side="left")
        self.cancel_btn = ttk.Button(run, text="Stop", command=self.stop, state="disabled")
        self.cancel_btn.pack(side="left", padx=8)

        self.bar = ttk.Progressbar(self, maximum=100)
        self.bar.pack(fill="x", padx=10, pady=(5, 0))
        self.status = tk.StringVar(value="Ready")
        ttk.Label(self, textvariable=self.status).pack(fill="x", padx=10, pady=4)
        self.log = tk.Text(self, height=6, state="disabled", wrap="word", bg="white", fg="#1B5E20", insertbackground="#1B5E20", borderwidth=0, highlightthickness=0)
        self.log.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # ---------- UI helpers ----------
    def _mode_changed(self):
        audio = self.mode.get() == "audio"
        self.fmt.config(values=AUDIO_FORMATS if audio else VIDEO_FORMATS)
        self.fmt.current(0)
        self.res.config(state="disabled" if audio else "readonly")
        self.qual.config(state="disabled" if audio else "readonly")
        self.speed.config(state="disabled" if audio else "readonly")

    def _dir_changed(self):
        st = "disabled" if self.same_dir.get() else "normal"
        self.dir_entry.config(state=st)
        self.dir_btn.config(state=st)

    def pick_dir(self):
        d = filedialog.askdirectory()
        if d:
            self.outdir.set(d)

    def add_files(self):
        paths = filedialog.askopenfilenames(
            title="Select video / audio files",
            filetypes=[("Media files", " ".join("*" + e for e in VIDEO_EXTS) + " *.mp3 *.wav *.m4a *.ogg *.aac *.flac"), ("All files", "*.*")])
        for p in paths:
            if p not in self.files:
                self.files.append(p)
                self.listbox.insert("end", p)

    def remove_selected(self):
        for i in reversed(self.listbox.curselection()):
            self.listbox.delete(i)
            del self.files[i]

    def clear_files(self):
        self.listbox.delete(0, "end")
        self.files.clear()

    def log_msg(self, text):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    # ---------- conversion ----------
    def start(self):
        if self.running:
            return
        if not self.ffmpeg:
            messagebox.showerror("Error", "ffmpeg is not available.")
            return
        if not self.files:
            messagebox.showinfo("Select file", "Add at least one file first.")
            return
        if not self.same_dir.get() and not self.outdir.get():
            messagebox.showinfo("Select folder", "Select the folder to save.")
            return
        is_audio = self.mode.get() == "audio"
        res = self.res.get()
        height = None if is_audio or res.startswith("Original") else int(res.replace("p", ""))
        job = dict(files=list(self.files), fmt=self.fmt.get(), is_audio=is_audio, height=height,
                   crf=QUALITIES[self.qual.get()], abr=self.abr.get(), speed=SPEED_PRESETS[self.speed.get()],
                   outdir=None if self.same_dir.get() else self.outdir.get())
        self.running, self.cancel = True, False
        self.start_btn.config(state="disabled")
        self.cancel_btn.config(state="normal")
        threading.Thread(target=self._worker, args=(job,), daemon=True).start()

    def stop(self):
        self.cancel = True
        if self.proc:
            try:
                self.proc.kill()
            except Exception:
                pass

    def ui(self, fn, *a):
        self.after(0, lambda: fn(*a))

    def _worker(self, job):
        total = len(job["files"])
        done = 0
        for idx, src in enumerate(job["files"], 1):
            if self.cancel:
                break
            name = os.path.basename(src)
            outdir = job["outdir"] or os.path.dirname(src)
            stem = os.path.splitext(name)[0]
            suffix = "_converted" if os.path.splitext(name)[1].lower() == ext_for(job["fmt"]) and not job["outdir"] else ""
            dst = unique_path(os.path.join(outdir, stem + suffix + ext_for(job["fmt"])))
            self.ui(self.status.set, f"[{idx}/{total}] {name} is converting...")
            self.ui(self.bar.config, {"value": 0})
            dur = probe_duration(self.ffmpeg, src)
            cmd = build_command(self.ffmpeg, src, dst, job["fmt"], job["is_audio"], job["height"], job["crf"], job["abr"], job.get("speed", "fast"))
            try:
                self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                             creationflags=NO_WINDOW)
                err_buf = []
                threading.Thread(target=lambda p=self.proc: err_buf.append(p.stderr.read()), daemon=True).start()
                for line in self.proc.stdout:
                    if line.startswith("out_time_us=") or line.startswith("out_time_ms="):
                        try:
                            t = int(line.split("=")[1]) / 1_000_000
                            if dur > 0:
                                pct = min(100, t / dur * 100)
                                self.ui(self.bar.config, {"value": pct})
                        except ValueError:
                            pass
                self.proc.wait()
                rc = self.proc.returncode
            except Exception as e:
                self.ui(self.log_msg, f"✗ {name}: {e}")
                continue
            if self.cancel:
                try:
                    os.remove(dst)
                except OSError:
                    pass
                self.ui(self.log_msg, f"⏹ Stopped: {name}")
                break
            if rc == 0 and os.path.exists(dst):
                done += 1
                a, b = os.path.getsize(src) / 1048576, os.path.getsize(dst) / 1048576
                self.ui(self.log_msg, f"✓ {name}  →  {os.path.basename(dst)}   ({a:.1f} MB → {b:.1f} MB)")
            else:
                self.ui(self.log_msg, f"✗ {name} failed: {(err_buf[0] if err_buf else '')[-300:]}")
        self.ui(self._finish, done, total)

    def _finish(self, done, total):
        self.running = False
        self.proc = None
        self.start_btn.config(state="normal")
        self.cancel_btn.config(state="disabled")
        if not self.cancel:
            self.bar.config(value=100)
        self.status.set("Stopped" if self.cancel else f"Done! {done}/{total} files converted.")


if __name__ == "__main__":
    App().mainloop()
