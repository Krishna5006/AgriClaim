# AgriClaim - Gemini-Only Setup Guide

## 🎯 Use Only Gemini API (No OpenAI Needed!)

This guide shows you how to run AgriClaim with **only a Gemini API key** - no OpenAI/ChatGPT key required!

---

## ✨ What Changed

**New Feature**: Gemini can now handle **both**:
1. ✅ **AI Conversation Extraction** (original feature)
2. ✅ **Voice Transcription** (new feature - replaces OpenAI Whisper)

You only need **ONE API key** from Google!

---

## 🔑 Step 1: Get Your Gemini API Key

1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key (looks like: `AIzaSy...`)

**Cost**: FREE tier includes 60 requests/minute!

---

## 📝 Step 2: Configure Your .env File

Open the file: `backend/.env`

```bash
# Set to live mode
AI_MODE=live

# Use Gemini for AI conversations
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Use Gemini for voice transcription (NEW!)
SPEECH_PROVIDER=gemini

# Weather is free (no key needed)
WEATHER_PROVIDER=open_meteo

# Leave OpenAI blank - not needed!
# OPENAI_API_KEY=
```

**Replace** `your_actual_gemini_api_key_here` with your real Gemini API key.

---

## 🚀 Step 3: Restart the Backend

```bash
# Stop the current backend (Ctrl+C in backend terminal)

# Navigate to backend
cd /Users/krishna/Desktop/ScalerXWisperFlow/backend

# Activate virtual environment
source venv/bin/activate

# Start backend with new config
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see in the logs:
```
INFO: Using Gemini AI provider (live mode)
INFO: Using Gemini speech provider (live mode)
```

---

## ✅ Step 4: Verify It's Working

### Check Configuration Status

```bash
curl http://localhost:8000/api/config/status
```

**Expected Response**:
```json
{
  "mode": "live",
  "app_env": "development",
  "providers": {
    "ai": "gemini",
    "speech": "gemini",
    "weather": "openmeteo"
  }
}
```

### Check Provider Health

```bash
curl http://localhost:8000/api/config/providers
```

**Expected Response**:
```json
{
  "ai": {
    "provider": "gemini",
    "configured": true,
    "available": true
  },
  "speech": {
    "provider": "gemini",
    "configured": true,
    "available": true
  },
  "weather": {
    "provider": "openmeteo",
    "configured": true,
    "available": true
  }
}
```

All should show `"available": true`! ✅

---

## 💰 Cost Analysis (Gemini Only)

### Gemini 1.5 Flash Pricing

| Task | Cost per Request | Usage |
|------|-----------------|--------|
| **Conversation Extraction** | $0.02-0.05 | Per farmer interaction |
| **Voice Transcription** | $0.01-0.02 | Per audio file (3-5 min) |
| **Total per Farmer** | $0.03-0.07 | Complete workflow |

### Free Tier
- **60 requests per minute**
- **1,500 requests per day**
- Perfect for development and testing!

### For 100 Farmers
- **Cost**: ~$3-7
- **Much cheaper** than using OpenAI Whisper separately!

---

## 🎤 How Gemini Transcription Works

Gemini 1.5 Flash has **multimodal capabilities** - it can process:
- Text ✅
- Images ✅
- Audio ✅ (NEW!)
- Video ✅

We use Gemini's audio understanding to transcribe farmer conversations directly, with support for:
- Multiple Indian languages (Hindi, Marathi, Telugu, etc.)
- Automatic context understanding (crop loss, insurance)
- High accuracy for agricultural terminology

---

## 🧪 Test Your Setup

### 1. Test Health Endpoint
```bash
curl http://localhost:8000/api/health
```

### 2. Test AI Provider
```bash
curl -X POST http://localhost:8000/api/conversation/extract \
  -H "Content-Type: application/json" \
  -d '{
    "text": "My name is Ramesh Kumar, phone 9876543210. I am from Nashik. My grape crop was damaged by hail storm on November 25th. 5 acres affected."
  }'
```

### 3. Check Logs
Look for these messages in the backend terminal:
```
INFO: Using Gemini AI provider (live mode)
INFO: Using Gemini speech provider (live mode)
```

---

## 🐛 Troubleshooting

### "GEMINI_API_KEY not configured"
- Check your `.env` file exists in `backend/.env`
- Make sure you replaced `your_actual_gemini_api_key_here` with your real key
- Restart the backend server

### "Invalid API key"
- Verify your key at https://makersuite.google.com/app/apikey
- Make sure there are no extra spaces or quotes around the key
- Key should start with `AIzaSy`

### "Quota exceeded"
- You've hit the free tier limit (60/min or 1500/day)
- Wait a bit or upgrade to paid tier
- Or switch back to demo mode: `AI_MODE=demo`

### Still Using Mock Provider
Check the backend logs. If you see:
```
WARNING: Live speech provider initialization failed
INFO: Using Mock speech provider (demo mode)
```

This means:
- Your `.env` file isn't in the right place (should be `backend/.env`)
- Or API key is invalid
- Or you forgot to set `AI_MODE=live`

---

## 📊 Comparison: Before vs After

### Before (Required 2 API Keys)
- ❌ Gemini API key (for conversation)
- ❌ OpenAI API key (for voice)
- 💰 Cost: ~$0.04-0.08 per farmer

### After (Only 1 API Key!)
- ✅ Gemini API key (for BOTH conversation AND voice)
- ✅ No OpenAI key needed
- 💰 Cost: ~$0.03-0.07 per farmer
- 🎉 **Simpler setup + Lower cost!**

---

## 🎯 Quick Start Checklist

- [ ] Get Gemini API key from https://makersuite.google.com/app/apikey
- [ ] Edit `backend/.env` file
- [ ] Set `AI_MODE=live`
- [ ] Set `SPEECH_PROVIDER=gemini`
- [ ] Paste your Gemini API key
- [ ] Save the file
- [ ] Restart backend server
- [ ] Check logs for "Using Gemini" messages
- [ ] Test with curl commands
- [ ] Open http://localhost:5173 and try it!

---

## 📚 Additional Resources

- **Gemini API Docs**: https://ai.google.dev/docs
- **Gemini Pricing**: https://ai.google.dev/pricing
- **AgriClaim Docs**: See README.md and QUICK_START.md

---

## 🎉 You're All Set!

With just your Gemini API key, you now have:
- ✅ Real AI-powered conversation extraction
- ✅ Real voice transcription (multiple languages)
- ✅ Real weather data
- ✅ Full AgriClaim functionality

**No OpenAI account needed!** 🚀

Open http://localhost:5173 and start testing with real AI!
