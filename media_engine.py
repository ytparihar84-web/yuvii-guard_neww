import os
import re
import ssl
import json
import urllib.request
import urllib.parse
import yt_dlp

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

SAAVN_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Referer": "https://www.jiosaavn.com/",
    "Origin": "https://www.jiosaavn.com",
    "Accept": "*/*"
}

def fetch_json(url, timeout=6):
    req = urllib.request.Request(url, headers=SAAVN_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
        return json.loads(resp.read().decode("utf-8", errors="ignore"))

def download_file_url(url, out_path, timeout=25):
    req = urllib.request.Request(url, headers=SAAVN_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp, open(out_path, "wb") as f:
        while True:
            chunk = resp.read(131072)  # 128KB fast chunks
            if not chunk:
                break
            f.write(chunk)
    return os.path.exists(out_path) and os.path.getsize(out_path) > 5000

def search_jiosaavn(query):
    try:
        q = urllib.parse.quote(query)
        s_url = f"https://www.jiosaavn.com/api.php?__call=autocomplete.get&_format=json&_marker=0&cc=in&includeMetaTags=1&query={q}"
        sdata = fetch_json(s_url, timeout=5)
        songs = sdata.get("songs", {}).get("data", [])
        if songs:
            song_id = songs[0]["id"]
            title = re.sub(r"&[^;]+;", "", songs[0].get("title", query))
            artist = songs[0].get("more_info", {}).get("primary_artists", "Artist")
            d_url = f"https://www.jiosaavn.com/api.php?__call=song.getDetails&cc=in&_marker=0&_format=json&pids={song_id}"
            ddata = fetch_json(d_url, timeout=5)
            s_obj = ddata.get(song_id, {})
            dur = int(s_obj.get("duration") or 180)
            enc_url = s_obj.get("encrypted_media_url")
            if enc_url:
                auth_url = f"https://www.jiosaavn.com/api.php?__call=song.generateAuthToken&url={urllib.parse.quote(enc_url)}&bitrate=128&api_version=4&_format=json&ctx=web6dot0&_marker=0"
                adata = fetch_json(auth_url, timeout=5)
                stream_url = adata.get("auth_url")
                if stream_url:
                    return stream_url, title, artist, dur, song_id
    except:
        pass
    return None

# Instant Audio (No slow FFmpeg MP3 conversion needed for VC!)
def get_mp3_song(query):
    os.makedirs("downloads", exist_ok=True)
    res = search_jiosaavn(query)
    if res:
        stream_url, title, artist, dur, sid = res
        m4a_out = f"downloads/saavn_{sid}.m4a"
        if os.path.exists(m4a_out) and os.path.getsize(m4a_out) > 10000:
            return m4a_out, title, artist, dur
        if download_file_url(stream_url, m4a_out, timeout=20):
            return m4a_out, title, artist, dur

    opts = {
        "format": "bestaudio/best",
        "outtmpl": "downloads/yt_%(id)s.%(ext)s",
        "noplaylist": True,
        "quiet": True,
        "default_search": "ytsearch1",
        "extractor_args": {"youtube": {"player_client": ["tv", "android_vr"]}}
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(query, download=True)
        if "entries" in info: info = info["entries"][0]
        return ydl.prepare_filename(info), info.get("title", query), info.get("uploader", "YouTube"), int(info.get("duration") or 0)

def get_video_file(query):
    os.makedirs("downloads", exist_ok=True)
    opts = {
        "format": "best[height<=480][ext=mp4]/best[ext=mp4]/best",
        "outtmpl": "downloads/vid_%(id)s.%(ext)s",
        "noplaylist": True,
        "quiet": True,
        "default_search": "ytsearch1",
        "extractor_args": {"youtube": {"player_client": ["tv", "web_embedded"]}}
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(query, download=True)
        if "entries" in info: info = info["entries"][0]
        fn = ydl.prepare_filename(info)
        if os.path.exists(fn) and os.path.getsize(fn) > 10000:
            return fn, info.get("title", query), int(info.get("duration") or 0)
    raise Exception("Video download failed")
