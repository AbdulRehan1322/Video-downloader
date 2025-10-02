import streamlit as st
import yt_dlp
import instaloader
import os
import re
import time
import json
from PIL import Image
import base64
import requests
from io import BytesIO
from datetime import datetime
import tempfile
import shutil
import threading
import queue

# Set page configuration
st.set_page_config(
    page_title="Video Downloader",
    page_icon="📹",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state for history, theme, and batch downloads
if 'download_history' not in st.session_state:
    st.session_state.download_history = []

if 'theme' not in st.session_state:
    st.session_state.theme = "light"
    
if 'batch_urls' not in st.session_state:
    st.session_state.batch_urls = []
    
if 'batch_results' not in st.session_state:
    st.session_state.batch_results = []
    
if 'thumbnail_url' not in st.session_state:
    st.session_state.thumbnail_url = None
    
if 'video_info' not in st.session_state:
    st.session_state.video_info = None

# Theme toggle function
def toggle_theme():
    if st.session_state.theme == "light":
        st.session_state.theme = "dark"
    else:
        st.session_state.theme = "light"

# Custom CSS for styling
if st.session_state.theme == "dark":
    st.markdown("""
<style>
    body {
        background-color: #121212;
        color: #e0e0e0;
    }
    .main-header {
        font-size: 2.5rem;
        color: #90caf9;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #b0b0b0;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stButton > button {
        background-color: #1976d2;
        color: white;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        font-size: 1rem;
        font-weight: bold;
        border: none;
        width: 100%;
    }
    .stButton > button:hover {
        background-color: #1565c0;
    }
    .platform-icon {
        font-size: 1.5rem;
        margin-right: 0.5rem;
        vertical-align: middle;
    }
    .download-success {
        background-color: #1b5e20;
        color: #e8f5e9;
        padding: 1rem;
        border-radius: 5px;
        margin-top: 1rem;
    }
    .download-error {
        background-color: #b71c1c;
        color: #ffebee;
        padding: 1rem;
        border-radius: 5px;
        margin-top: 1rem;
    }
    .feature-card {
        background-color: #1e1e1e;
        padding: 1rem;
        border-radius: 5px;
        margin-bottom: 1rem;
        text-align: center;
        border: 1px solid #333;
    }
    .feature-icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
        color: #90caf9;
    }
    .stTextInput>div>div>input {
        background-color: #333;
        color: white;
    }
    .stSelectbox>div>div>div {
        background-color: #333;
        color: white;
    }
    .thumbnail-preview {
        border: 1px solid #444;
        border-radius: 8px;
        padding: 10px;
        background-color: #1e1e1e;
    }
    .history-item {
        background-color: #1e1e1e;
        border-radius: 5px;
        padding: 10px;
        margin-bottom: 10px;
        border: 1px solid #333;
    }
    .drag-drop-area {
        border: 2px dashed #555;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        background-color: #1e1e1e;
    }
    .trim-slider {
        padding: 10px;
        background-color: #1e1e1e;
        border-radius: 5px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)
else:
    st.markdown("""
<style>
    body {
        background-color: #ffffff;
        color: #333333;
    }
    .main-header {
        font-size: 2.5rem;
        color: #4285F4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #5F6368;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stButton > button {
        background-color: #4285F4;
        color: white;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        font-size: 1rem;
        font-weight: bold;
        border: none;
        width: 100%;
    }
    .stButton > button:hover {
        background-color: #3367D6;
    }
    .platform-icon {
        font-size: 1.5rem;
        margin-right: 0.5rem;
        vertical-align: middle;
    }
    .download-success {
        background-color: #e6f4ea;
        color: #137333;
        padding: 1rem;
        border-radius: 5px;
        margin-top: 1rem;
    }
    .download-error {
        background-color: #fce8e6;
        color: #c5221f;
        padding: 1rem;
        border-radius: 5px;
        margin-top: 1rem;
    }
    .feature-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 5px;
        margin-bottom: 1rem;
        text-align: center;
        border: 1px solid #e0e0e0;
    }
    .feature-icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
        color: #4285F4;
    }
    .thumbnail-preview {
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 10px;
        background-color: #f8f9fa;
    }
    .history-item {
        background-color: #f8f9fa;
        border-radius: 5px;
        padding: 10px;
        margin-bottom: 10px;
        border: 1px solid #e0e0e0;
    }
    .drag-drop-area {
        border: 2px dashed #ccc;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        background-color: #f8f9fa;
    }
    .trim-slider {
        padding: 10px;
        background-color: #f8f9fa;
        border-radius: 5px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">Video Downloader</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Quickly and easily download videos from YouTube, TikTok, Facebook, Instagram, and more.</p>', unsafe_allow_html=True)

# Create download directory if it doesn't exist
if not os.path.exists("downloads"):
    os.makedirs("downloads")

# Function to validate URL
def is_valid_url(url):
    """Check if a URL is valid and from a supported platform.
    
    Args:
        url (str): URL to validate
        
    Returns:
        tuple: (is_valid, platform, error)
            - is_valid (bool): Whether the URL is valid
            - platform (str): Platform name if valid, None otherwise
            - error (str): Error message if invalid, None otherwise
    """
    if not url or not isinstance(url, str):
        return False, None, "URL is empty or invalid"
    
    url = url.strip().lower()
    
    # Check for supported platforms
    supported_platforms = {
        "youtube": ["youtube.com", "youtu.be"],
        "tiktok": ["tiktok.com"],
        "facebook": ["facebook.com", "fb.com"],
        "instagram": ["instagram.com"],
        "twitter": ["twitter.com", "x.com"],
        "dailymotion": ["dailymotion.com"],
        "vimeo": ["vimeo.com"],
        "vk": ["vk.com"]
    }
    
    for platform, domains in supported_platforms.items():
        for domain in domains:
            if domain in url:
                return True, platform, None
    
    # URL doesn't match any supported platform
    return False, None, "Unsupported platform. Please enter a URL from a supported platform."

# Function to get video info without downloading
def get_video_info(url):
    """Fetch metadata for a video without downloading it.
    
    Args:
        url (str): URL of the video to fetch information for
        
    Returns:
        tuple: (success, info, error)
            - success (bool): Whether the operation was successful
            - info (dict): Video metadata if successful, None otherwise
            - error (str): Error message if unsuccessful, None otherwise
    """
    if not url:
        return False, None, "URL is empty"
        
    # Validate URL
    is_valid, platform, error = is_valid_url(url)
    if not is_valid:
        return False, None, error
    
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
            'ignoreerrors': False,  # Don't ignore errors
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            if info is None:
                return False, None, "Failed to extract video information"
                
            # Add platform information to the metadata
            info['platform'] = platform
            
            return True, info, None
    except yt_dlp.utils.DownloadError as e:
        return False, None, f"Download error: {str(e)}"
    except Exception as e:
        return False, None, f"Unexpected error: {str(e)}"

# Function to get available formats
def get_available_formats(info):
    formats = []
    if info and 'formats' in info:
        for format in info['formats']:
            if 'height' in format and format['height'] is not None:
                format_str = f"{format['ext']} - {format['height']}p"
                format_id = format['format_id']
                formats.append({"format_str": format_str, "format_id": format_id})
    
    # Remove duplicates while preserving order
    unique_formats = []
    seen = set()
    for format in formats:
        if format['format_str'] not in seen:
            seen.add(format['format_str'])
            unique_formats.append(format)
    
    return unique_formats

# YouTube Video Download using yt-dlp
def download_youtube(url, output_path="downloads", format_id=None, extract_audio=False, start_time=None, end_time=None):
    """Download YouTube videos with various options.
    
    Args:
        url (str): YouTube video URL
        output_path (str): Path to save the downloaded video
        format_id (str): Format ID to download
        extract_audio (bool): Whether to extract audio only
        start_time (float): Start time for trimming in seconds
        end_time (float): End time for trimming in seconds
        
    Returns:
        tuple: (success, filename, error)
            - success (bool): Whether the download was successful
            - filename (str): Path to the downloaded file if successful
            - error (str): Error message if unsuccessful
    """
    try:
        ydl_opts = {
            'outtmpl': f'{output_path}/%(title)s.%(ext)s',
            'quiet': False,
        }
        
        # Set format based on selection
        if format_id:
            ydl_opts['format'] = format_id
        else:
            ydl_opts['format'] = 'best[ext=mp4]/best'
        
        # Extract audio if requested
        if extract_audio:
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        
        # Add download range if trimming is requested
        if start_time is not None and end_time is not None:
            ydl_opts['download_ranges'] = lambda info: [{
                'start_time': start_time,
                'end_time': end_time,
            }]
            ydl_opts['force_keyframes_at_cuts'] = True
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
            # Adjust filename for audio extraction
            if extract_audio:
                filename = os.path.splitext(filename)[0] + ".mp3"
                
            return True, filename, None
    except Exception as e:
        return False, None, str(e)

# TikTok & Facebook Video Download using yt-dlp
def download_yt_dlp(url, output_path="downloads", format_id=None, extract_audio=False, start_time=None, end_time=None):
    """Download videos from various platforms using yt-dlp.
    
    Args:
        url (str): Video URL from TikTok, Facebook, Twitter, etc.
        output_path (str): Path to save the downloaded video
        format_id (str): Format ID to download
        extract_audio (bool): Whether to extract audio only
        start_time (float): Start time for trimming in seconds
        end_time (float): End time for trimming in seconds
        
    Returns:
        tuple: (success, filename, error)
            - success (bool): Whether the download was successful
            - filename (str): Path to the downloaded file if successful
            - error (str): Error message if unsuccessful
    """
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_path, exist_ok=True)
        
        ydl_opts = {
            'outtmpl': f'{output_path}/%(title)s.%(ext)s',
            'quiet': False,
            'no_warnings': False,  # Show warnings for better debugging
            'ignoreerrors': False,  # Don't ignore errors
        }
        
        # Set format based on selection
        if format_id:
            ydl_opts['format'] = format_id
        else:
            ydl_opts['format'] = 'best[ext=mp4]/best'
        
        # Extract audio if requested
        if extract_audio:
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        
        # Add download range if trimming is requested
        if start_time is not None and end_time is not None:
            ydl_opts['download_ranges'] = lambda info: [{
                'start_time': start_time,
                'end_time': end_time,
            }]
            ydl_opts['force_keyframes_at_cuts'] = True
            
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if info is None:
                return False, None, "Failed to extract video information"
                
            filename = ydl.prepare_filename(info)
            
            # Adjust filename for audio extraction
            if extract_audio:
                filename = os.path.splitext(filename)[0] + ".mp3"
                
            # Verify file exists
            if not os.path.exists(filename):
                return False, None, f"File not found after download: {filename}"
                
            return True, filename, None
    except yt_dlp.utils.DownloadError as e:
        return False, None, f"Download error: {str(e)}"
    except Exception as e:
        return False, None, f"Unexpected error: {str(e)}"

