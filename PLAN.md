# Virtual AI Booth - Quick Demo Plan

## Overview
Create a quick demo of an interactive photo/video booth using Alibaba Cloud's AI models that generates:
1. **Polaroid-style photos** with a person + Qwen mascot
2. **Short video clips** of person-mascot interaction
3. **QR code** for users to scan and download outputs

## Visual Reference
Based on your sketch:
- Person silhouette on the left
- Qwen capybara mascot on the right
- Polaroid frame format
- Bottom section with Alibaba Cloud logo (orange) and Qwen logo (blue)

## Technical Architecture

### Tech Stack (Simple & Fast)
- **Backend:** Python + FastAPI (single service)
- **Frontend:** Simple HTML/JS (no framework needed for demo)
- **AI Services:** Alibaba Cloud DashScope (Qwen APIs)
- **Image Processing:** Pillow for composition
- **Video:** FFmpeg for simple animations
- **Storage:** Local `./assets/` folder (can upgrade to OSS later)
- **QR Code:** `qrcode` Python library

### Core Components

**1. Image Generation Pipeline**
- Capture user photo (webcam or upload)
- Composite person + mascot using Pillow
- Generate polaroid frame with logos
- Save to `./assets/photos/`

**2. Video Generation Pipeline**
- Create short clip (3-5 seconds) with simple pan/zoom effect
- Save to `./assets/videos/`

**3. Web Interface**
- Single-page app
- Camera capture / file upload
- Real-time preview
- QR code display for download

**4. Asset Storage**
- `./assets/photos/` - generated polaroid images
- `./assets/videos/` - generated video clips
- Each asset gets a unique ID
- QR code links to download endpoint

## Implementation Phases

### Phase 1: Setup (Day 1)
- [ ] Project structure with FastAPI
- [ ] Configure Alibaba Cloud credentials
- [ ] Basic HTML frontend
- [ ] Asset storage folder

### Phase 2: Image Generation (Day 2-3)
- [ ] Integrate Qwen APIs
- [ ] Build polaroid compositing
- [ ] Logo placement
- [ ] Test output quality

### Phase 3: Video + QR Code (Day 4-5)
- [ ] Simple video generation
- [ ] QR code generation
- [ ] Download endpoint
- [ ] Full flow test

### Phase 4: Demo Ready (Day 6-7)
- [ ] Polish UI
- [ ] Error handling
- [ ] Deploy locally or to cloud
- [ ] Demo walkthrough

## Features
- [x] Photo capture/upload
- [x] Polaroid generation with mascots + logos
- [x] Short video clip
- [x] QR code for download
- [x] Asset storage (local folder)

## Open Questions
1. **API Selection:** Which Alibaba Cloud APIs do you have access to?
2. **Storage:** Local folder OK for demo, or prefer Alibaba Cloud OSS?

## Next Steps
1. Confirm Alibaba Cloud API access
2. Start Phase 1 implementation
