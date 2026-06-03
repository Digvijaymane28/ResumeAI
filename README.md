# ResumeAI — AI-Powered Resume Builder & Scorer

A full-stack web application that lets users build professional resumes and get AI-powered ATS scoring and feedback — all in one place.

---

## Features

**Resume Builder**
- Multi-step form (10 steps): personal info, summary, experience, education, skills, projects, achievements, certifications, template selection, and live preview
- Three resume templates: Modern (purple), Classic, and Creative (B&W)
- Live side-by-side preview that updates in real time
- Export to PDF
- Resumes saved to the cloud — pick up where you left off

**Resume Scorer**
- Upload a resume file (PDF, DOCX, or TXT) for instant AI scoring
- Or score any resume you've already built — no re-uploading needed
- Scores across 5 categories: Content Quality, Format & Structure, Impact & Achievements, Skills Relevance, ATS Optimization
- ATS compatibility flag, strengths, weaknesses, and actionable recommendations
- "Autofill Builder" button to pre-populate the builder form from a scored resume

---

## Tech Stack

### Frontend
| Technology | Purpose |
|---|---|
| React 18 + Vite 6 | UI + build tooling |
| React Router DOM 7 | Client-side routing |
| Tailwind CSS 3 | Styling |
| Clerk | Authentication |
| Axios | HTTP client |
| React Hook Form | Form state |
| React Dropzone | File upload |
| html2canvas + jsPDF | Client-side PDF export |
| Radix UI | Accessible UI primitives |
| SweetAlert2 + React Hot Toast | Alerts and notifications |

### Backend
| Technology | Purpose |
|---|---|
| FastAPI + Uvicorn | Python async web framework |
| Motor (async MongoDB driver) | Database access |
| Pydantic v2 | Data validation and serialization |
| python-jose + passlib/bcrypt | JWT auth and password hashing |
| Google GenAI SDK | Gemini AI integration |
| PyPDF2 + python-docx | File text extraction |
| ReportLab + python-docx | Server-side document generation |

### Infrastructure
| Technology | Purpose |
|---|---|
| MongoDB Atlas | Cloud database |
| Google Gemini (`gemini-2.0-flash`) | Resume parsing and AI scoring |
| Clerk | User authentication |

---

## Architecture

The app is split into two modules that share a single FastAPI backend and MongoDB database.

```
┌────────────────────────────────────────────────────────┐
│                  Frontend (React + Vite)                │
│                                                        │
│   ┌──────────────────────┐   ┌──────────────────────┐  │
│   │   Builder Module     │   │    Score Module      │  │
│   │  Auth: Clerk         │   │  Auth: Clerk         │  │
│   └──────────┬───────────┘   └──────────┬───────────┘  │
└──────────────┼──────────────────────────┼──────────────┘
               │ HTTP :8000               │ HTTP :8000
               ▼                          ▼
┌────────────────────────────────────────────────────────┐
│                Backend (FastAPI + Uvicorn)              │
│                                                        │
│   /builder/*          /api/auth/*                      │
│                        /api/resumes/*                  │
│                        /api/score/*                    │
│                                                        │
│   ┌──────────────────────────────────────────────┐     │
│   │           MongoDB Atlas (resume_db)           │     │
│   │   Collections: users · resumes · scores       │     │
│   └──────────────────────────────────────────────┘     │
│                                                        │
│   ┌──────────────────────────────────────────────┐     │
│   │              Google Gemini AI                 │     │
│   │  Parse resume text → structured JSON          │     │
│   │  Score structured data → analysis + ATS flag  │     │
│   └──────────────────────────────────────────────┘     │
└────────────────────────────────────────────────────────┘
```

### Authentication

Both modules use **Clerk** for user identity on the frontend. Builder resumes are stored with the Clerk `user.id`. The score module's backend also has an independent email/password JWT system (used for the `/api/auth/*` and `/api/resumes/*` routes), but the main scoring flow — including "From My Resumes" — reads directly from the builder's resume collection using the Clerk user ID.

### Data Flows

**Building a resume:**
```
Sign in (Clerk) → Dashboard → "New Resume" → name modal
  → POST /builder/resume (creates empty doc with UUID)
  → /resume-builder/:id — 10-step form
  → PUT /builder/resume/:id on each save
  → Dashboard shows all resumes (GET /builder/resume/:userId)
```

