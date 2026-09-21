"""
Qwen AI Booth - Quick Demo
Virtual photo/video booth with polaroid generation and QR code sharing
"""

import os
import uuid
import base64
import io
import asyncio
import httpx
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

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
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

# Qwen-VL API endpoint for image understanding
QWEN_VL_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"

# Wanx API endpoint for image generation
WANX_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis"


class BoothRequest(BaseModel):
    image_base64: str
    mode: str = "photo"  # "photo" or "video"


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/generate")
async def generate_booth(request: BoothRequest):
    """Generate polaroid photo or video with person + Qwen mascot using AI"""

    if not DASHSCOPE_API_KEY:
        return JSONResponse(
            status_code=500,
            content={"error": "DASHSCOPE_API_KEY not configured"}
        )

    try:
        asset_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if request.mode == "photo":
            # Step 1: Use Qwen-VL + Wanx to generate photo of person + mascot
            generated_image = await generate_image_with_ai(
                request.image_base64,
                "A photo of a person standing next to a cute cartoon capybara mascot, clean simple background, professional photography style"
            )

            if not generated_image:
                return JSONResponse(
                    status_code=500,
                    content={"error": "Failed to generate image from AI model"}
                )

            # Step 2: Add polaroid frame and logos
            output_path = PHOTOS_DIR / f"{timestamp}_{asset_id}.png"
            polaroid = create_polaroid_frame(generated_image)
            polaroid.save(output_path, "PNG")

            return JSONResponse(content={
                "success": True,
                "asset_id": asset_id,
                "type": "photo",
                "url": f"/api/download/photo/{timestamp}_{asset_id}.png",
                "qr_code": f"/api/qr/{timestamp}_{asset_id}.png"
            })
        else:
            # Video mode - placeholder for Wan model integration
            return JSONResponse(content={
                "success": True,
                "asset_id": asset_id,
                "type": "video",
                "url": f"/api/download/video/{timestamp}_{asset_id}.mp4",
                "qr_code": f"/api/qr/{timestamp}_{asset_id}.mp4",
                "message": "Video generation with Wan model coming soon"
            })

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