# Instagram Post Download using Instaloader
def download_instagram(url, output_path="downloads", extract_audio=False):
    """Download Instagram posts using Instaloader.
    
    Args:
        url (str): Instagram post URL
        output_path (str): Path to save the downloaded content
        extract_audio (bool): Whether to extract audio from video
        
    Returns:
        tuple: (success, file_path, error)
            - success (bool): Whether the download was successful
            - file_path (str): Path to the downloaded file or directory
            - error (str): Error message if unsuccessful
    """
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_path, exist_ok=True)
        
        # Extract shortcode from URL
        if "/p/" not in url and "/reel/" not in url:
            return False, None, "Invalid Instagram URL. Must be a post or reel URL."
            
        # Extract shortcode from URL
        url_parts = url.rstrip('/').split('/')
        post_shortcode = None
        for i, part in enumerate(url_parts):
            if part == "p" or part == "reel":
                if i + 1 < len(url_parts):
                    post_shortcode = url_parts[i + 1]
                    break
        
        if not post_shortcode:
            return False, None, "Could not extract post shortcode from URL."
        
        # Try to use yt-dlp for Instagram download instead of Instaloader
        # This is a fallback method since Instaloader is encountering 403 Forbidden errors
        try:
            ydl_opts = {
                'outtmpl': f'{output_path}/%(title)s.%(ext)s',
                'quiet': False,
                'no_warnings': False,
                'ignoreerrors': False,
            }
            
            # Extract audio if requested
            if extract_audio:
                ydl_opts.update({
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                })
                
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                if info is None:
                    raise Exception("Failed to extract video information")
                    
                filename = ydl.prepare_filename(info)
                
                # Adjust filename for audio extraction
                if extract_audio:
                    filename = os.path.splitext(filename)[0] + ".mp3"
                    
                # Verify file exists
                if not os.path.exists(filename):
                    raise Exception(f"File not found after download: {filename}")
                    
                return True, filename, None
                
        except Exception as ydl_error:
            # If yt-dlp fails, try the original Instaloader method
            # Initialize Instaloader and download post
            try:
                loader = instaloader.Instaloader(dirname_pattern=output_path)
                post = instaloader.Post.from_shortcode(loader.context, post_shortcode)
                loader.download_post(post, target=post_shortcode)
            except instaloader.exceptions.InstaloaderException as e:
                return False, None, f"Instagram download failed: {str(e)}. This may be due to Instagram's API restrictions. Try using a different URL or try again later."
            
            # Find the downloaded video file
            post_dir = f"{output_path}/{post_shortcode}"
            if not os.path.exists(post_dir):
                return False, None, f"Download directory not found: {post_dir}"
                
            video_file = None
            for file in os.listdir(post_dir):
                if file.endswith(".mp4"):
                    video_file = os.path.join(post_dir, file)
                    break
            
            # Extract audio if requested and video file exists
            if extract_audio and video_file:
                try:
                    audio_file = os.path.splitext(video_file)[0] + ".mp3"
                    ydl_opts = {
                        'outtmpl': audio_file,
                        'format': 'bestaudio/best',
                        'postprocessors': [{
                            'key': 'FFmpegExtractAudio',
                            'preferredcodec': 'mp3',
                            'preferredquality': '192',
                        }],
                        'quiet': False,
                    }
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                        ydl.extract_info(f"file://{video_file}", download=True)
                        
                    # Verify audio file exists
                    if os.path.exists(audio_file):
                        return True, audio_file, None
                    else:
                        return True, post_dir, "Audio extraction completed but file not found."
                except Exception as e:
                    # If audio extraction fails, return the video file
                    return True, post_dir, f"Audio extraction failed: {str(e)}"
            
            # If no video file was found or audio extraction wasn't requested
            if video_file:
                return True, video_file, None
            else:
                return True, post_dir, "No video file found in the downloaded content."
    except instaloader.exceptions.InstaloaderException as e:
        return False, None, f"Instagram download failed: {str(e)}. This may be due to Instagram's API restrictions. Try using a different URL or try again later."
    except Exception as e:
        return False, None, f"Unexpected error: {str(e)}"

