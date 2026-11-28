# Live Mode Setup Guide
## Configuring API Keys for Production Use

AgriClaim works in **Demo Mode** by default (no API keys required). To enable **Live Mode** with real AI and speech transcription, follow this guide.

---

## 🎯 Overview

**Demo Mode (Default):**
- ✅ Works immediately without any API keys
- ✅ Uses pattern-based mock AI
- ✅ Uses pre-recorded demo transcripts
- ✅ Perfect for hackathons, demos, and testing
- ⚠️ Limited extraction accuracy
- ⚠️ No real voice transcription

**Live Mode (Requires API Keys):**
- 🚀 Real AI-powered incident extraction with Google Gemini
- 🚀 Real voice transcription with OpenAI Whisper
- 🚀 High accuracy multilingual support (Hindi/English)
- 💰 Requires API credits (see costs below)

---

## 📋 Prerequisites

1. **Google Gemini API Key** (for AI extraction)
   - Required for: Extracting incident data from farmer statements
   - Free tier: Available
   - Cost: Very low (Gemini 1.5 Flash is cheap)

2. **OpenAI API Key** (for speech transcription)
   - Required for: Converting voice to text
   - Free tier: $5 credit for new accounts
   - Cost: ~$0.006 per minute of audio

---

## 🔑 Step 1: Get API Keys

### Option A: Google Gemini (Recommended for AI)

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Get API Key"** or **"Create API Key"**
4. Copy the API key (starts with `AIza...`)

**Pricing:**
- Gemini 1.5 Flash: **FREE** up to 15 requests/minute
- Gemini 1.5 Pro: $0.00025 per 1K characters input
- Perfect for AgriClaim use case

### Option B: OpenAI (Required for Whisper)

1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign up or log in
3. Click **"Create new secret key"**
4. Copy the API key (starts with `sk-...`)

**Pricing:**
- Whisper API: **$0.006 per minute** of audio
- Example: 100 farmers × 2 minutes each = $1.20
- New accounts get $5 free credit

---

## ⚙️ Step 2: Configure Environment

### Method 1: Using .env File (Recommended)

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a `.env` file (or copy from `.env.example`):
   ```bash
   cp .env.example .env
   ```

3. Edit `.env` and add your API keys:
   ```env
   # AI Mode
   AI_MODE=live  # Change from "demo" to "live"
   
   # Google Gemini API Key
   LLM_PROVIDER=gemini
   GEMINI_API_KEY=AIzaSyC-YourActualKeyHere
   
   # OpenAI API Key (for Whisper)
   OPENAI_API_KEY=sk-YourActualKeyHere
   
   # Other settings (optional)
   WEATHER_PROVIDER=open_meteo
   DATABASE_URL=sqlite:///./data/agriclaim.db
   ```

4. Save the file

### Method 2: Using Environment Variables

Set environment variables directly:

```bash
# Linux/macOS
export AI_MODE=live
export GEMINI_API_KEY="AIzaSyC-YourKeyHere"
export OPENAI_API_KEY="sk-YourKeyHere"

# Windows (PowerShell)
$env:AI_MODE="live"
$env:GEMINI_API_KEY="AIzaSyC-YourKeyHere"
$env:OPENAI_API_KEY="sk-YourKeyHere"
```

---

## 🚀 Step 3: Restart Application

After configuring API keys, restart the backend:

```bash
# Stop the current server (Ctrl+C)

# Restart
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Check the startup logs:**
```
INFO - Mode: live                    ← Should show "live" not "demo"
INFO - LLM Provider: gemini
INFO - Using Gemini AI provider (live mode)
INFO - Using Whisper speech provider (live mode)
```

---

## ✅ Step 4: Verify Live Mode

### Check Mode Status:
```bash
curl http://localhost:8000/api/config/mode | python3 -m json.tool
```

**Expected Output:**
```json
{
    "current_mode": "live",
    "can_use_live_ai": true,
    "can_use_live_speech": true,
    "llm_provider": "gemini",
    "warnings": []
}
```

### Check Provider Status:
```bash
curl http://localhost:8000/api/config/providers | python3 -m json.tool
```

Look for:
```json
{
    "ai_providers": {
        "gemini": {
            "configured": true,    ← Should be true
            "active": true         ← Should be true
        }
    },
    "speech_providers": {
        "whisper": {
            "configured": true,    ← Should be true
            "active": true         ← Should be true
        }
    }
}
```

---

## 🧪 Step 5: Test Live Mode

### Test Speech Transcription:

Create a test audio file or use the conversation API:

```bash
# This will use real Whisper API
curl -X POST http://localhost:8000/api/incidents/1/conversation \
  -H "Content-Type: application/json" \
  -d '{
    "audio_base64": "...",  # Base64 encoded audio
    "mime_type": "audio/webm"
  }'
