# AgriClaim - Voice-First Crop Loss Intimation Assistant

> **A hackathon prototype helping Indian farmers document crop damage and prepare insurance claim evidence packages within the critical 72-hour window.**

[![Demo Mode](https://img.shields.io/badge/Demo_Mode-Ready-green)](https://github.com/Krishna5006/AgriClaim)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue)](https://github.com/Krishna5006/AgriClaim)
[![License](https://img.shields.io/badge/License-MIT-yellow)](https://github.com/Krishna5006/AgriClaim/blob/main/LICENSE)

---

## 🌾 Problem Statement

Under schemes like PMFBY (Pradhan Mantri Fasal Bima Yojana), Indian farmers have only **72 hours** to report crop losses to their insurance providers. The process requires:

- Detailed incident documentation
- Photographic evidence of crop damage
- GPS coordinates of affected fields
- Weather corroboration
- Proper formatting and submission

**Challenges farmers face:**
- Limited digital literacy
- Language barriers (forms often in English)
- No guidance on what evidence to collect
- Complex paperwork and unclear processes
- Missing the critical 72-hour deadline

---

## 💡 Solution

**AgriClaim** is a voice-first mobile and web application that:

1. **Listens** - Farmers speak naturally in Hindi/English about crop damage
2. **Understands** - AI extracts incident details from conversational speech
3. **Guides** - Interactive prompts ensure all required information is captured
4. **Captures** - Camera interface for damage photos with GPS tagging
5. **Verifies** - Automatic weather lookup to corroborate incident conditions
6. **Tracks** - Real-time 72-hour deadline countdown
7. **Generates** - Professional PDF evidence package ready for submission
8. **Assists** - Clear instructions on official reporting channels

**AgriClaim is NOT:**
- An official claim filing system
- A guarantee of claim approval
- A replacement for authorized insurance assessors

---

## ✨ Features

### Core Features
- ✅ **Voice-First Interface** - Speak in Hindi or English, no typing required
- ✅ **Demo Mode** - Works without any API keys (perfect for testing)
- ✅ **Live AI Mode** - Optional Gemini/Whisper integration with real transcription
- ✅ **Camera Evidence** - Capture crop damage photos with categories
- ✅ **GPS Location** - Automatic coordinates with graceful permission handling
- ✅ **Weather Verification** - Free Open-Meteo API integration (no key required)
- ✅ **72-Hour Countdown** - Real-time deadline tracking with status indicators
- ✅ **Evidence Checklist** - Track completion percentage
- ✅ **PDF Report Generation** - Downloadable evidence package with Hindi text support
- ✅ **Offline Support** - Local persistence with sync when online (Dexie.js)
- ✅ **Mobile-First Design** - Responsive UI optimized for smartphones
- ✅ **Security Hardened** - No API keys in frontend, file validation, security headers

### Demo Mode Features
- Pre-configured hailstorm scenario
- Realistic mock AI responses
- Simulated weather data (clearly labeled)
- One-click demo walkthrough
- **Zero external dependencies**

---

## 🏗️ Architecture

```mermaid
graph TB
    subgraph Browser
        UI[React + Vite SPA]
        IDB[(Dexie IndexedDB)]
        MR[MediaRecorder API]
        CAM[Camera API]
        GEO[Geolocation API]
    end

    subgraph "Nginx Container [:80]"
        NX[Nginx Reverse Proxy]
    end

    subgraph "Backend Container [:8000 internal]"
        API[FastAPI]
        subgraph Services
            SVC_AI[AI Service]
            SVC_SP[Speech Service]
            SVC_WX[Weather Service]
            SVC_EV[Evidence Service]
            SVC_RP[Report Service]
        end
        subgraph Providers
            MOCK_AI[MockAIProvider]
            GEMINI[GeminiAIProvider]
            MOCK_SP[MockSpeechProvider]
            WHISPER[WhisperSpeechProvider]
            MOCK_WX[MockWeatherProvider]
            OM[OpenMeteoProvider]
        end
        DB[(SQLite)]
    end

    subgraph External
        GEMINI_API[Gemini API]
        WHISPER_API[OpenAI Whisper]
        OPENMETEO[Open-Meteo Archive API]
    end

    UI --> NX
    NX -->|/api/*| API
    UI <-->|offline queue| IDB
    MR -->|audio blob| UI
    CAM -->|photo blob| UI
    GEO -->|coordinates| UI

    API --> SVC_AI
    API --> SVC_SP
    API --> SVC_WX
    API --> SVC_EV
    API --> SVC_RP
    
    SVC_AI --> MOCK_AI
    SVC_AI -.->|live mode| GEMINI
    SVC_SP --> MOCK_SP
    SVC_SP -.->|live mode| WHISPER
    SVC_WX --> MOCK_WX
    SVC_WX --> OM

    GEMINI -.->|live AI mode| GEMINI_API
    WHISPER -.->|live AI mode| WHISPER_API
    OM -->|free, no key| OPENMETEO

    API --> DB
```

---

## 🚀 Quick Start

### Prerequisites

- **Docker** and **Docker Compose** installed
- That's it! No Node.js, Python, or API keys required for demo mode.

### One-Command Startup

```bash
docker compose up --build
```

The application will be available at:
- **Frontend:** http://localhost
- **Backend API:** http://localhost/api (proxied through Nginx)
- **API Docs:** http://localhost/api/docs (not publicly exposed through Nginx)

### First-Time Setup (Demo Mode)

1. Clone the repository:
   ```bash
   git clone https://github.com/Krishna5006/AgriClaim.git
   cd AgriClaim
   ```

2. Start the application:
   ```bash
   docker compose up --build
   ```

3. Wait for both containers to be healthy (~30-60 seconds)

4. Open http://localhost in your browser

5. Click **"Try Demo"** to experience the full workflow

**Demo Mode works immediately with zero configuration!**

---

## 🔧 Configuration

### Demo Mode (Default)

No configuration needed. The application runs entirely with mock providers:
- Mock AI incident extraction
- Mock speech transcription
- Mock weather data (clearly labeled)
- Real PDF generation
- Real database persistence

### Live AI Mode (Optional)

To enable real AI capabilities:

1. Create `.env` file (copy from `.env.example`):
   ```bash
   cp .env.example .env
   ```

2. Configure API keys:
   ```env
   AI_MODE=live
   LLM_PROVIDER=gemini
   GEMINI_API_KEY=your_actual_gemini_key_here
   OPENAI_API_KEY=your_actual_openai_key_here  # For Whisper
   ```

3. Restart containers:
   ```bash
   docker compose down
   docker compose up --build
   ```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `AI_MODE` | `demo` | `demo` or `live` - operating mode |
| `LLM_PROVIDER` | `gemini` | `gemini` or `openai` - LLM provider |
| `GEMINI_API_KEY` | `` | Google Gemini API key |
| `OPENAI_API_KEY` | `` | OpenAI API key (for Whisper) |
| `WHISPER_PROVIDER` | `openai` | Speech-to-text provider |
| `WEATHER_PROVIDER` | `open_meteo` | Weather data provider (free, no key) |
| `DATABASE_URL` | `sqlite:///./data/agriclaim.db` | Database connection string |
| `UPLOAD_DIR` | `./data/uploads` | File upload directory |
| `MAX_UPLOAD_MB` | `10` | Maximum upload file size |
| `APP_ENV` | `development` | `development` or `production` |
| `FRONTEND_URL` | `http://localhost` | Frontend origin for CORS |

---

## 📁 Repository Structure

```
agriclaim/
├── PROJECT_STATUS.md          # Development task board (session memory)
├── README.md                  # This file
├── LICENSE                    # MIT License
├── CONTRIBUTING.md            # Contribution guidelines
├── .gitignore                 # Git ignore rules
├── .env.example               # Environment template
├── docker-compose.yml         # Docker orchestration
│
├── frontend/                  # React + Vite + TypeScript
│   ├── Dockerfile
│   ├── nginx.conf            # Reverse proxy config
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── src/
│       ├── api/              # Backend API client
│       ├── components/       # Shared UI components
│       ├── features/         # Feature modules
│       │   ├── voice/
│       │   ├── incident/
│       │   ├── evidence/
│       │   ├── weather/
│       │   ├── report/
│       │   └── offline/
│       ├── hooks/            # Custom React hooks
│       ├── lib/              # Third-party setup (Dexie)
│       ├── pages/            # Route-level components
│       ├── store/            # Zustand state management
│       ├── types/            # TypeScript interfaces
│       ├── App.tsx
│       └── main.tsx
│
└── backend/                   # FastAPI + SQLAlchemy
    ├── Dockerfile
    ├── requirements.txt
    ├── fonts/                # Noto Sans Devanagari (Hindi support)
    └── app/
        ├── main.py           # FastAPI application
        ├── config.py         # pydantic-settings configuration
        ├── api/              # API route handlers
        ├── core/             # Database, security middleware
        ├── models/           # SQLAlchemy ORM models
        ├── schemas/          # Pydantic request/response schemas
        ├── repositories/     # Database CRUD layer
        ├── services/         # Business logic
        │   ├── ai/           # AI provider abstraction
        │   ├── speech/       # Speech-to-text providers
        │   └── weather/      # Weather data providers
        └── tests/            # Pytest test suite
```

---

## 🎯 Demo Workflow

### Complete Demo Scenario (2 minutes)

1. **Start Application**
   ```bash
   docker compose up
   ```

2. **Open Browser**
   - Navigate to http://localhost
   - Verify "Backend Connected" status

3. **Click "Try Demo"**
   - Loads pre-configured hailstorm scenario
   - Farmer statement: "Kal raat mere khet mein bahut tez baarish aur ole pade. Meri sarson ki fasal gir gayi hai."

4. **Voice Interaction** (simulated in demo)
   - AI extracts: incident type, crop, location
   - Follow-up questions for missing details
   - Conversational clarification

5. **Evidence Capture**
   - Take damage photos (or upload samples)
   - Capture GPS coordinates
   - Automatic weather lookup (demo data labeled clearly)

6. **Review Checklist**
   - See completion percentage
   - 72-hour countdown displayed
   - Missing information highlighted

7. **Generate Report**
   - Click "Generate PDF Report"
   - Download evidence package
   - Review all sections with disclaimer

### Expected Demo Data

**Incident Details:**
- Type: Hailstorm
- Crop: Mustard (Sarson)
- Location: Chamoli District
- Date: Previous day (auto-calculated)

**Weather Data (DEMO):**
- Rainfall: 48mm
- Wind Speed: 72 km/h
- Temperature: 8°C
- **Label:** "DEMO DATA — NOT A REAL WEATHER OBSERVATION"

**Report Sections:**
- Incident summary
- Farmer statement
- Evidence photos (if captured)
- GPS coordinates
- Weather supporting information
- 72-hour deadline calculation
- **Prominent disclaimer**

---

## 🛠️ Local Development (Without Docker)

### Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Backend will be available at:** http://localhost:8000

### Frontend

> **Note:** Requires Node.js 18+ and npm

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

**Frontend will be available at:** http://localhost:5173

### Database

SQLite database is automatically created at `backend/data/agriclaim.db` on first run.

---

## 🔒 Security

### Production-Ready Security Features

✅ **No Frontend Secrets**
- All API keys stored server-side only
- Never exposed through environment variables or endpoints

✅ **Input Validation**
- Pydantic v2 schemas for all requests
- File type validation (magic byte verification)
- Size limits enforced (10MB default)
- Coordinate range validation
- SQL injection protection via SQLAlchemy ORM

✅ **File Upload Security**
- Server-generated random filenames (UUID)
- Path traversal protection
- MIME type verification
- Uploaded files stored outside web root
- No execution of uploaded content

✅ **Security Headers**
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy` for camera/mic/location

✅ **CORS Configuration**
- Restricted origins in production
- Credentials support with explicit origin lists

✅ **Error Handling**
- Stack traces never exposed to clients
- Sanitized error messages
- Detailed logging server-side only

✅ **Docker Security**
- Non-root user inside containers
- No secrets baked into images
- Health checks implemented
- Minimal attack surface

✅ **Rate Limiting**
- Transcription endpoint: 10 req/min per IP
- Conversation endpoint: 10 req/min per IP

### Security Limitations (Hackathon Prototype)

⚠️ This is a **proof-of-concept prototype**, not production software:
- No authentication/authorization system
- No encryption at rest for database
- No HTTPS enforcement (requires reverse proxy)
- No advanced rate limiting (DDoS protection)
- No audit logging
- Metadata not cryptographically verified
- Photos/GPS not tamper-proof

---

## 📡 API Endpoints

### Health & Configuration

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check status |
| `GET` | `/api/config/status` | Capability status (no secrets) |

### Incidents (Planned - Phase 2+)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/incidents` | Create new incident |
| `GET` | `/api/incidents` | List all incidents |
| `GET` | `/api/incidents/{id}` | Get incident details |
| `PATCH` | `/api/incidents/{id}` | Update incident |
| `POST` | `/api/incidents/{id}/transcribe` | Transcribe audio |
| `POST` | `/api/incidents/{id}/conversation` | AI conversation turn |

### Evidence (Planned - Phase 3)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/incidents/{id}/evidence` | Upload evidence photo |
| `GET` | `/api/incidents/{id}/evidence` | List evidence |
| `DELETE` | `/api/incidents/{id}/evidence/{eid}` | Delete evidence |
| `GET` | `/api/incidents/{id}/evidence/{eid}/thumbnail` | Get thumbnail |

### Weather & Reports (Planned - Phase 4)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/incidents/{id}/weather` | Get weather data |
| `GET` | `/api/incidents/{id}/checklist` | Get completion checklist |
| `POST` | `/api/incidents/{id}/report` | Generate PDF report |
| `GET` | `/api/incidents/{id}/report/download` | Download PDF |

**Full API documentation:** Start the backend and visit http://localhost:8000/docs

---

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest app/tests/ -v
```

**Test Coverage:**
- Health endpoints
- Incident CRUD operations
- Provider abstractions
- File upload validation
- Security headers
- Demo mode functionality

### Frontend Tests

```bash
cd frontend
npm test
```

**Test Coverage:**
- Component rendering
- API integration
- Offline sync behavior
- Mobile responsiveness

### Docker Clean-Start Test

```bash
# Remove all containers and volumes
docker compose down -v

# Start fresh
docker compose up --build --wait

# Verify health
curl http://localhost/api/health
```

**Expected result:** HTTP 200 with `{"status": "ok", "mode": "demo"}`

---

## 🌍 Internationalization

### Supported Languages

- **English** (UI and voice)
- **Hindi** (UI and voice) - Primary target language

### Language Selection

- Persistent language preference stored in browser localStorage
- Voice transcription language auto-detected or manually set
- PDF reports support Devanagari script (Noto Sans Devanagari font)

---

## ⚠️ Limitations & Disclaimers

### What AgriClaim IS

✅ An **evidence preparation tool**
✅ A **deadline tracking assistant**
✅ A **document generation helper**
✅ A **guidance system** for farmers

### What AgriClaim is NOT

❌ **NOT an official claim filing system**
❌ **NOT a guarantee of claim approval**
❌ **NOT an authorized insurance assessor**
❌ **NOT tamper-proof** (photos/GPS can be edited)
❌ **NOT a legal document** (PDF is for farmer's records)
❌ **NOT a government-endorsed application**

### Technical Limitations

- **Weather data** is historical reanalysis, not real-time ground observations
- **GPS metadata** can be spoofed and is not cryptographically verified
- **Photo timestamps** are client-provided and not guaranteed accurate
- **AI extraction** may misinterpret speech or miss details
- **Offline mode** requires eventual connectivity for submission
- **Demo mode** uses simulated data for testing only

### Data Privacy

- AgriClaim stores data **locally** in the browser (IndexedDB) and backend (SQLite)
- No data is transmitted to third parties except configured AI providers
- Farmers should **delete incidents** after official submission
- This prototype has **no encryption at rest**
- Not suitable for production use without security hardening

---

## 🚧 Future Scope

### Planned Enhancements

- [ ] Multi-language voice support (Tamil, Telugu, Marathi, etc.)
- [ ] Integration with official PMFBY portals
- [ ] SMS/WhatsApp report delivery
- [ ] Blockchain-based evidence timestamping
- [ ] Multi-farmer cooperative features
- [ ] Insurance company dashboard
- [ ] Government assessor mobile app
- [ ] Advanced weather analysis (satellite imagery)
- [ ] Crop damage percentage estimation (ML model)
- [ ] Video evidence support
- [ ] PWA with true offline-first architecture
- [ ] Multi-tenancy for insurance companies
- [ ] Aadhaar-based authentication
- [ ] e-Sign integration for digital signatures

### Known Issues

See `PROJECT_STATUS.md` Section 6 for current bugs and blockers.

---

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Quick Contribution Checklist

- [ ] Fork the repository
- [ ] Create a feature branch (`git checkout -b feature/amazing-feature`)
- [ ] Follow existing code style
- [ ] Write tests for new features
- [ ] Update documentation
- [ ] Ensure Docker build succeeds
- [ ] Commit with clear messages
- [ ] Push and create a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 👥 Team

**AgriClaim** is a hackathon prototype built to demonstrate voice-first assistance for Indian farmers navigating crop insurance processes.

### Technology Stack

- **Frontend:** React 18, Vite, TypeScript, Tailwind CSS, Zustand, Dexie.js
- **Backend:** Python 3.11, FastAPI, SQLAlchemy, Pydantic v2
- **AI:** Google Gemini (optional), OpenAI Whisper (optional)
- **Weather:** Open-Meteo (free)
- **PDF:** ReportLab with Devanagari font support
- **Infrastructure:** Docker, Docker Compose, Nginx
- **Database:** SQLite

---

## 📞 Support

For questions or issues:

1. Check [PROJECT_STATUS.md](PROJECT_STATUS.md) for current development status
2. Review [Known Issues](#limitations--disclaimers)
3. Open an issue on GitHub
4. Contact the development team

---

## 🙏 Acknowledgments

- **Open-Meteo** for free weather API
- **Google Fonts** for Noto Sans Devanagari
- **FastAPI** and **React** communities
- Indian farmers for inspiration and feedback

---

## 📊 Project Status

**Current Phase:** Phase 1 — Project Scaffolding ✅

See [PROJECT_STATUS.md](PROJECT_STATUS.md) for detailed task completion tracking.

**Last Updated:** November 28, 2026

---

**Made with 🌾 for Indian farmers**