# Function to download subtitles
def download_subtitles(url, output_path="downloads", language="en"):
    """Download subtitles for a video.
    
    Args:
        url (str): Video URL
        output_path (str): Path to save the subtitles
        language (str): Language code for subtitles (default: "en" for English)
        
    Returns:
        tuple: (success, file_path, error)
            - success (bool): Whether the download was successful
            - file_path (str): Path to the subtitle file if successful
            - error (str): Error message if unsuccessful
    """
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_path, exist_ok=True)
        
        ydl_opts = {
            'outtmpl': f'{output_path}/%(title)s',
            'writesubtitles': True,
            'writeautomaticsub': True,  # Also try to get auto-generated subtitles
            'subtitleslangs': [language],
            'skip_download': True,  # Skip downloading the actual video
            'quiet': False,
            'no_warnings': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if info is None:
                return False, None, "Failed to extract video information"
                
            filename = ydl.prepare_filename(info)
            
            # Check for different subtitle file formats
            subtitle_extensions = [".vtt", ".srt", ".ass"]
            found_subtitle = None
            
            for ext in subtitle_extensions:
                subtitle_file = os.path.splitext(filename)[0] + f".{language}{ext}"
                if os.path.exists(subtitle_file):
                    found_subtitle = subtitle_file
                    break
                    
                # Also check for auto-generated subtitles
                auto_subtitle_file = os.path.splitext(filename)[0] + f".{language}.auto{ext}"
                if os.path.exists(auto_subtitle_file):
                    found_subtitle = auto_subtitle_file
                    break
            
            if found_subtitle:
                return True, found_subtitle, None
            else:
                return False, None, "No subtitles available for this video in the requested language."
    except yt_dlp.utils.DownloadError as e:
        return False, None, f"Download error: {str(e)}"
    except Exception as e:
        return False, None, f"Unexpected error: {str(e)}"

# Function to handle batch downloads
def batch_download(urls, output_path="downloads", format_id=None, extract_audio=False):
    """Download multiple videos in batch mode.
    
    Args:
        urls (list): List of video URLs to download
        output_path (str): Path to save the downloaded videos
        format_id (str): Format ID to download
        extract_audio (bool): Whether to extract audio only
        
    Returns:
        list: List of dictionaries containing download results for each URL
            - url (str): The video URL
            - success (bool): Whether the download was successful
            - file_path (str): Path to the downloaded file if successful
            - error (str): Error message if unsuccessful
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_path, exist_ok=True)
    
    results = []
    for url in urls:
        if not url.strip():
            continue  # Skip empty URLs
            
        try:
            result = download_video(url.strip(), output_path, format_id, extract_audio)
            results.append({
                "url": url,
                "success": result[0],
                "file_path": result[1],
                "error": result[2]
            })
        except Exception as e:
            # Catch any unexpected errors to prevent batch process from stopping
            results.append({
                "url": url,
                "success": False,
                "file_path": None,
                "error": f"Unexpected error: {str(e)}"
            })
    return results

# Main function to handle all downloads
def download_video(url, output_path="downloads", format_id=None, extract_audio=False, start_time=None, end_time=None, get_subtitles=False, language="en"):
    """Main function to handle video downloads from all supported platforms.
    
    Args:
        url (str): Video URL
        output_path (str): Path to save the downloaded video
        format_id (str): Format ID to download
        extract_audio (bool): Whether to extract audio only
        start_time (float): Start time for trimming in seconds
        end_time (float): End time for trimming in seconds
        get_subtitles (bool): Whether to download subtitles only
        language (str): Language code for subtitles (default: "en" for English)
        
    Returns:
        tuple: (success, file_path, error)
            - success (bool): Whether the download was successful
            - file_path (str): Path to the downloaded file if successful
            - error (str): Error message if unsuccessful
    """
    if not url:
        return False, None, "Please enter a URL."
    
    # Normalize URL
    url = url.strip()
    
    # Create output directory if it doesn't exist
    os.makedirs(output_path, exist_ok=True)
        
    # Add to download history
    if url not in [item["url"] for item in st.session_state.download_history]:
        st.session_state.download_history.append({
            "url": url,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "success": False,
            "file_path": None
        })
    
    try:
        # Handle subtitles download separately
        if get_subtitles:
            return download_subtitles(url, output_path, language)
        
        # Regular video download - determine platform and use appropriate downloader
        if "youtube.com" in url or "youtu.be" in url:
            result = download_youtube(url, output_path, format_id, extract_audio, start_time, end_time)
        elif "tiktok.com" in url:
            result = download_yt_dlp(url, output_path, format_id, extract_audio, start_time, end_time)
        elif "facebook.com" in url or "fb.com" in url:
            result = download_yt_dlp(url, output_path, format_id, extract_audio, start_time, end_time)
        elif "instagram.com" in url:
            result = download_instagram(url, output_path, extract_audio)
        elif "twitter.com" in url or "x.com" in url:
            result = download_yt_dlp(url, output_path, format_id, extract_audio, start_time, end_time)
        elif "dailymotion.com" in url or "vimeo.com" in url or "vk.com" in url:
            result = download_yt_dlp(url, output_path, format_id, extract_audio, start_time, end_time)
        else:
            # Try generic download with yt-dlp for unsupported but potentially compatible URLs
            try:
                result = download_yt_dlp(url, output_path, format_id, extract_audio, start_time, end_time)
            except:
                result = (False, None, "Unsupported URL. Please enter a valid video URL from a supported platform.")
        
        # Update history with result
        for item in st.session_state.download_history:
            if item["url"] == url:
                item["success"] = result[0]
                item["file_path"] = result[1]
                break
        
        return result
    except Exception as e:
        # Update history with error
        for item in st.session_state.download_history:
            if item["url"] == url:
                item["success"] = False
                item["error"] = str(e)
                break
                
        return False, None, f"Unexpected error: {str(e)}"

# Sidebar with theme toggle and supported platforms
st.sidebar.title("Video Downloader")

# Theme toggle
theme_col1, theme_col2 = st.sidebar.columns([3, 1])
with theme_col1:
    st.write("Theme:")
with theme_col2:
    theme_icon = "🌙" if st.session_state.theme == "light" else "☀️"
    if st.button(theme_icon):
        toggle_theme()
        st.rerun()

st.sidebar.markdown("### Supported Platforms")

platforms = [
    {"name": "YouTube", "icon": "🔴", "url": "youtube.com"},
    {"name": "TikTok", "icon": "🎵", "url": "tiktok.com"},
    {"name": "Facebook", "icon": "📘", "url": "facebook.com"},
    {"name": "Instagram", "icon": "📸", "url": "instagram.com"},
    {"name": "Twitter", "icon": "🐦", "url": "twitter.com"},
]

for platform in platforms:
    st.sidebar.markdown(f"<span class='platform-icon'>{platform['icon']}</span> {platform['name']} - {platform['url']}", unsafe_allow_html=True)

st.sidebar.markdown("### Other Supported Sites")
other_sites = ["dailymotion.com", "vimeo.com", "vk.com"]
for site in other_sites:
    st.sidebar.markdown(f"- {site}")

# Download History in sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("### Download History")

if st.session_state.download_history:
    for item in reversed(st.session_state.download_history[-5:]):  # Show last 5 downloads
        status = "✅" if item["success"] else "❌"
        st.sidebar.markdown(f"<div class='history-item'>{status} {item['timestamp']}<br>{item['url'][:30]}...</div>", unsafe_allow_html=True)
        
    if st.sidebar.button("Clear History"):
        st.session_state.download_history = []
        st.rerun()
else:
    st.sidebar.write("No download history yet.")

# Language selection
st.sidebar.markdown("---")
st.sidebar.markdown("### Language")
languages = ["English", "Español", "Français", "Deutsch", "中文", "日本語", "العربية", "Русский"]
selected_language = st.sidebar.selectbox("Select Language", languages, index=0, key="language_selector")

# Footer in sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style="text-align: center; font-size: 0.8rem;">
    <p>© 2023 Video Downloader</p>
    <p>For educational purposes only</p>
</div>
""", unsafe_allow_html=True)

