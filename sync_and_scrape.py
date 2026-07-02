import os
import wave
import cv2
import subprocess
import platform
import tkinter as tk
from tkinter import simpledialog, messagebox, Toplevel
from PIL import Image, ImageTk
from io import BytesIO
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By


# ------------------ AUDIO PLAYER ------------------

def play_audio(file_path):
    if platform.system() == 'Windows':
        os.startfile(file_path)
    elif platform.system() == 'Darwin':
        subprocess.run(['open', file_path])
    else:
        subprocess.run(['xdg-open', file_path])


# ------------------ MASHUP CREATOR ------------------

def create_mashup():
    mashup_window = Toplevel()
    mashup_window.title("Mashup Creator")

    load_background(mashup_window, "assets/bgMC.jpeg")

    title_label = tk.Label(
        mashup_window,
        text="WELCOME TO MASHUP CREATOR",
        font=("Helvetica", 24, "bold"),
        bg="linen"
    )
    title_label.pack(pady=(20, 10))

    default_path = "Songs in wav"

    if not os.path.exists(default_path):
        messagebox.showerror("Missing Folder", "audio folder not found")
        return

    available_songs = [
        f for f in os.listdir(default_path) if f.lower().endswith(".wav")
    ]

    if not available_songs:
        messagebox.showerror("Error", "No WAV files found in audio folder")
        return

    list_frame = tk.Frame(mashup_window)
    list_frame.pack(pady=(10, 20))

    canvas = tk.Canvas(list_frame)
    canvas.pack(side="left", fill="both", expand=True)

    scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
    scrollbar.pack(side="right", fill="y")
    canvas.config(yscrollcommand=scrollbar.set)

    song_frame = tk.Frame(canvas)
    canvas.create_window((0, 0), window=song_frame, anchor="nw")

    song_vars = {}

    for song in available_songs:
        var = tk.BooleanVar()
        chk = tk.Checkbutton(
            song_frame, text=song, variable=var,
            font=("Helvetica", 14), bg="linen"
        )
        chk.pack(anchor="w", pady=5)
        song_vars[song] = var

    song_frame.update_idletasks()
    canvas.config(scrollregion=canvas.bbox("all"))

    def proceed():
        selected = [s for s, v in song_vars.items() if v.get()]
        if not selected:
            messagebox.showerror("Error", "Select at least one song")
            return

        duration_info = {}
        for song in selected:
            time_range = simpledialog.askstring(
                "Input",
                f"Enter duration for {song} (min:sec-min:sec)"
            )
            if time_range:
                s, e = time_range.split("-")
                sm, ss = map(int, s.split(":"))
                em, es = map(int, e.split(":"))
                duration_info[song] = (sm, ss, em, es)

        mashup_process(selected, default_path, duration_info)
        mashup_window.destroy()

    tk.Button(
        mashup_window, text="Submit",
        command=proceed, font=("Helvetica", 16)
    ).pack(pady=20)


def mashup_process(selected_songs, songs_path, duration_info):
    mashup_path = "mashup.wav"

    with wave.open(mashup_path, "wb") as mashup:
        for i, song in enumerate(selected_songs):
            path = os.path.join(songs_path, song)

            with wave.open(path, "rb") as audio:
                fr = audio.getframerate()
                sm, ss, em, es = duration_info[song]
                start = (sm * 60 + ss) * fr
                end = (em * 60 + es) * fr

                if i == 0:
                    mashup.setnchannels(audio.getnchannels())
                    mashup.setsampwidth(audio.getsampwidth())
                    mashup.setframerate(fr)

                audio.setpos(start)
                mashup.writeframes(audio.readframes(end - start))

    messagebox.showinfo("Success", "Mashup created!")
    play_audio(mashup_path)


# ------------------ BACKGROUND LOADER ------------------

def load_background(window, path):
    img = Image.open(path)
    img = img.resize(
        (window.winfo_screenwidth(), window.winfo_screenheight()),
        Image.Resampling.LANCZOS
    )
    bg = ImageTk.PhotoImage(img)
    label = tk.Label(window, image=bg)
    label.image = bg
    label.place(x=0, y=0, relwidth=1, relheight=1)


# ------------------ SCRAPERS ------------------

def scrape_instagram(driver, username):
    driver.get(f"https://www.instagram.com/{username}/")
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.TAG_NAME, "title"))
    )
    soup = BeautifulSoup(driver.page_source, "html.parser")

    return {
        "title": soup.title.string if soup.title else "N/A"
    }


def scrape_facebook(page_id):
    url = f"https://www.facebook.com/{page_id}"
    r = requests.get(url)
    if r.status_code != 200:
        return None
    soup = BeautifulSoup(r.text, "html.parser")
    return soup.title.string if soup.title else "N/A"


def run_social_media_scraping(driver):
    win = Toplevel()
    win.title("Social Media Scraper")
    load_background(win, "assets/bgSCRAPER.jpeg")

    fb = simpledialog.askstring("Input", "Facebook username:")
    ig = simpledialog.askstring("Input", "Instagram username:")

    fb_data = scrape_facebook(fb)
    ig_data = scrape_instagram(driver, ig)

    msg = f"Facebook: {fb_data}\nInstagram: {ig_data}"
    messagebox.showinfo("Results", msg)


# ------------------ MAIN APP ------------------

class VideoBackgroundApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sync & Scrape")
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", lambda e: root.destroy())

        self.video_path = "assets/background.mp4"

        if not os.path.exists(self.video_path):
            messagebox.showerror(
                "Missing File",
                "background.mp4 not found in assets folder"
            )
            root.destroy()
            return

        self.vid = cv2.VideoCapture(self.video_path)

        self.canvas = tk.Canvas(
            root,
            width=root.winfo_screenwidth(),
            height=root.winfo_screenheight()
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.update_video()

        frame = tk.Frame(root, bg="powder blue", bd=10)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            frame, text="WHAT ARE YOU UP TO?",
            font=("Helvetica", 32, "bold"),
            bg="powder blue"
        ).pack(pady=10)

        tk.Button(frame, text="Listen To Some Mashup", font=("Helvetica", 16),bg="powder blue",
                  command=create_mashup).pack(pady=5)

        tk.Button(frame, text="Scrape Profiles", font=("Helvetica", 16),bg="powder blue",
                  command=self.scrape).pack(pady=5)

    def update_video(self):
        ret, frame = self.vid.read()
        if not ret:
            self.vid.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.vid.read()

        frame = cv2.resize(
            frame,
            (self.root.winfo_screenwidth(), self.root.winfo_screenheight())
        )
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = ImageTk.PhotoImage(Image.fromarray(frame))
        self.canvas.create_image(0, 0, image=img, anchor="nw")
        self.canvas.image = img
        self.root.after(20, self.update_video)

    def scrape(self):
        options = Options()
        options.add_argument("--headless")
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
        run_social_media_scraping(driver)
        driver.quit()


def main():
    root = tk.Tk()
    VideoBackgroundApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
