# Video Master Pro — V1

A responsive Flask web app for converting user-provided video files and opening user-pasted video URLs.

## What works
- Mobile/desktop responsive UI
- Paste a YouTube/Facebook/other URL and open that page in a new tab
- Upload a video file you own or are authorized to process
- Convert to MP4 at 360p/480p/720p/1080p/2160p, constrained by source dimensions
- Extract MP3 audio at 192 kbps

## What intentionally does not work
This app does not download media directly from YouTube, Facebook, or arbitrary third-party share URLs. Use the platform's official download/export option where available. It does not bypass DRM, logins, paywalls, or access controls.

## Deploy free on Render
1. Create a GitHub account and a new repository.
2. Upload the contents of this folder to the repository (not the ZIP itself).
3. In Render, choose **New → Blueprint** and connect that GitHub repository.
4. Render reads `render.yaml`; choose the free plan and deploy.
5. Open the generated `onrender.com` address.

The first build can take several minutes because FFmpeg is installed in the container.

## Local Windows test
Install Python 3.10+ and FFmpeg, then in this folder:

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py app.py
```
Open http://127.0.0.1:5000

## Free-hosting limitations / security
Free hosting has resource, execution-time, sleep, and ephemeral-storage limits. Uploaded files are processed in a temporary directory and are not kept as a user library. This starter is not designed for high traffic or sensitive/private videos. Before commercial/public scale, add authentication, rate limits, quotas, upload scanning, monitoring, and a production security review.