```

### Test AI Extraction:

The response will use real Gemini AI instead of pattern matching:

```json
{
  "incident_type": "hailstorm",
  "extraction_confidence": 0.92,  ← Higher confidence
  "ai_provider": "gemini"
}
```

---

## 🔄 Switching Modes at Runtime

You can toggle modes without restarting:

### Switch to Live Mode:
```bash
curl -X POST http://localhost:8000/api/config/mode/toggle \
  -H "Content-Type: application/json" \
  -d '{"mode": "live"}'
```

### Switch to Demo Mode:
```bash
curl -X POST http://localhost:8000/api/config/mode/toggle \
  -H "Content-Type: application/json" \
  -d '{"mode": "demo"}'
```

**Note:** Runtime mode changes are **temporary** and revert to `.env` setting on restart.

---

## 💰 Cost Estimation

For a typical PMFBY claim submission:

| Component | Usage | Cost |
|-----------|-------|------|
| **Whisper Transcription** | 2 minutes of audio | $0.012 |
| **Gemini Extraction** | 3-5 API calls × 500 chars | FREE* |
| **Weather Data** | Open-Meteo API | FREE |
| **Total per claim** | | **~$0.01** |

*Gemini 1.5 Flash is free up to 15 req/min

**For 1,000 claims per day:**
- Whisper: ~$12/day
- Gemini: FREE (within rate limits)
- **Total: ~$12/day or $360/month**

---

## 🛡️ Security Best Practices

1. **Never commit API keys to Git:**
   - `.env` is in `.gitignore` by default
   - Always use environment variables in production

2. **Rotate keys regularly:**
   - OpenAI: Regenerate keys every 90 days
   - Gemini: Rotate keys periodically

3. **Use API key restrictions:**
   - Gemini: Restrict by IP address in Google Cloud Console
   - OpenAI: Set usage limits in dashboard

4. **Monitor usage:**
   - OpenAI: Check [usage dashboard](https://platform.openai.com/usage)
   - Gemini: Monitor in [Google Cloud Console](https://console.cloud.google.com)

5. **Set rate limits:**
   - Configure `MAX_REQUESTS_PER_MINUTE` in `.env`
   - Use API key quotas to prevent abuse

---

## 🐛 Troubleshooting

### "Cannot enable live mode: No API keys configured"

**Solution:** Add API keys to `.env` file:
```env
GEMINI_API_KEY=AIzaSyC...
OPENAI_API_KEY=sk-...
```

### "Whisper provider initialization failed"

**Possible causes:**
- Missing or invalid OpenAI API key
- Insufficient API credits
- Network connectivity issue

**Solution:**
1. Verify API key: `echo $OPENAI_API_KEY`
2. Check credits: https://platform.openai.com/usage
3. Test connection: `curl https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY"`

### "Gemini API error: 429 Resource Exhausted"

**Cause:** Rate limit exceeded (15 requests/minute for free tier)

**Solution:**
- Wait 60 seconds
- Upgrade to paid tier for higher limits
- Implement request queuing

### "Falling back to mock provider"

**Cause:** Live mode requested but initialization failed

**Check:**
1. API keys are correctly set
2. No typos in environment variables
3. API keys have not expired
4. Network can reach API endpoints

---

## 📊 Monitoring Live Mode

### Check Real-Time Status:
```bash
curl http://localhost:8000/api/config/health/detailed
```

### View Logs:
```bash
# Backend logs show which provider is active
tail -f backend.log | grep "provider"
```

Look for:
```
INFO - Using Gemini AI provider (live mode)
INFO - Using Whisper speech provider (live mode)
INFO - Using Mock AI provider (demo mode)  ← Falls back if keys missing
```

---

## 🎓 Summary

| Feature | Demo Mode | Live Mode |
|---------|-----------|-----------|
| **API Keys Required** | ❌ None | ✅ Gemini + OpenAI |
| **Accuracy** | 🟡 Basic | 🟢 High |
| **Voice Recognition** | ❌ Demo only | ✅ Real multilingual |
| **Cost** | 💚 $0 | 💛 ~$0.01/claim |
| **Setup Time** | ⚡ 0 minutes | ⏱️ 10 minutes |
| **Best For** | Demos, testing | Production |

---

## 📞 Support

If you encounter issues:

1. Check application logs
2. Verify API key configuration
3. Test API keys directly with provider dashboards
4. Review this guide again
5. Check GitHub issues: https://github.com/Krishna5006/AgriClaim/issues

---

**Updated:** 2026-11-28  
**Version:** Phase 5 - Live AI Integration
