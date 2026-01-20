<div align="center">
<img width="1200" height="475" alt="GHBanner" src="https://github.com/user-attachments/assets/0aa67016-6eaf-458a-adb2-6e31a0763ed6" />
</div>

# Lumina Festival - AI Chat Integration with ZhipuAI

This contains everything you need to run the Lumina Festival app locally with AI chat functionality.

View your app in AI Studio: https://ai.studio/apps/bundled/lumina

## 🚀 Quick Start

**Prerequisites:** Node.js + Python 3.8+

### Frontend (React)

1. Install dependencies:
   ```bash
   npm install
   ```

2. Run the app:
   ```bash
   npm run dev
   ```
   (Frontend runs on http://localhost:3000)

### Backend (Flask + ZhipuAI)

1. Navigate to backend directory:
   ```bash
   cd backend
   ```

2. Create `.env` file:
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and add your ZhipuAI API key:
   ```env
   ZHIPUAI_API_KEY=your_actual_api_key_here
   ```

   Get your API key at: https://open.bigmodel.cn/

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run Flask server:
   ```bash
   python app.py
   ```
   (Backend runs on http://localhost:5000)

## 📦 Production Build

### Frontend
```bash
npm run build
npm run preview
```

### Backend
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 🎯 Features

- ✅ AI Chat with ZhipuAI (GLM-4-Flash model)
- ✅ Custom chat persona "LUMI" - festival concierge
- ✅ Festival information and ticket inquiries
- ✅ Responsive design with custom cursor
- ✅ Smooth animations and transitions

## 🔧 Configuration

- **Frontend**: Edit `.env.local` to change API endpoint
- **Backend**: Edit `backend/.env` to configure ZhipuAI API key
- **Persona**: Edit `backend/app.py` to customize LUMI's system prompt
