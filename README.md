# 🛡️ SafeGuard-AI

SafeGuard-AI is a real-time AI-powered surveillance system that detects potential security threats using computer vision and automatically triggers cloud-based incident reporting.

## 🚀 Features
- Real-time object detection using YOLOv8
- Threat classification (knife, scissors, phone, etc.)
- AI-generated incident reports using Google Gemini
- Evidence storage in AWS S3
- Automated alerts via AWS SNS (Email)
- Cooldown-based alert throttling

## 🧠 Architecture
Camera → YOLOv8 → Threat Detection  
→ Gemini AI Analysis  
→ S3 Evidence Upload  
→ SNS Email Alert

## 🛠 Tech Stack
- Python
- OpenCV
- YOLOv8
- AWS (S3, SNS)
- Google Gemini AI

## ⚙️ Setup

```bash
git clone https://github.com/yourusername/SafeGuard-AI.git
cd SafeGuard-AI
pip install -r requirements.txt