# Main content
st.markdown('<h1 class="main-header">Video Downloader</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Quickly and easily download videos from YouTube, TikTok, Facebook, Instagram, and more.</p>', unsafe_allow_html=True)

# Create tabs for different download modes
tabs = st.tabs(["Single Download", "Batch Download", "Advanced Options"])

# Single Download Tab
with tabs[0]:
    col1, col2 = st.columns([3, 1])
    
    with col1:
        url = st.text_input("Enter video URL", placeholder="https://www.youtube.com/watch?v=example", key="single_url")
    
    with col2:
        st.write("")
        st.write("")
        fetch_info = st.button("Fetch Info")
    
    # Fetch video info when button is clicked
    if fetch_info and url:
        with st.spinner("Fetching video information..."):
            success, info, error = get_video_info(url)
            
            if success:
                st.session_state.video_info = info
                
                # Display thumbnail
                if info is not None and isinstance(info, dict) and 'thumbnail' in info:
                    st.session_state.thumbnail_url = info['thumbnail']
                    st.markdown("<div class='thumbnail-preview'>", unsafe_allow_html=True)
                    st.image(info['thumbnail'], caption=info['title'], use_container_width=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                
                # Display video details
                # Check if info and title exist before accessing
                if info and 'title' in info:
                    st.markdown(f"**Title:** {info['title']}")
                else:
                    st.markdown("**Title:** Not available")
                if info is not None and isinstance(info, dict) and 'duration' in info:
                    minutes, seconds = divmod(info['duration'], 60)
                    st.markdown(f"**Duration:** {minutes}m {seconds}s")
                if info is not None and isinstance(info, dict) and 'uploader' in info:
                    st.markdown(f"**Uploader:** {info['uploader']}")
                
                # Get available formats
                formats = get_available_formats(info)
                if formats:
                    format_options = [f["format_str"] for f in formats]
                    selected_format = st.selectbox("Select Format", options=format_options, index=0, key="format_selector")
                    
                    # Find the format_id for the selected format
                    selected_format_id = next((f["format_id"] for f in formats if f["format_str"] == selected_format), None)
                else:
                    selected_format_id = None
                    st.warning("No format information available. Will use best available quality.")
                
                # Audio extraction option
                extract_audio = st.checkbox("Extract Audio Only (MP3)", key="extract_audio")
                
                # Video trimming options
                enable_trimming = st.checkbox("Trim Video", key="enable_trimming")
                if enable_trimming:
                    st.markdown("<div class='trim-slider'>", unsafe_allow_html=True)
                    if info and 'duration' in info:
                        # Check if duration exists in info before accessing
                        duration = info.get('duration', 0) 
                        trim_range = st.slider("Select Time Range (seconds)", 0, duration, (0, duration), key="trim_range")
                        start_time, end_time = trim_range
                    else:
                        st.warning("Duration information not available. Trimming may not work correctly.")
                        start_time, end_time = None, None
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    start_time, end_time = None, None
                
                # Subtitles option
                download_subs = st.checkbox("Download Subtitles (if available)", key="download_subs")
                
                # Download button
                if st.button("Download Now", key="download_button"):
                    with st.spinner("Downloading... This may take a moment."):
                        if download_subs:
                            success, file_path, error = download_subtitles(url,)
                            if success:
                                st.markdown(f"<div class='download-success'>✅ Subtitles downloaded successfully to: {file_path}</div>", unsafe_allow_html=True)
                            else:
                                st.markdown(f"<div class='download-error'>❌ Error downloading subtitles: {error}</div>", unsafe_allow_html=True)
                        
                        success, file_path, error = download_video(
                            url, 
                            format_id=selected_format_id, 
                            extract_audio=extract_audio,
                            start_time=start_time,
                            end_time=end_time
                        )
                        
                        if success:
                            st.markdown(f"<div class='download-success'>✅ Downloaded successfully to: {file_path}</div>", unsafe_allow_html=True)
                            # If it's a video file that we can display
                            if file_path and file_path.endswith(('.mp4', '.webm', '.ogg')):
                                try:
                                    video_file = open(file_path, 'rb')
                                    video_bytes = video_file.read()
                                    st.video(video_bytes)
                                except Exception as e:
                                    st.write(f"Could not preview: {str(e)}")
                            # If it's an audio file
                            elif file_path and file_path.endswith(('.mp3', '.wav', '.ogg')):
                                try:
                                    audio_file = open(file_path, 'rb')
                                    audio_bytes = audio_file.read()
                                    st.audio(audio_bytes)
                                except Exception as e:
                                    st.write(f"Could not preview: {str(e)}")
                        else:
                            st.markdown(f"<div class='download-error'>❌ Error: {error}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='download-error'>❌ Error fetching video info: {error}</div>", unsafe_allow_html=True)
    
    # Direct download without fetching info first
    elif st.button("Quick Download", key="quick_download"):
        if url:
            with st.spinner("Downloading video... This may take a moment."):
                success, file_path, error = download_video(url)
                
                if success:
                    st.markdown(f"<div class='download-success'>✅ Video downloaded successfully to: {file_path}</div>", unsafe_allow_html=True)
                    # If it's a video file that we can display
                    if file_path and file_path.endswith(('.mp4', '.webm', '.ogg')):
                        try:
                            video_file = open(file_path, 'rb')
                            video_bytes = video_file.read()
                            st.video(video_bytes)
                        except Exception as e:
                            st.write(f"Could not preview video: {str(e)}")
                else:
                    st.markdown(f"<div class='download-error'>❌ Error: {error}</div>", unsafe_allow_html=True)
        else:
            st.warning("Please enter a valid URL")

# Batch Download Tab
with tabs[1]:
    st.markdown("### Batch Download")
    st.markdown("Enter one URL per line to download multiple videos at once.")
    
    # Text area for batch URLs
    batch_urls_text = st.text_area("Enter URLs (one per line)", height=150, key="batch_urls_text")
    
    # Drag and drop area
    st.markdown("<div class='drag-drop-area'>Drag and drop a text file with URLs (one per line)</div>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Or upload a text file with URLs", type=["txt"], key="url_file_uploader")
    
    if uploaded_file is not None:
        batch_urls_text = uploaded_file.getvalue().decode("utf-8")
        st.text_area("URLs from file", batch_urls_text, height=150, key="batch_urls_from_file")
    
    # Options for batch download
    col1, col2 = st.columns(2)
    with col1:
        batch_extract_audio = st.checkbox("Extract Audio Only (MP3)", key="batch_extract_audio")
    with col2:
        batch_format = st.selectbox("Quality", ["Best", "720p", "480p", "360p", "240p"], index=0, key="batch_format")
    
    # Format mapping
    format_mapping = {
        "Best": None,
        "720p": "best[height<=720]",
        "480p": "best[height<=480]",
        "360p": "best[height<=360]",
        "240p": "best[height<=240]"
    }
    
    # Start batch download
    if st.button("Start Batch Download", key="start_batch"):
        if batch_urls_text.strip():
            urls = batch_urls_text.strip().split("\n")
            st.session_state.batch_urls = urls
            
            with st.spinner(f"Downloading {len(urls)} videos... This may take a while."):
                # Create progress bar
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Start batch download
                results = []
                for i, url in enumerate(urls):
                    if url.strip():
                        status_text.text(f"Downloading {i+1}/{len(urls)}: {url}")
                        success, file_path, error = download_video(
                            url.strip(), 
                            format_id=format_mapping[batch_format], 
                            extract_audio=batch_extract_audio
                        )
                        results.append({
                            "url": url,
                            "success": success,
                            "file_path": file_path,
                            "error": error
                        })
                        progress_bar.progress((i + 1) / len(urls))
                
                st.session_state.batch_results = results
                
                # Show results
                success_count = sum(1 for r in results if r["success"])
                st.markdown(f"<div class='download-success'>✅ Downloaded {success_count} out of {len(results)} videos successfully.</div>", unsafe_allow_html=True)
                
                # Display results in a table
                result_df = {"URL": [], "Status": [], "File": []}
                for r in results:
                    result_df["URL"].append(r["url"][:30] + "...")
                    result_df["Status"].append("Success" if r["success"] else "Failed")
                    result_df["File"].append(os.path.basename(r["file_path"]) if r["file_path"] else r["error"])
                
                st.dataframe(result_df)
        else:
            st.warning("Please enter at least one URL")

# Advanced Options Tab
with tabs[2]:
    st.markdown("### Advanced Options")
    
    # Cloud storage integration
    st.subheader("Cloud Storage")
    cloud_option = st.selectbox("Save to Cloud", ["Local Only", "Google Drive", "Dropbox", "OneDrive"], index=0, key="cloud_option")
    
    if cloud_option != "Local Only":
        st.info(f"{cloud_option} integration requires authentication. This feature is coming soon.")
    
    # Search YouTube directly
    st.subheader("Search Videos")
    search_query = st.text_input("Search YouTube", key="search_query")
    if st.button("Search", key="search_button") and search_query:
        st.info("Direct search functionality coming soon. For now, please copy the video URL from YouTube.")
    
    # Language for subtitles
    st.subheader("Subtitle Options")
    subtitle_lang = st.selectbox("Subtitle Language", ["English", "Spanish", "French", "German", "Auto-detect"], index=0, key="subtitle_lang")
    
    # Download location
    st.subheader("Download Location")
    download_path = st.text_input("Download Folder", value="downloads", key="download_path")
    if st.button("Set as Default", key="set_default_path"):
        st.success(f"Download path set to: {download_path}")
        
    # Clear cache
    st.subheader("Cache Management")
    if st.button("Clear Cache", key="clear_cache"):
        # Clear temporary files
        temp_dir = tempfile.gettempdir()
        try:
            for file in os.listdir(temp_dir):
                if file.startswith("yt-dlp"):
                    os.remove(os.path.join(temp_dir, file))
            st.success("Cache cleared successfully!")
        except Exception as e:
            st.error(f"Error clearing cache: {str(e)}")
    
    # About section
    st.markdown("---")
    st.subheader("About")
    st.markdown("""
    This video downloader is built with Streamlit and uses yt-dlp and instaloader libraries.
    It is designed for educational purposes only. Please respect copyright laws and terms of service for each platform.
    
    **Version:** 2.0.0
    **Last Updated:** 2023-12-01
    """)

# Features section
st.markdown("---")
st.markdown("## Features")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class='feature-card'>
        <div class='feature-icon'>🎬</div>
        <h3>Multiple Platforms</h3>
        <p>Download videos from YouTube, TikTok, Facebook, Instagram and more</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class='feature-card'>
        <div class='feature-icon'>⚙️</div>
        <h3>Quality Options</h3>
        <p>Choose from various quality options or extract audio only</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class='feature-card'>
        <div class='feature-icon'>📦</div>
        <h3>Batch Download</h3>
        <p>Download multiple videos at once by entering URLs in bulk</p>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class='feature-card'>
        <div class='feature-icon'>✂️</div>
        <h3>Video Trimming</h3>
        <p>Cut and download only the parts of videos you want</p>
    </div>
    """, unsafe_allow_html=True)

# Second row of features
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class='feature-card'>
        <div class='feature-icon'>🎵</div>
        <h3>Audio Extraction</h3>
        <p>Convert videos to MP3 and other audio formats easily</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class='feature-card'>
        <div class='feature-icon'>💬</div>
        <h3>Subtitles</h3>
        <p>Download video subtitles and captions when available</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class='feature-card'>
        <div class='feature-icon'>🌙</div>
        <h3>Dark & Light Mode</h3>
        <p>Choose your preferred theme for better viewing experience</p>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class='feature-card'>
        <div class='feature-icon'>📱</div>
        <h3>Mobile Friendly</h3>
        <p>Works great on phones and tablets with responsive design</p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #5F6368; font-size: 0.8rem;">
    <p>© 2023 Video Downloader | For educational purposes only</p>
    <p>Please respect copyright laws and terms of service for each platform.</p>
    <p>Version 2.0.0 | <a href="#">Privacy Policy</a> | <a href="#">Terms of Service</a></p>
</div>
""", unsafe_allow_html=True)
