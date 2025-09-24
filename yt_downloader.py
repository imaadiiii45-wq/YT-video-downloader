import customtkinter as ctk
import yt_dlp
import threading
import os
import itertools

# Global flag for stopping
stop_flag = False

# 🔹 Progress hook function
def progress(d):
    if d['status'] == 'downloading':
        downloaded = d.get('downloaded_bytes', 0)
        total = d.get('total_bytes', 1)
        percent = downloaded / total * 100 if total else 0

        # Update progress bar + text overlay
        update_progress(percent, downloaded, total)

    elif d['status'] == 'finished':
        progress_text.configure(text="✔️ Done!", text_color="lightgreen")

# 🔹 Stop download function
def stop_download():
    global stop_flag
    stop_flag = True
    progress_text.configure(text="⏹️ Stopped", text_color="red")

# 🔹 Main download function
def media(url, playlist, choice, resolution, output_path="downloads"):
    global stop_flag
    stop_flag = False
    os.makedirs(output_path, exist_ok=True)

    # 👇 ffmpeg folder path (same directory as script/exe + "ffmpeg")
    ffmpeg_path = os.path.join(os.getcwd(), "ffmpeg.exe")


    ydl_opts = {
        "outtmpl": f"{output_path}/%(title)s.%(ext)s",
        "progress_hooks": [progress],
        "noplaylist": playlist != "yes",
        "ffmpeg_location": ffmpeg_path,   # 🔹 Added here
    }

    if choice == "mp4":
        formats = {
            "360p": "bestvideo[height<=360]+bestaudio/best",
            "480p": "bestvideo[height<=480]+bestaudio/best",
            "720p": "bestvideo[height<=720]+bestaudio/best",
            "1080p": "bestvideo[height<=1080]+bestaudio/best",
            "2160p": "bestvideo[height<=2160]+bestaudio/best",
            "best": "bestvideo+bestaudio/best",
        }
        ydl_opts["format"] = formats.get(resolution, "bestvideo+bestaudio/best")
        ydl_opts["merge_output_format"] = "mp4"

    elif choice == "mp3":
        ydl_opts.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]
        })

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    except Exception as e:
        progress_text.configure(text=f"⚠️ Error: {e}", text_color="orange")


# 🔹 Thread runner
def start_download():
    url = url_entry.get()
    playlist = "yes" if playlist_switch.get() else "no"
    choice = format_menu.get().lower()
    resolution = res_menu.get()

    progress_text.configure(text="⬇️ Starting...", text_color="white")
    threading.Thread(target=media, args=(url, playlist, choice, resolution)).start()


# ---------------- GUI ----------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

root = ctk.CTk()
root.title("YT Downloader")
root.geometry("500x420")

# Title Label
title = ctk.CTkLabel(root, text="📥 YT Downloader", font=("Arial", 20, "bold"))
title.pack(pady=10)

# URL entry
url_entry = ctk.CTkEntry(root, width=400, placeholder_text="Enter YouTube URL")
url_entry.pack(pady=10)

# Playlist switch
playlist_switch = ctk.CTkSwitch(root, text="Download Playlist")
playlist_switch.pack(pady=10)

# Format selection (mp3/mp4)
format_menu = ctk.CTkOptionMenu(root, values=["mp4", "mp3"])
format_menu.pack(pady=10)

# Resolution combobox
res_menu = ctk.CTkComboBox(root, values=["360p", "480p", "720p", "1080p", "2160p", "best"])
res_menu.set("best")  # default
res_menu.pack(pady=10)

# Start button
start_btn = ctk.CTkButton(root, text="Start Download", command=start_download)
start_btn.pack(pady=10)

# Stop button
stop_btn = ctk.CTkButton(root, text="Stop Download", fg_color="red", command=stop_download)
stop_btn.pack(pady=5)


# 🔹 Fancy Progress Bar with overlay
# 🔹 Frame for progress bar + overlay text
progress_frame = ctk.CTkFrame(root, fg_color="transparent")
progress_frame.pack(pady=10)

# Progress bar
progress_bar = ctk.CTkProgressBar(
    progress_frame,
    width=400,
    height=25,
    corner_radius=10,
    progress_color="green",
    fg_color="gray20"
)
progress_bar.set(0)
progress_bar.pack()

# Overlay percentage text (centered inside bar)
progress_text = ctk.CTkLabel(
    progress_frame,
    text="0%",
    font=("Arial", 14, "bold"),
    text_color="white",
    bg_color="transparent"
)
progress_text.place(relx=0.5, rely=0.5, anchor="center")
  # position inside bar

# 🔹 Animated glowing bar
colors = itertools.cycle(["#00FF00", "#00CCFF", "#FFAA00", "#FF5555", "#AA00FF"])

def animate_bar():
    progress_bar.configure(progress_color=next(colors))
    root.after(400, animate_bar)  # cycle every 400ms

def update_progress(percent, downloaded, total):
    progress_bar.set(percent / 100)
    progress_text.configure(
        text=f"{percent:.1f}% ({downloaded/1024/1024:.2f}MB/{total/1024/1024:.2f}MB)"
    )

# start the glowing animation
animate_bar()

root.mainloop()
