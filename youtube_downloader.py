import os
import threading
import yt_dlp
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
 
 
class YouTubeDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Video Downloader")
        self.root.geometry("520x300")
        self.root.resizable(False, False)
 
        self.download_folder = tk.StringVar()
        self.video_url = tk.StringVar()
        self.status_text = tk.StringVar(value="Ready")
 
        self.build_ui()
 
    def build_ui(self):
        tk.Label(
            self.root,
            text="YouTube Video Downloader",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=10)
 
        url_frame = tk.Frame(self.root)
        url_frame.pack(fill="x", padx=20, pady=5)
 
        tk.Label(url_frame, text="YouTube URL:").pack(anchor="w")
        ttk.Entry(url_frame, textvariable=self.video_url).pack(fill="x", pady=5)
 
        folder_frame = tk.Frame(self.root)
        folder_frame.pack(fill="x", padx=20, pady=5)
 
        tk.Label(folder_frame, text="Download Folder:").pack(anchor="w")
 
        inner = tk.Frame(folder_frame)
        inner.pack(fill="x")
 
        ttk.Entry(
            inner,
            textvariable=self.download_folder,
            state="readonly"
        ).pack(side="left", fill="x", expand=True)
 
        ttk.Button(inner, text="Browse...", command=self.choose_folder)\
            .pack(side="left", padx=5)
 
        self.progress = ttk.Progressbar(self.root, mode="determinate")
        self.progress.pack(fill="x", padx=20, pady=15)
 
        tk.Label(
            self.root,
            textvariable=self.status_text,
            font=("Segoe UI", 10)
        ).pack()
 
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=15)
 
        self.download_btn = ttk.Button(
            btn_frame,
            text="Start Download",
            command=self.start_download
        )
        self.download_btn.pack(side="left", padx=10)
 
        ttk.Button(btn_frame, text="Exit", command=self.root.quit)\
            .pack(side="left", padx=10)
 
    def choose_folder(self):
        folder = filedialog.askdirectory(title="Select Download Folder")
        if folder:
            self.download_folder.set(folder)
 
    def start_download(self):
        if not self.video_url.get().strip():
            messagebox.showerror("Error", "Please enter a YouTube URL")
            return
 
        if not self.download_folder.get().strip():
            messagebox.showerror("Error", "Please select a download folder")
            return
 
        self.download_btn.config(state="disabled")
        self.progress["value"] = 0
        self.status_text.set("Starting download...")
 
        threading.Thread(target=self.download_video, daemon=True).start()
 
    def progress_hook(self, d):
        if d['status'] == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate')
            downloaded = d.get('downloaded_bytes')
 
            if total and downloaded:
                percent = int(downloaded / total * 100)
                self.progress["value"] = percent
                self.status_text.set(f"Downloading... {percent}%")
 
        elif d['status'] == 'finished':
            self.status_text.set("Merging & converting...")
 
    def download_video(self):
        try:
            ydl_opts = {
                'outtmpl': os.path.join(
                    self.download_folder.get(),
                    '%(title)s.%(ext)s'
                ),
 
                'format': 'bestvideo+bestaudio/best',
                'merge_output_format': 'mp4',
 
                # ✅ Explicit FFmpeg path (your real path)
                'ffmpeg_location': r'C:\ffmpeg-2026-01-26-git-fe0813d6e2-full_build\ffmpeg-2026-01-26-git-fe0813d6e2-full_build\bin',
 
                # Convert audio to AAC
                'postprocessors': [{
                    'key': 'FFmpegVideoConvertor',
                    'preferedformat': 'mp4',
                }],
                'postprocessor_args': ['-c:a', 'aac', '-b:a', '192k'],
 
                # ✅ FIX FOR HTTP 403 (Android client)
                'extractor_args': {
                    'youtube': {
                        'player_client': ['android'],
                        'skip': ['webpage']
                    }
                },
 
                'noplaylist': True,
                'progress_hooks': [self.progress_hook],
                'quiet': True,
                'no_warnings': True
            }
 
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([self.video_url.get().strip()])
 
            self.status_text.set("Download completed!")
            messagebox.showinfo(
                "Success",
                f"✅ Download completed!\n\nSaved in:\n{self.download_folder.get()}"
            )
 
        except Exception as e:
            self.status_text.set("Error occurred")
            messagebox.showerror("Download Error", str(e))
 
        finally:
            self.download_btn.config(state="normal")
            self.progress["value"] = 100
 
 
if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeDownloaderApp(root)
    root.mainloop()