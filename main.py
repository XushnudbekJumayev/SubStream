import os
import shutil
import pysubs2
from fastapi import FastAPI, Request, File, UploadFile, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()

# Create a 'static' folder to store uploads
UPLOAD_DIR = "static"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Mount the static folder so the browser can access files via /static/filename
app.mount("/static", StaticFiles(directory=UPLOAD_DIR), name="static")

templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload", response_class=HTMLResponse)
async def handle_upload(
    request: Request,
    video: UploadFile = File(...),
    subtitle: UploadFile = File(...)
):
    # 1. Save Video File
    video_path = os.path.join(UPLOAD_DIR, video.filename)
    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(video.file, buffer)

    # 2. Save Subtitle and Convert to .vtt
    sub_filename = subtitle.filename
    temp_sub_path = os.path.join(UPLOAD_DIR, sub_filename)

    with open(temp_sub_path, "wb") as buffer:
        shutil.copyfileobj(subtitle.file, buffer)

    # Browser standard is VTT, so we convert SRT if needed
    vtt_filename = sub_filename.rsplit('.', 1)[0] + ".vtt"
    vtt_path = os.path.join(UPLOAD_DIR, vtt_filename)

    try:
        subs = pysubs2.load(temp_sub_path)
        subs.save(vtt_path)
    except Exception as e:
        print(f"Conversion error: {e}")

    # 3. Return the page with the video and subtitle URLs
    return templates.TemplateResponse("index.html", {
        "request": request,
        "video_url": f"/static/{video.filename}",
        "subtitle_url": f"/static/{vtt_filename}"
    })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
