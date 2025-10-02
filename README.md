# Video Downloader

A Streamlit-based web application for downloading videos from multiple platforms including YouTube, TikTok, Facebook, Instagram, and more.

![Video Downloader](https://img.shields.io/badge/Video-Downloader-blue)

## Features

- Download videos from multiple platforms:
  - YouTube
  - TikTok
  - Facebook
  - Instagram
  - Twitter
  - And more...
- Simple and intuitive user interface
- Automatic selection of best available video quality
- Preview downloaded videos directly in the app
- Responsive design that works on desktop and mobile

## Installation

1. Clone this repository or download the source code

2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

1. Run the Streamlit app:

```bash
streamlit run main.py
```

2. Open your web browser and navigate to the URL shown in the terminal (usually http://localhost:8501)

3. Enter the URL of the video you want to download in the text input field

4. Click the "Download" button

5. Wait for the download to complete

6. The downloaded video will be saved in the `downloads` folder and previewed in the app if possible

## Requirements

- Python 3.7 or higher
- Streamlit
- yt-dlp
- instaloader
- Pillow

## Disclaimer

This application is for educational purposes only. Please respect copyright laws and terms of service for each platform. Only download videos that you have the right to download.

## License

MIT