**Scoring — upload:**
```
/score → "Upload Resume" → drop file
  → POST /api/score (multipart)
  → backend: extract text → Gemini parse → Gemini score
  → results page: overall score, categories, ATS flag, strengths/weaknesses
  → optional: "Autofill Builder Form" → transfers parsed data via localStorage
```

**Scoring — from saved resumes:**
```
/score → "From My Resumes" → list of your builder resumes
  → GET /builder/resume/:userId (fetches with Clerk user ID)
  → click a resume → POST /api/score/from-db/:resumeId
  → backend: fetch doc from DB → transform builder schema → Gemini score
  → same results page
```

---

## Project Structure

```
ResumeAI/
├── backend/
│   └── app/
│       ├── main.py                    # FastAPI app entry point, router registration, CORS
│       ├── config.py                  # Settings via pydantic-settings + .env
│       ├── database.py                # MongoDB Atlas connection (Motor), indexes
│       │
│       ├── builder/
│       │   ├── models/
│       │   │   ├── resume_schema.py   # ResumeBase, ResumeCreate, ResumeUpdate, ResumeResponse
│       │   │   └── user_schema.py     # UserBase, UserCreate, UserResponse
│       │   └── routes/
│       │       ├── resume.py          # CRUD for resumes (no auth — uses Clerk user ID in body/param)
│       │       └── user.py            # POST /builder/user — sync Clerk user to MongoDB
│       │
│       └── score/
│           ├── controllers/
│           │   ├── auth_controller.py     # /api/auth — register, login, /me
│           │   ├── resume_controller.py   # /api/resumes — CRUD + parse + download
│           │   └── score_controller.py    # /api/score — score file, score from DB, parse
│           ├── middleware/
│           │   └── auth_middleware.py     # JWT Bearer token extraction + validation
│           ├── models/
│           │   ├── resume_model.py        # PersonalInfo, Education, Experience, Project, ResumeData, …
│           │   ├── score_model.py         # ScoreCategory, ScoreResponse, ScoreRequest
│           │   └── user_model.py          # UserCreate, UserLogin, TokenResponse, UserResponse
│           └── services/
│               ├── auth_service.py        # JWT creation/decode, register/login, bcrypt hashing
│               ├── llm_service.py         # Gemini: parse_resume_text(), score_resume()
│               ├── parser_service.py      # File text extraction (PDF, DOCX, TXT)
│               ├── pdf_service.py         # Server-side PDF (ReportLab) + DOCX (python-docx)
│               ├── resume_service.py      # Resume CRUD against MongoDB
│               └── score_service.py       # Orchestrate LLM scoring + save to scores collection
│
└── frontend/
    └── src/
        ├── main.jsx                   # ClerkProvider → ThemeProvider → RouterProvider
        ├── App.jsx                    # Route definitions
        ├── ProtectedRoutes/
        │   └── ProtectedRoute.jsx     # Clerk auth guard
        │
        ├── builder/
        │   ├── components/
        │   │   ├── theme-provider.jsx      # Dark/light theme context
        │   │   ├── theme-toggle.jsx        # Sun/Moon toggle button
        │   │   ├── loaders/Loader.jsx
        │   │   ├── ui/                     # Button, Card, Input, Label, Progress, Badge, …
        │   │   └── ResumeBuilder/
        │   │       ├── Forms/              # 9 step-form components (PersonalInfo → TemplateSelector)
        │   │       └── templates/          # PurpleResume, ClasscicResume, B_WResume
        │   ├── lib/
        │   │   ├── utils.js                # cn() class merging helper
        │   │   ├── data-transfer.js        # Convert scorer data → builder format; localStorage transfer
        │   │   └── export-utils.js         # Client-side PDF/Word download helpers
        │   ├── modal/
        │   │   ├── ResumeNameModal.jsx     # Name a new resume before creation
        │   │   └── DeleteResumeModal.jsx   # Delete confirmation
        │   └── pages/
        │       ├── Home.jsx               # Landing page
        │       ├── Navbar.jsx             # Fixed top nav with theme toggle + Clerk user menu
        │       ├── Dashboard.jsx          # User's saved resumes grid
        │       ├── ResumeBuilderPage.jsx  # 10-step builder with live preview
        │       └── Footer.jsx
        │
        └── score/
            ├── Loaders/ScoreLoader.jsx    # Animated scoring loader
            ├── components/FileDropZone.jsx # Drag-and-drop file upload
            ├── pages/ResumeScorer.jsx     # Main scorer page (upload / from DB / results)
            └── services/api.js            # Axios instance with JWT interceptor; scoreAPI, resumeAPI, authAPI
```

