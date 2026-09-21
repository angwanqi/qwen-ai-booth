# Qwen AI Booth

A virtual photo/video booth that creates polaroid-style photos with the Qwen mascot, powered by Alibaba Cloud AI models.

## Quick Start

### 1. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your API key

```bash
export DASHSCOPE_API_KEY="your-alibaba-cloud-api-key"
```

### 4. Run the app

```bash
python app.py
```

Open http://localhost:8000 in your browser.

## Features

- 📸 **Photo mode**: Generate polaroid-style photos with person + Qwen mascot
- 🎥 **Video mode**: Generate short video clips (coming soon)
- 📱 **QR code**: Scan to download generated assets
- 💾 **Local storage**: Assets saved to `./assets/` folder

## Project Structure

```
qwen-ai-booth/
├── app.py              # FastAPI backend
├── templates/
│   ── index.html      # Frontend
├── assets/
│   ├── photos/         # Generated polaroids
│   └── videos/         # Generated videos
├── static/             # Static files
├── qwen_mascot.png     # Qwen mascot image
├── alibaba_cloud_logo.png
├── qwen_logo.jpg
└── requirements.txt
```

## Cloud Deployment (TODO)

- [ ] Switch to Alibaba Cloud OSS for asset storage
- [ ] Deploy to Alibaba Cloud Function Compute or ECS
- [ ] Add user session management
- [ ] Implement video generation with Wan model