async def generate_image_with_ai(user_image_base64: str, prompt: str) -> Image.Image:
    """
    Use Qwen-VL to understand the user image, then Wanx to generate the final image

    Two-step process:
    1. Qwen-VL analyzes user photo to extract person description
    2. Wanx generates new image with person + Qwen mascot together
    """

    headers = {
        "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
        "Content-Type": "application/json"
    }

    # Step 1: Use Qwen-VL to analyze the user image
    # Extract description of the person for better generation
    vl_payload = {
        "model": "qwen-vl-max",
        "input": {
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "image": user_image_base64
                        },
                        {
                            "text": "Describe this person's appearance in detail (gender, approximate age, hair color, clothing style, pose). Keep it concise, 2-3 sentences."
                        }
                    ]
                }
            ]
        },
        "parameters": {
            "result_format": "message"
        }
    }

    person_description = ""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            vl_response = await client.post(QWEN_VL_URL, json=vl_payload, headers=headers)
            vl_response.raise_for_status()
            vl_result = vl_response.json()

            if vl_result.get("output") and vl_result["output"].get("choices"):
                person_description = vl_result["output"]["choices"][0]["message"]["content"][0]["text"]
                print(f"Qwen-VL analysis: {person_description}")
    except Exception as e:
        print(f"Qwen-VL analysis failed (continuing anyway): {e}")
        person_description = "a person"

    # Step 2: Use Wanx to generate the final image
    # Combine user photo as reference + mascot + description
    mascot_path = Path("qwen_mascot.png")
    if mascot_path.exists():
        with open(mascot_path, "rb") as f:
            mascot_base64 = base64.b64encode(f.read()).decode()
    else:
        mascot_base64 = ""

    # Enhanced prompt with person description
    enhanced_prompt = f"""A professional photo of {person_description} standing next to a cute brown capybara mascot wearing a white t-shirt with 'Qwen' logo. 
They are posing together like taking a selfie, friendly atmosphere, clean simple light background, high quality photography, natural lighting."""

    wanx_payload = {
        "model": "wanx-v1",
        "input": {
            "prompt": enhanced_prompt,
            "negative_prompt": "blurry, low quality, distorted, ugly, deformed",
            "ref_img": user_image_base64.split(",")[1] if "," in user_image_base64 else user_image_base64,
        },
        "parameters": {
            "style": "<auto>",
            "size": "1024*1024",
            "n": 1
        }
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        wanx_response = await client.post(WANX_URL, json=wanx_payload, headers=headers)
        wanx_response.raise_for_status()
        wanx_result = wanx_response.json()

        # Wanx returns async task - need to poll for result
        if wanx_result.get("output") and wanx_result["output"].get("task_id"):
            task_id = wanx_result["output"]["task_id"]

            # Poll for task completion
            for _ in range(30):  # Max 30 polls (60 seconds)
                await asyncio.sleep(2)

                task_url = f"https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}"
                task_response = await client.get(task_url, headers=headers)
                task_result = task_response.json()

                if task_result.get("output") and task_result["output"].get("results"):
                    image_url = task_result["output"]["results"][0]["url"]
                    async with httpx.AsyncClient() as img_client:
                        img_response = await img_client.get(image_url)
                        return Image.open(io.BytesIO(img_response.content)).convert("RGBA")

                if task_result.get("output") and task_result["output"].get("task_status") == "FAILED":
                    raise Exception(f"Image generation failed: {task_result['output'].get('message', 'Unknown error')}")

            raise Exception("Image generation timed out")

        # Direct response (if not async)
        if wanx_result.get("output") and wanx_result["output"].get("results"):
            image_url = wanx_result["output"]["results"][0]["url"]
            async with httpx.AsyncClient() as img_client:
                img_response = await img_client.get(image_url)
                return Image.open(io.BytesIO(img_response.content)).convert("RGBA")

    return None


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


def create_polaroid_frame(generated_image: Image.Image) -> Image.Image:
    """Add polaroid frame and logos to AI-generated image"""

    # Load logos
    alibaba_logo_path = Path("alibaba_cloud_logo.png")
    qwen_logo_path = Path("qwen_logo.jpg")

    # Resize generated image to fit polaroid photo area
    photo_width = 600
    photo_height = 500
    generated_image = generated_image.resize((photo_width, photo_height), Image.Resampling.LANCZOS)

    # Create polaroid canvas
    polaroid_width = 700
    polaroid_height = 750  # Extra space for bottom section
    polaroid = Image.new("RGBA", (polaroid_width, polaroid_height), (255, 255, 255, 255))

    # Draw black border like polaroid
    border_x, border_y = 40, 40
    border_w, border_h = 620, 520
    draw = ImageDraw.Draw(polaroid)
    draw.rectangle([border_x, border_y, border_x + border_w, border_y + border_h], fill="black")

    # Paste generated image (with small inset for border effect)
    polaroid.paste(generated_image, (50, 50), generated_image)

    # Bottom white section for logos
    bottom_y = 590

    # Load and paste Alibaba Cloud logo
    if alibaba_logo_path.exists():
        alibaba_logo = Image.open(alibaba_logo_path).convert("RGBA")
        alibaba_logo = alibaba_logo.resize((180, 60), Image.Resampling.LANCZOS)
        polaroid.paste(alibaba_logo, (80, bottom_y + 20), alibaba_logo)

    # Load and paste Qwen logo
    if qwen_logo_path.exists():
        qwen_logo = Image.open(qwen_logo_path).convert("RGBA")
        qwen_logo = qwen_logo.resize((140, 50), Image.Resampling.LANCZOS)
        polaroid.paste(qwen_logo, (480, bottom_y + 25), qwen_logo)

    return polaroid


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