---

## API Reference

### Builder — `/builder`

| Method | Path | Body / Params | Description |
|--------|------|---------------|-------------|
| `POST` | `/builder/user` | `{id, email, name, image_url}` | Sync Clerk user to MongoDB |
| `POST` | `/builder/resume` | `{userId, title}` | Create new empty resume |
| `GET` | `/builder/resume/:userId` | — | List all resumes for a user |
| `GET` | `/builder/resume/single/:id` | — | Get single resume with step state |
| `PUT` | `/builder/resume/:id` | `{data?, status?, progress?, currentStep?, showPreview?}` | Update resume |
| `DELETE` | `/builder/resume/:id` | — | Delete resume |

### Score — Auth `/api/auth`

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `POST` | `/api/auth/register` | Register with email + password | None |
| `POST` | `/api/auth/login` | Login, receive JWT | None |
| `GET` | `/api/auth/me` | Get current user | JWT Bearer |

### Score — Resumes `/api/resumes`

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `POST` | `/api/resumes` | Create resume | JWT Bearer |
| `GET` | `/api/resumes` | List user resumes | JWT Bearer |
| `GET` | `/api/resumes/:id` | Get single resume | JWT Bearer |
| `PUT` | `/api/resumes/:id` | Update resume | JWT Bearer |
| `DELETE` | `/api/resumes/:id` | Delete resume | JWT Bearer |
| `GET` | `/api/resumes/:id/download/docx` | Download as DOCX | JWT Bearer |
| `GET` | `/api/resumes/:id/download/pdf` | Download as PDF | JWT Bearer |
| `POST` | `/api/resumes/parse` | Parse uploaded file → structured JSON | JWT Bearer |

### Score — Scoring `/api/score`

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `POST` | `/api/score` | Score an uploaded file (multipart: `file`, optional `job_description`) | None |
| `POST` | `/api/score/from-db/:resumeId` | Score a saved builder resume by ID | None |
| `POST` | `/api/score/parse-for-scoring` | Parse file and return structured data (for autofill) | None |

---

## Database Schema

All collections live in the same MongoDB Atlas database (`resume_db`).

### `users`
```json
{
  "_id": "clerk_user_id",
  "email": "user@example.com",
  "name": "John Doe",
  "image_url": "https://...",
  "created_at": "2024-01-01T00:00:00Z"
}
```

### `resumes` (builder)
```json
{
  "_id": "uuid-string",
  "user_id": "clerk_user_id",
  "title": "My Resume",
  "data": {
    "personalInfo": { "firstName": "", "lastName": "", "email": "", "phone": "", "city": "", "state": "", "linkedin": "", "website": "" },
    "professionalSummary": "",
    "workExperience": [{ "company": "", "position": "", "startDate": "", "endDate": "", "description": "" }],
    "education": [{ "institution": "", "degree": "", "fieldOfStudy": "", "startDate": "", "endDate": "" }],
    "skills": { "technical": [], "soft": [], "languages": [] },
    "projects": [{ "name": "", "description": "", "technologies": [] }],
    "achievements": [],
    "certificate": [],
    "selectedTemplate": "modern"
  },
  "status": "pending | completed",
  "progress": 0,
  "currentStep": 0,
  "showPreview": false,
  "created_at": "...",
  "updated_at": "..."
}
```

### `scores`
```json
{
  "_id": "ObjectId",
  "user_id": "string",
  "resume_id": "string | null",
  "overall_score": 78,
  "categories": [
    { "name": "Content Quality", "score": 80, "feedback": "...", "suggestions": [] }
  ],
  "summary": "...",
  "strengths": [],
  "weaknesses": [],
  "recommendations": [],
  "ats_friendly": true,
  "created_at": "..."
}
```

