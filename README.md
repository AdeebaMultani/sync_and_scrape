# Sync & Scrape

A Python desktop application built with Tkinter that provides two main features:

1. Mashup Creator
2. Social Media Scraper

---

## Features

### Mashup Creator

- Select multiple WAV audio files
- Choose custom start and end durations
- Generate a combined mashup audio file
- Play the generated mashup automatically

### Social Media Scraper

- Scrape public profile information from:
  - Instagram
  - Facebook
- Uses Selenium and BeautifulSoup

### User Interface

- Full-screen Tkinter GUI
- Video background support
- Custom image backgrounds

---

## Technologies Used

- Python
- Tkinter
- Selenium
- BeautifulSoup
- Requests
- OpenCV
- Pillow

---

## Installation

Clone the repository:

```bash
git clone https://github.com/AdeebaMultani/sync-and-scrape.git
```

Move into the project folder:

```bash
cd sync-and-scrape
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Required Folder Structure

```text
assets/
│
├── background.mp4
├── bgMC.jpeg
└── bgSCRAPER.jpeg

Songs in wav/
│
├── song1.wav
├── song2.wav
└── ...
```

---

## Run

```bash
python sync_and_scrape.py
```

---

## Author

Created by ADEEBA MULTANI