# DashScope API Integration Guide

## Image Generation Models Available

The `generate_image_with_ai()` function in `app.py` needs to be configured based on which DashScope model you want to use.

### Option 1: Wanx (wanx-v1)
**Best for:** Generating images from text prompts with reference images

```python
# Update the payload in generate_image_with_ai():
payload = {
    "model": "wanx-v1",
    "input": {
        "prompt": prompt,
        "negative_prompt": "",
        "ref_img": user_image_base64.split(",")[1],  # Main reference
    },
    "parameters": {
        "style": "<auto>",
        "size": "1024*1024",
        "n": 1
    }
}
```

### Option 2: Qwen-VL + Image Generation Pipeline
**Best for:** Understanding the scene and generating contextually appropriate images

1. First use Qwen-VL to analyze the user photo
2. Then generate image based on the analysis

### Option 3: Image Editing Model
**Best for:** Adding mascot to existing photo while preserving person's likeness

Check your DashScope console for available image editing models.

## API Endpoint

Base URL: `https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis`

Authentication: `Authorization: Bearer {DASHSCOPE_API_KEY}`

## Testing the Integration

Once you decide on the model, update the `generate_image_with_ai()` function and test with:

```bash
source venv/bin/activate
export DASHSCOPE_API_KEY="your-key-here"
python app.py
```

Then visit http://localhost:8000 and upload a test image.

## Current Status

The code is structured to:
1. Receive user photo from frontend
2. Call DashScope API with user photo + prompt
3. Generate AI image of person + mascot together
4. Add polaroid frame with logos
5. Return result with QR code

You need to:
- Confirm which DashScope model you want to use
- Update the API payload structure accordingly
- Test with your API key