**Indexes:** `users.email` (unique), `resumes.user_id`

---

## Scoring Categories

| Category | What It Evaluates |
|----------|-------------------|
| Content Quality | Clarity, completeness, and relevance |
| Format & Structure | Layout, section ordering, visual hierarchy |
| Impact & Achievements | Quantifiable results, action verbs |
| Skills Relevance | Alignment with industry/role expectations |
| ATS Optimization | Keyword usage, formatting for parsers |

Each category returns a score (0–100), detailed feedback, and specific improvement suggestions. The overall analysis also includes an ATS-friendly flag, top strengths, top weaknesses, and actionable recommendations.

---

## Resume Builder — 10-Step Flow

| Step | Section | What You Fill In |
|------|---------|-----------------|
| 0 | Personal Info | Name, email, phone, address, city/state, LinkedIn, website, photo URL |
| 1 | Summary | Professional summary / career objective |
| 2 | Experience | Company, position, dates, description (dynamic list) |
| 3 | Education | Institution, degree, field, dates (dynamic list) |
| 4 | Skills | Technical, soft, and language skills |
| 5 | Projects | Name, description, technologies (dynamic list) |
| 6 | Achievements | List of achievement statements |
| 7 | Certifications | Certification entries |
| 8 | Template | Choose from Modern, Classic, or Creative |
| 9 | Preview | Full resume preview with download option |

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MONGODB_URL` | Yes | — | MongoDB Atlas connection string |
| `DATABASE_NAME` | No | `resume_db` | Database name |
| `JWT_SECRET_KEY` | Yes | — | Secret for JWT signing |
| `JWT_ALGORITHM` | No | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `1440` | Token expiry (24 h) |
| `GEMINI_API_KEY` | Yes | — | Google Gemini API key |
| `FRONTEND_URL` | No | `*` | CORS allowed origin |

### Frontend (`frontend/.env`)

| Variable | Required | Description |
|----------|----------|-------------|
| `VITE_CLERK_PUBLISHABLE_KEY` | Yes | Clerk publishable key |
| `VITE_API_BASE_URL` | Yes | Backend base URL, e.g. `http://localhost:8000/api` |

---

## Setup & Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- MongoDB Atlas account
- Google Cloud account with Gemini API enabled
- Clerk account

### Backend

```bash
cd backend

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt

# Create backend/.env with MONGODB_URL, JWT_SECRET_KEY, GEMINI_API_KEY
# (see Environment Variables above)

uvicorn app.main:app --reload --port 8000
```

- API: `http://127.0.0.1:8000`
- Swagger docs: `http://127.0.0.1:8000/docs`

### Frontend

```bash
cd frontend

npm install

# Create frontend/.env with VITE_CLERK_PUBLISHABLE_KEY and VITE_API_BASE_URL

npm run dev
```

- App: `http://localhost:5173`

---

## NPM Scripts

| Script | Description |
|--------|-------------|
| `npm run dev` | Start dev server (exposed on network via `--host 0.0.0.0`) |
| `npm run build` | Production build to `dist/` |
| `npm run preview` | Preview production build locally |
| `npm run lint` | Run ESLint |

---

## Deployment

- **Frontend**: Configured for Vercel (`vercel-build` script, `base: "/"` in Vite config)
- **Backend**: Standard FastAPI — works with Railway, Render, AWS, etc.
- **CORS**: Currently `"*"` — restrict to your frontend domain in production
- **Database**: MongoDB Atlas with TLS (certifi CA bundle included)

---

## Known Limitations

- **Builder axios instance unused**: `builder/api/axios.js` configures `baseURL: http://localhost:3030/api` but builder pages use direct `axios` calls to `http://127.0.0.1:8000/builder/*`. The file is not used.
- **Legacy Node.js controllers**: `backend/app/builder/controllers/GeneratePDF.js` and `GenerateWord.js` are Puppeteer/Node.js files from an earlier iteration. The backend is Python-only; PDF/DOCX generation is handled by `score/services/pdf_service.py`.
- **"Minimal" template placeholder**: The minimal template ID maps to the same component as Modern (`PurpleResume`). A distinct template has not been built yet.
- **Client-side export stubs**: `frontend/src/builder/lib/export-utils.js` contains placeholder implementations for PDF and Word generation.
