"""
Qwen AI Booth - Quick Demo
Virtual photo/video booth with polaroid generation and QR code sharing
"""

import os
import uuid
import base64
import io
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

import dashscope
from dashscope import MultiModalConversation, Generation
from PIL import Image, ImageDraw, ImageFont
import qrcode

app = FastAPI(title="Qwen AI Booth")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Asset storage
ASSETS_DIR = Path("assets")
PHOTOS_DIR = ASSETS_DIR / "photos"
VIDEOS_DIR = ASSETS_DIR / "videos"
PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
VIDEOS_DIR.mkdir(parents=True, exist_ok=True)

# DashScope API key (set via environment variable)
dashscope.api_key = os.getenv("DASHSCOPE_API_KEY", "")


class BoothRequest(BaseModel):
    image_base64: str
    mode: str = "photo"  # "photo" or "video"


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/generate")
async def generate_booth(request: BoothRequest):
    """Generate polaroid photo or video with person + Qwen mascot"""
    
    if not dashscope.api_key:
        return JSONResponse(
            status_code=500,
            content={"error": "DASHSCOPE_API_KEY not configured"}
        )
    
    try:
        # Decode uploaded image
        image_data = base64.b64decode(request.image_base64.split(",")[1])
        user_image = Image.open(io.BytesIO(image_data)).convert("RGBA")
        
        # Generate polaroid
        asset_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if request.mode == "photo":
            output_path = PHOTOS_DIR / f"{timestamp}_{asset_id}.png"
            polaroid = create_polaroid(user_image)
            polaroid.save(output_path, "PNG")
            
            return JSONResponse(content={
                "success": True,
                "asset_id": asset_id,
                "type": "photo",
                "url": f"/api/download/photo/{timestamp}_{asset_id}.png",
                "qr_code": f"/api/qr/{timestamp}_{asset_id}.png"
            })
        else:
            # Video mode - for now, return placeholder
            output_path = VIDEOS_DIR / f"{timestamp}_{asset_id}.mp4"
            # TODO: Implement video generation with Wan model
            return JSONResponse(content={
                "success": True,
                "asset_id": asset_id,
                "type": "video",
                "url": f"/api/download/video/{timestamp}_{asset_id}.mp4",
                "qr_code": f"/api/qr/{timestamp}_{asset_id}.mp4",
                "message": "Video generation coming soon"
            })
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


@app.get("/api/download/photo/{filename}")
async def download_photo(filename: str):
    filepath = PHOTOS_DIR / filename
    if filepath.exists():
        return FileResponse(filepath, media_type="image/png")
    return JSONResponse(status_code=404, content={"error": "File not found"})


@app.get("/api/download/video/{filename}")
async def download_video(filename: str):
    filepath = VIDEOS_DIR / filename
    if filepath.exists():
        return FileResponse(filepath, media_type="video/mp4")
    return JSONResponse(status_code=404, content={"error": "File not found"})


@app.get("/api/qr/{filename}")
async def generate_qr(filename: str):
    """Generate QR code for asset download"""
    base_url = os.getenv("BASE_URL", "http://localhost:8000")
    if filename.endswith(".png"):
        download_url = f"{base_url}/api/download/photo/{filename}"
    else:
        download_url = f"{base_url}/api/download/video/{filename}"
    
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(download_url)
    qr.make(fit=True)
    
    qr_image = qr.make_image(fill_color="black", back_color="white")
    
    buffer = io.BytesIO()
    qr_image.save(buffer, format="PNG")
    buffer.seek(0)
    
    return Response(content=buffer.read(), media_type="image/png")


def create_polaroid(user_image: Image.Image) -> Image.Image:
    """Create polaroid-style image with person + Qwen mascot"""
    
    # Load assets
    mascot_path = Path("qwen_mascot.png")
    alibaba_logo_path = Path("alibaba_cloud_logo.png")
    qwen_logo_path = Path("qwen_logo.jpg")
    
    # Resize user image
    user_image = user_image.resize((400, 500), Image.Resampling.LANCZOS)
    
    # Load mascot
    if mascot_path.exists():
        mascot = Image.open(mascot_path).convert("RGBA")
        mascot = mascot.resize((200, 300), Image.Resampling.LANCZOS)
    else:
        # Create placeholder
        mascot = Image.new("RGBA", (200, 300), (200, 150, 100, 255))
    
    # Create polaroid canvas
    polaroid_width = 700
    polaroid_height = 800  # Extra space for bottom section
    polaroid = Image.new("RGBA", (polaroid_width, polaroid_height), (255, 255, 255, 255))
    
    # Draw photo area (black border like polaroid)
    photo_x, photo_y = 50, 50
    photo_w, photo_h = 600, 500
    
    # Paste user image
    polaroid.paste(user_image, (photo_x, photo_y), user_image)
    
    # Paste mascot (right side)
    mascot_x = photo_x + photo_w - 220
    mascot_y = photo_y + 150
    polaroid.paste(mascot, (mascot_x, mascot_y), mascot)
    
    # Bottom white section for logos
    bottom_y = 570
    
    # Load and paste Alibaba Cloud logo
    if alibaba_logo_path.exists():
        alibaba_logo = Image.open(alibaba_logo_path).convert("RGBA")
        alibaba_logo = alibaba_logo.resize((180, 60), Image.Resampling.LANCZOS)
        polaroid.paste(alibaba_logo, (80, bottom_y + 30), alibaba_logo)
    
    # Load and paste Qwen logo
    if qwen_logo_path.exists():
        qwen_logo = Image.open(qwen_logo_path).convert("RGBA")
        qwen_logo = qwen_logo.resize((140, 50), Image.Resampling.LANCZOS)
        polaroid.paste(qwen_logo, (480, bottom_y + 35), qwen_logo)
    
    return polaroid


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
