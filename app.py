import os, subprocess, tempfile
from pathlib import Path
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "replace-this-before-production")
app.config["MAX_CONTENT_LENGTH"] = 250 * 1024 * 1024
ALLOWED = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}
HEIGHTS = {"360": 360, "480": 480, "720": 720, "1080": 1080, "2160": 2160}

def has_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        return True
    except Exception:
        return False

@app.get("/")
def home():
    return render_template("index.html", ffmpeg_ok=has_ffmpeg())

@app.post("/convert")
def convert():
    f = request.files.get("video")
    mode = request.form.get("mode", "video")
    quality = request.form.get("quality", "720")
    if not f or not f.filename:
        flash("कृपया पहले वीडियो फ़ाइल चुनें।")
        return redirect(url_for("home"))
    ext = Path(secure_filename(f.filename)).suffix.lower()
    if ext not in ALLOWED:
        flash("यह फ़ाइल प्रकार समर्थित नहीं है।")
        return redirect(url_for("home"))
    if mode not in {"video", "audio"} or (mode == "video" and quality not in HEIGHTS):
        flash("कृपया सही आउटपुट विकल्प चुनें।")
        return redirect(url_for("home"))
    if not has_ffmpeg():
        flash("सर्वर पर FFmpeg उपलब्ध नहीं है।")
        return redirect(url_for("home"))

    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / ("input" + ext)
        out = Path(td) / ("output.mp3" if mode == "audio" else "output.mp4")
        f.save(src)
        if mode == "audio":
            cmd = ["ffmpeg", "-nostdin", "-y", "-i", str(src), "-vn",
                   "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", str(out)]
            name = "VideoMasterPro_Audio.mp3"
        else:
            h = HEIGHTS[quality]
            vf = f"scale=-2:min({h},ih):flags=lanczos"
            cmd = ["ffmpeg", "-nostdin", "-y", "-i", str(src), "-vf", vf,
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                   "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                   "-movflags", "+faststart", str(out)]
            name = f"VideoMasterPro_{quality}p.mp4"
        try:
            subprocess.run(cmd, capture_output=True, timeout=900, check=True)
        except Exception:
            flash("कन्वर्ज़न पूरा नहीं हुआ। छोटी या दूसरी वीडियो फ़ाइल आज़माएँ।")
            return redirect(url_for("home"))
        if not out.exists() or out.stat().st_size == 0:
            flash("आउटपुट फ़ाइल नहीं बन सकी।")
            return redirect(url_for("home"))
        return send_file(out, as_attachment=True, download_name=name)

@app.errorhandler(413)
def too_large(_):
    return "फ़ाइल अधिकतम 250 MB हो सकती है।", 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
