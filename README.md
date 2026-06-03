# 🚀 ResumeAI — AI-Powered Resume Builder & Scorer

## 📌 Project Overview

**ResumeAI** is a full-stack web application that combines two powerful modules — a **Resume Builder** and a **Resume Scorer** — into a single platform. Users can create professional resumes from scratch using an interactive multi-step form with live preview, choose from multiple templates, and export to PDF. Separately, users can upload existing resumes (PDF, DOCX, or TXT) to receive AI-powered ATS (Applicant Tracking System) scoring and improvement recommendations powered by **Google Gemini AI**. The application uses **Clerk** for authentication on the frontend (Builder module) and **JWT-based auth** for the Score module's independent auth system, with **MongoDB Atlas** as the shared database.

---

## 🛠 Tech Stack

### Frontend
| Technology | Version | Purpose |
|---|---|---|
| React.js | 18.3.1 | Core UI library |
| Vite | 6.0.5 | Build tool & dev server |
| React Router DOM | 7.9.3 | Client-side routing |
| Tailwind CSS | 3.4.17 | Utility-first CSS framework |
| Clerk (`@clerk/clerk-react`) | 5.43.1 | Authentication (sign-in, sign-up, user management) |
| Axios | 1.13.2 | HTTP client for API calls |
| React Hook Form | 7.63.0 | Form state management |
| React Hot Toast | 2.6.0 | Toast notifications |
| SweetAlert2 | 11.26.24 | Alert/confirmation dialogs |
| Lucide React | 0.541.0 | Icon library |
| React Dropzone | 15.0.0 | Drag-and-drop file upload |
| html2canvas | 1.4.1 | HTML-to-canvas for export |
| jsPDF | 4.2.1 | Client-side PDF generation |
| Radix UI | various | Accessible UI primitives (Checkbox, Label, Progress, Slot) |
| class-variance-authority | 0.7.1 | Component variant management |
| clsx + tailwind-merge | various | Conditional class merging |

### Backend
| Technology | Version | Purpose |
|---|---|---|
| FastAPI | 0.115.0 | Python async web framework |
| Uvicorn | 0.30.6 | ASGI server |
| Motor | 3.6.0 | Async MongoDB driver |
| PyMongo | 4.9.2 | MongoDB driver (used internally by Motor) |
| Pydantic | 2.9.2 | Data validation & serialization |
| Pydantic Settings | 2.5.2 | Environment/settings management |
| python-jose | 3.3.0 | JWT token creation & verification |
| passlib + bcrypt | 1.7.4 / 4.2.0 | Password hashing |
| Google GenAI (`google-genai`) | 1.5.0 | Gemini AI integration for resume parsing & scoring |
| ReportLab | 4.2.2 | Server-side PDF generation |
| python-docx | 1.1.2 | Server-side DOCX generation |
| PyPDF2 | 3.0.1 | PDF text extraction |
| python-dotenv | 1.0.1 | `.env` file loading |
| python-multipart | 0.0.12 | File upload handling |

### Database
| Technology | Purpose |
|---|---|
| MongoDB Atlas | Cloud-hosted NoSQL database |

### AI / LLM
| Technology | Model | Purpose |
|---|---|---|
| Google Gemini | `gemini-3-flash-preview` | Resume parsing (text → structured JSON) and resume scoring (structured data → analysis) |

---

## 📁 Complete Project Structure

```
ResumeAI/
│
├── README.md                          # This file
│
├── backend/
│   ├── .gitignore
│   ├── requirements.txt               # Python dependencies
│   ├── .venv/                         # Python virtual environment (not committed)
│   │
│   └── app/
│       ├── main.py                    # FastAPI application entry point
│       ├── config.py                  # Settings (env vars, pydantic-settings)
│       ├── database.py                # MongoDB Atlas connection (Motor async driver)
│       │
│       ├── builder/                   # ── BUILDER MODULE ──
│       │   ├── controllers/
│       │   │   ├── GeneratePDF.js     # Puppeteer-based PDF generation (Node.js, legacy/unused)
│       │   │   └── GenerateWord.js    # Word generation (Node.js, legacy/unused)
│       │   ├── models/
│       │   │   ├── resume_schema.py   # Pydantic schemas: ResumeBase, ResumeCreate, ResumeUpdate, ResumeResponse
│       │   │   └── user_schema.py     # Pydantic schemas: UserBase, UserCreate, UserResponse
│       │   └── routes/
│       │       ├── resume.py          # CRUD API endpoints for resumes (builder module)
│       │       └── user.py            # User creation/sync endpoint (from Clerk)
│       │
│       └── score/                     # ── SCORE MODULE ──
│           ├── controllers/
│           │   ├── __init__.py
│           │   ├── auth_controller.py     # Auth routes: register, login, get current user
│           │   ├── resume_controller.py   # Resume CRUD + parse + download (PDF/DOCX)
│           │   └── score_controller.py    # Resume scoring routes (file upload & from DB)
│           ├── middleware/
│           │   ├── __init__.py
│           │   └── auth_middleware.py      # JWT Bearer token extraction & validation
│           ├── models/
│           │   ├── __init__.py
│           │   ├── resume_model.py        # Pydantic: PersonalInfo, Education, Experience, Project,
│           │   │                          #   Certification, ResumeData, ResumeCreate/Update/Response
│           │   ├── score_model.py         # Pydantic: ScoreCategory, ScoreResponse, ScoreRequest
│           │   └── user_model.py          # Pydantic: UserCreate, UserLogin, UserInDB, TokenResponse, UserResponse
│           └── services/
│               ├── __init__.py
│               ├── auth_service.py        # Password hashing, JWT creation/decode, register/login logic
│               ├── llm_service.py         # Google Gemini integration: score_resume() & parse_resume_text()
│               ├── parser_service.py      # File text extraction: PDF (PyPDF2), DOCX (python-docx), TXT
│               ├── pdf_service.py         # Server-side PDF (ReportLab) & DOCX (python-docx) generation
│               ├── resume_service.py      # Resume CRUD operations against MongoDB
│               └── score_service.py       # Orchestrates LLM scoring & saves results to DB
│
└── frontend/
    ├── .gitignore
    ├── index.html                     # HTML entry point
    ├── package.json                   # NPM dependencies & scripts
    ├── package-lock.json
    ├── vite.config.js                 # Vite config with path aliases (@/ → ./src)
    ├── tailwind.config.js             # Tailwind CSS configuration
    ├── postcss.config.js              # PostCSS config
    ├── eslint.config.js               # ESLint config
    ├── jsconfig.json                  # JS path aliases
    ├── components.json                # Shadcn/UI component registry config
    │
    ├── public/                        # Static assets (logo.svg, etc.)
    │
    └── src/
        ├── main.jsx                   # React entry: ClerkProvider → ThemeProvider → RouterProvider
        ├── App.jsx                    # Route definitions (createBrowserRouter)
        ├── App.css                    # Global app CSS
        ├── index.css                  # Global styles (Tailwind directives, custom utilities)
        │
        ├── ProtectedRoutes/
        │   └── ProtectedRoute.jsx     # Auth guard (redirects to "/" if not signed in via Clerk)
        │
        ├── builder/                   # ── BUILDER MODULE (Frontend) ──
        │   ├── api/
        │   │   └── axios.js           # Axios instance: baseURL = http://localhost:3030/api
        │   ├── components/
        │   │   ├── theme-provider.jsx      # React context for dark/light theme
        │   │   ├── theme-toggle.jsx        # Theme toggle button component
        │   │   ├── loaders/
        │   │   │   └── Loader.jsx          # Loading spinner component
        │   │   ├── ui/                     # Reusable UI primitives
        │   │   │   ├── Badge.jsx
        │   │   │   ├── Button.jsx
        │   │   │   ├── Card.jsx
        │   │   │   ├── Checkbox.jsx
        │   │   │   ├── Input.jsx
        │   │   │   ├── Label.jsx
        │   │   │   ├── Progress.jsx
        │   │   │   └── Textarea.jsx
        │   │   └── ResumeBuilder/
        │   │       ├── Forms/                    # Multi-step form components
        │   │       │   ├── PersonalInfoForm.jsx       # Step 1: Name, email, phone, address, links, photo
        │   │       │   ├── ProfessionalSummaryForm.jsx # Step 2: Career summary textarea
        │   │       │   ├── WorkExperienceForm.jsx     # Step 3: Dynamic work entries
        │   │       │   ├── EducationForm.jsx          # Step 4: Dynamic education entries
        │   │       │   ├── SkillsForm.jsx             # Step 5: Technical, soft, language skills
        │   │       │   ├── ProjectsForm.jsx           # Step 6: Dynamic project entries
        │   │       │   ├── AchivementForm.jsx         # Step 7: Dynamic achievement entries
        │   │       │   ├── CertificationsForm.jsx     # Step 8: Dynamic certification entries
        │   │       │   └── TemplateSelector.jsx       # Step 9: Template selection grid
        │   │       └── templates/                 # Resume template components (preview & export)
        │   │           ├── PurpleResume.jsx            # "Modern" template (purple accent)
        │   │           ├── ClasscicResume.jsx          # "Classic" template
        │   │           └── B_WResume.jsx               # "Creative" template (black & white)
        │   ├── customComponents/
        │   │   └── CustomUserMenu.jsx        # Custom Clerk user avatar dropdown menu
        │   ├── hooks/
        │   │   ├── use-toast.jsx             # Custom toast hook
        │   │   └── useDarkMode.jsx           # Dark mode toggle hook (localStorage + class-based)
        │   ├── lib/
        │   │   ├── utils.js                  # Utility: cn() for className merging (clsx + tailwind-merge)
        │   │   ├── data-transfer.js          # Convert scorer extracted data → builder format; localStorage transfer
        │   │   └── export-utils.js           # Client-side PDF/Word generation stubs & download helpers
        │   ├── modal/
        │   │   ├── ResumeNameModal.jsx       # Modal to name a new resume before creation
        │   │   └── DeleteResumeModal.jsx     # Confirmation modal for resume deletion
        │   └── pages/
        │       ├── Home.jsx                  # Landing page with hero, features, "Why Choose" sections
        │       ├── Navbar.jsx                # Fixed top navbar with logo, theme toggle, user menu
        │       ├── Dashboard.jsx             # Grid of user's saved resumes with Edit/Delete actions
        │       ├── ResumeBuilderPage.jsx     # 10-step resume builder with live preview panel
        │       └── Footer.jsx               # Simple footer component
        │
        └── score/                     # ── SCORE MODULE (Frontend) ──
            ├── Loaders/
            │   └── ScoreLoader.jsx        # Animated scoring loader component
            ├── components/
            │   └── FileDropZone.jsx       # Drag-and-drop file upload zone (react-dropzone)
            ├── pages/
            │   └── ResumeScorer.jsx       # Score module main page (upload/DB source → scoring → results)
            └── services/
                └── api.js                 # Axios instance with JWT interceptor; authAPI, resumeAPI, scoreAPI
```

---

## 🧩 Architecture Overview

### Dual-Module Design

The application is architected as **two distinct modules** that share a common MongoDB database and a single FastAPI backend:

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React + Vite)                 │
│                                                                 │
│  ┌──────────────────────┐     ┌───────────────────────────┐     │
│  │    Builder Module    │     │      Score Module          │     │
│  │  ─────────────────── │     │  ───────────────────────── │     │
│  │  • Home page         │     │  • Upload resume           │     │
│  │  • Dashboard         │     │  • AI scoring results      │     │
│  │  • Multi-step builder│     │  • Strengths/weaknesses    │     │
│  │  • Live preview      │     │  • Recommendations         │     │
│  │  • Template selection│     │  • Autofill → Builder       │     │
│  │  Auth: Clerk         │     │  Auth: JWT (localStorage)  │     │
│  └──────────┬───────────┘     └──────────┬────────────────┘     │
│             │                            │                      │
└─────────────┼────────────────────────────┼──────────────────────┘
              │ HTTP (port 8000)           │ HTTP (port 8000)
              ▼                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                     BACKEND (FastAPI + Uvicorn)                 │
│                                                                 │
│  ┌──────────────────────┐     ┌───────────────────────────┐     │
│  │ Builder Routes       │     │ Score Routes               │     │
│  │  /builder/resume     │     │  /api/auth/*               │     │
│  │  /builder/user       │     │  /api/resumes/*            │     │
│  │                      │     │  /api/score/*              │     │
│  └──────────┬───────────┘     └──────────┬────────────────┘     │
│             │                            │                      │
│             ▼                            ▼                      │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              MongoDB Atlas (resume_db)                   │    │
│  │  Collections: users, resumes, scores                    │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              Google Gemini AI (LLM)                     │    │
│  │  • Resume text parsing → structured JSON                │    │
│  │  • Resume scoring → category analysis + ATS check       │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

### Authentication Architecture

The project uses **two separate authentication systems**:

1. **Clerk (Builder Module)**: The frontend uses Clerk's React SDK (`@clerk/clerk-react`) for sign-in/sign-up flows. When a user signs in, their Clerk user ID, email, name, and avatar are synced to MongoDB via `POST /builder/user`. Resumes in the builder module are associated with the Clerk user ID.

2. **JWT (Score Module)**: The score module has its own independent auth system with email/password registration and login. It uses `python-jose` for JWT token creation and `passlib` with bcrypt for password hashing. Tokens are stored in `localStorage` and attached via Axios interceptors. The `auth_middleware.py` extracts and validates Bearer tokens.

### Data Flow

#### Resume Building Flow:
```
User signs in (Clerk) → Clerk user synced to MongoDB
  → User clicks "New Resume" → Names resume (modal)
  → POST /builder/resume (creates empty resume with UUID)
  → Navigates to /resume-builder/:id
  → 10-step form: Personal Info → Summary → Experience → Education
    → Skills → Projects → Achievements → Certifications → Template → Preview
  → Each step updates local React state
  → "Save" → PUT /builder/resume/:id (persists all data + currentStep + showPreview)
  → Dashboard shows all user resumes with Edit/Delete
```

#### Resume Scoring Flow:
```
User uploads resume file (PDF/DOCX/TXT)
  → POST /api/score (multipart form data)
  → Backend: parser_service extracts text from file
  → Backend: llm_service.parse_resume_text() sends text to Gemini AI → structured JSON
  → Backend: llm_service.score_resume() sends structured data to Gemini AI → scoring analysis
  → Backend: score_service saves result to MongoDB scores collection
  → Frontend displays: overall score (0-100), category scores, ATS friendliness,
    strengths, weaknesses, recommendations
  → Optional: "Autofill Builder Form" transfers parsed data to Builder module
```

---

## 🗄 Database Schema

### MongoDB Collections

#### `users` Collection
```json
{
  "_id": "clerk_user_id_string",     // Clerk user ID (builder) or ObjectId (score)
  "email": "user@example.com",       // Unique index
  "name": "John Doe",
  "image_url": "https://...",        // Clerk avatar (builder module)
  "hashed_password": "$2b$...",      // bcrypt hash (score module only)
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### `resumes` Collection (Builder Module)
```json
{
  "_id": "uuid-string",              // UUID4 generated on creation
  "user_id": "clerk_user_id",        // Reference to users collection
  "title": "My Resume",
  "data": {                          // Full resume content (flexible dict)
    "personalInfo": {
      "firstName": "", "middleName": "", "lastName": "",
      "email": "", "phone": "", "address": "",
      "profilePhotoURL": "", "city": "", "state": "",
      "zipCode": "", "linkedin": "", "website": ""
    },
    "professionalSummary": "",
    "workExperience": [
      {
        "company": "", "position": "", "startDate": "", "endDate": "",
        "current": false, "description": "", "achievements": []
      }
    ],
    "education": [
      {
        "institution": "", "degree": "", "field": "",
        "startDate": "", "endDate": "", "gpa": "", "honors": ""
      }
    ],
    "skills": {
      "technical": [], "soft": [], "languages": []
    },
    "projects": [
      {
        "name": "", "description": "", "technologies": [],
        "link": "", "startDate": "", "endDate": ""
      }
    ],
    "achievements": [],
    "certificate": [],
    "selectedTemplate": "modern"
  },
  "status": "pending" | "completed",
  "progress": 0-100,
  "currentStep": 0-9,               // Tracks which form step user is on
  "showPreview": true | false,       // Whether live preview panel is visible
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### `resumes` Collection (Score Module — shared collection, different schema)
```json
{
  "_id": "ObjectId",
  "user_id": "user_id_string",
  "title": "My Resume",
  "template": "modern",
  "data": {
    "personal_info": {
      "full_name": "", "email": "", "phone": "", "location": "",
      "linkedin": "", "github": "", "portfolio": "", "summary": ""
    },
    "education": [{ "institution": "", "degree": "", "field_of_study": "", "start_date": "", "end_date": "", "gpa": "", "description": "" }],
    "experience": [{ "company": "", "position": "", "location": "", "start_date": "", "end_date": "", "current": false, "description": "", "highlights": [] }],
    "skills": [],
    "projects": [{ "name": "", "description": "", "technologies": [], "url": "", "start_date": "", "end_date": "" }],
    "certifications": [{ "name": "", "issuer": "", "date": "", "url": "" }],
    "languages": [],
    "interests": []
  },
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### `scores` Collection
```json
{
  "_id": "ObjectId",
  "user_id": "user_id_string",
  "resume_id": "resume_id_string" | null,
  "overall_score": 0-100,
  "categories": [
    {
      "name": "Content Quality" | "Format & Structure" | "Impact & Achievements" | "Skills Relevance" | "ATS Optimization",
      "score": 0-100,
      "feedback": "Detailed feedback string",
      "suggestions": ["suggestion 1", "suggestion 2"]
    }
  ],
  "summary": "Overall 2-3 sentence summary",
  "strengths": ["strength 1", "strength 2"],
  "weaknesses": ["weakness 1", "weakness 2"],
  "recommendations": ["recommendation 1", "recommendation 2"],
  "ats_friendly": true | false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Database Indexes
- `users.email` — unique index
- `resumes.user_id` — regular index for efficient lookup

---

## 🔌 API Endpoints

### Root Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Root endpoint — returns API info and module list |
| `GET` | `/health` | Health check — returns `{"status": "healthy"}` |

### Builder Module (`/builder` prefix)

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `POST` | `/builder/user` | Create/sync user from Clerk | None |
| `POST` | `/builder/resume` | Create new resume | None (requires `userId` in body) |
| `GET` | `/builder/resume/{user_id}` | Get all resumes for a user | None |
| `GET` | `/builder/resume/single/{id}` | Get single resume by ID | None |
| `PUT` | `/builder/resume/{id}` | Update resume data/status/progress/step | None |
| `DELETE` | `/builder/resume/{id}` | Delete a resume | None |

#### Builder Module — Request/Response Details

**POST `/builder/user`**
```json
// Request Body
{
  "id": "clerk_user_123",
  "email": "user@example.com",
  "name": "John Doe",
  "image_url": "https://..."
}
// Response: {"message": "User stored"}
```

**POST `/builder/resume`**
```json
// Request Body
{"userId": "clerk_user_123", "title": "My Resume"}
// Response: {"message": "Resume created successfully", "id": "uuid-string"}
```

**PUT `/builder/resume/{id}`**
```json
// Request Body (all fields optional)
{
  "data": { /* full resume data object */ },
  "status": "completed",
  "progress": 100,
  "currentStep": 5,
  "showPreview": true
}
// Response: {"success": true, "message": "Updated successfully", "data": { /* full document */ }}
```

---

### Score Module — Authentication (`/api/auth` prefix)

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `POST` | `/api/auth/register` | Register new user (email/password) | None |
| `POST` | `/api/auth/login` | Login and receive JWT token | None |
| `GET` | `/api/auth/me` | Get current user profile | JWT Bearer |

**POST `/api/auth/register`**
```json
// Request: {"name": "John Doe", "email": "user@email.com", "password": "123456"}
// Response: {"access_token": "jwt...", "token_type": "bearer", "user": {"id": "...", "name": "...", "email": "...", "created_at": "..."}}
```

---

### Score Module — Resumes (`/api/resumes` prefix)

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `POST` | `/api/resumes` | Create a new resume | JWT Bearer |
| `GET` | `/api/resumes` | List all user's resumes | JWT Bearer |
| `GET` | `/api/resumes/{resume_id}` | Get resume by ID | JWT Bearer |
| `PUT` | `/api/resumes/{resume_id}` | Update resume | JWT Bearer |
| `DELETE` | `/api/resumes/{resume_id}` | Delete resume | JWT Bearer |
| `GET` | `/api/resumes/{resume_id}/download/docx` | Download resume as DOCX | JWT Bearer |
| `GET` | `/api/resumes/{resume_id}/download/pdf` | Download resume as PDF | JWT Bearer |
| `POST` | `/api/resumes/parse` | Upload & parse resume file → structured JSON | JWT Bearer |

---

### Score Module — Scoring (`/api/score` prefix)

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `POST` | `/api/score` | Score an uploaded resume file (PDF/DOCX/TXT) | None (hardcoded test user) |
| `POST` | `/api/score/from-db/{resume_id}` | Score a saved resume from database | None (Note: has a bug — references `current_user` without Depends) |
| `POST` | `/api/score/parse-for-scoring` | Parse resume file and return structured data | None |

**POST `/api/score`** (multipart form)
```
Form fields:
  - file: UploadFile (required) — PDF, DOCX, or TXT
  - job_description: string (optional) — target job description for comparison

Response: ScoreResponse (see data model above)
```

---

## 🤖 AI / LLM Integration Details

### Google Gemini Integration (`llm_service.py`)

The project uses the `google-genai` Python SDK (v1.5.0) to interact with Google's **Gemini 3 Flash Preview** model.

#### 1. Resume Parsing (`parse_resume_text()`)
- **Input**: Raw text extracted from uploaded resume file
- **Process**: Sends a structured prompt to Gemini asking it to parse the text into a specific JSON schema matching the `ResumeData` model (personal_info, education, experience, skills, projects, certifications, languages, interests)
- **Output**: Parsed JSON dictionary conforming to the schema
- **Response cleaning**: Strips markdown code block markers (````json`, ``````) before parsing

#### 2. Resume Scoring (`score_resume()`)
- **Input**: `ResumeData` object (structured resume) + optional job description
- **Process**: Converts resume data to human-readable text, constructs a detailed prompt asking Gemini to evaluate across 5 categories:
  1. **Content Quality** (0-100)
  2. **Format & Structure** (0-100)
  3. **Impact & Achievements** (0-100)
  4. **Skills Relevance** (0-100)
  5. **ATS Optimization** (0-100)
- **Output**: JSON with overall_score, per-category scores with feedback/suggestions, summary, strengths, weaknesses, recommendations, and ats_friendly boolean
- **Job description matching**: If provided, the prompt also evaluates resume-to-JD alignment

---

## 🖥 Frontend Pages & Components

### Page Routes

| Route | Component | Auth Required | Description |
|-------|-----------|---------------|-------------|
| `/` | `Home.jsx` | No | Landing page with hero section, animated card stack, feature cards, "Why Choose" section |
| `/dashboard` | `Dashboard.jsx` | Yes (Clerk) | Grid of user's saved resumes with edit/delete functionality |
| `/resume-builder/:id` | `ResumeBuilderPage.jsx` | Yes (Clerk) | Multi-step resume builder with 10 form steps and live preview |
| `/score` | `ResumeScorer.jsx` | Yes (Clerk) | Resume scoring — upload or select from DB, view AI analysis |

### Resume Builder — 10-Step Form Flow

| Step | ID | Component | Description |
|------|----|-----------|-------------|
| 0 | `personal` | `PersonalInfoForm` | First name, middle name, last name, email, phone, address, city, state, zip, LinkedIn, website, profile photo URL |
| 1 | `summary` | `ProfessionalSummaryForm` | Free-text professional summary/objective |
| 2 | `experience` | `WorkExperienceForm` | Dynamic list — company, position, dates, current flag, description, achievements |
| 3 | `education` | `EducationForm` | Dynamic list — institution, degree, field, dates, GPA, honors |
| 4 | `skills` | `SkillsForm` | Technical skills, soft skills, languages (tag-style input) |
| 5 | `projects` | `ProjectsForm` | Dynamic list — name, description, technologies, link, dates |
| 6 | `achivement` | `AchivementForm` | Dynamic list of achievement strings |
| 7 | `certificate` | `CertificationsForm` | Dynamic list of certification entries |
| 8 | `template` | `TemplateSelector` | Visual grid to choose template (Modern, Classic, Creative, Minimal) |
| 9 | `preview` | Template Component | Full preview of the selected template with all data |

### Resume Templates

| Template ID | Component | Description |
|-------------|-----------|-------------|
| `modern` | `PurpleResume.jsx` | Purple accent, modern layout |
| `classic` | `ClasscicResume.jsx` | Traditional resume style |
| `creative` | `B_WResume.jsx` | Black & white, creative layout |
| `minimal` | `PurpleResume.jsx` | Same as modern (placeholder) |

### Live Preview System
- The builder page has a **side-by-side layout** (8-column grid)
- Left panel (4 cols): Form steps with navigation
- Right panel (4 cols): Live preview rendered at 62% scale using the selected template
- Toggle button to show/hide preview
- Preview updates in real-time as form data changes

### Score Module — UI States

1. **Source Selection**: Two cards — "Upload Resume" (opens modal with FileDropZone) and "From My Resumes" (lists saved resumes)
2. **Scoring Loader**: Animated spinner with "Analyzing Your Resume" message
3. **Results Dashboard**:
   - SVG circular progress ring showing overall score (color-coded: green ≥80, amber ≥60, red <60)
   - ATS Friendly/Not Optimized badge
   - Expandable category cards with scores, feedback, and suggestions
   - Side-by-side Strengths and Areas to Improve panels
   - Recommendations grid
   - "Score Another Resume" and "Autofill Builder Form" action buttons

### Score-to-Builder Data Transfer
- When a resume is scored, the parsed data can be transferred to the builder
- `data-transfer.js` converts score module's data format to builder module's format
- Uses `localStorage` for cross-page data transfer with auto-cleanup (keeps last 5)
- Builder detects `?transfer=<id>` query param and merges data into form state

---

## 🎨 UI/UX Design Details

### Theme System
- **Light mode**: Warm cream/beige palette (`#faf5ee`, `#f5efe6`, `#f8f3ea`)
- **Dark mode**: Gray-900 based palette with Tailwind's dark: variants
- Toggle button in navbar (Sun/Moon icons from Lucide)
- Implemented via `useDarkMode` hook (class-based on `<html>` element, persisted in `localStorage`)

### Design Language
- **Primary color**: Purple-600 (`#9333ea`) for buttons, accents, active states
- **Secondary accent**: Gold/amber (`#c07a3a`) for hero highlights
- **Font**: Playfair Display (serif) for hero headline; system/Tailwind defaults elsewhere
- **Glass morphism**: `glass-card` CSS class for frosted glass effect on score results
- **Animations**: `animate-fade-in-up`, `animate-slideDown`, animated card stack on home page with floating drift effect using `requestAnimationFrame`

### Responsive Design
- Mobile-first with Tailwind breakpoints (sm, md, lg, xl)
- Navbar adapts with responsive padding
- Dashboard: 1-col → 2-col → 4-col grid
- Builder: Full-width form on mobile, side-by-side with preview on lg+

---

## 🔐 Environment Variables

### Backend (`.env` file in `backend/` directory)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MONGODB_URL` | ✅ Yes | — | MongoDB Atlas connection string |
| `DATABASE_NAME` | No | `resume_db` | MongoDB database name |
| `JWT_SECRET_KEY` | ✅ Yes | — | Secret key for JWT token signing |
| `JWT_ALGORITHM` | No | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `1440` (24hrs) | JWT token expiry |
| `GEMINI_API_KEY` | ✅ Yes | `""` | Google Gemini API key |
| `FRONTEND_URL` | No | `*` | CORS allowed origin |

### Frontend (`.env` file in `frontend/` directory)

| Variable | Required | Description |
|----------|----------|-------------|
| `VITE_CLERK_PUBLISHABLE_KEY` | ✅ Yes | Clerk publishable key for authentication |
| `VITE_API_BASE_URL` | ✅ Yes | Backend API base URL (e.g., `http://localhost:8000/api`) |

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm or yarn
- MongoDB Atlas account (free tier works)
- Google Cloud account with Gemini API access
- Clerk account (free tier works)

### Backend Setup

```bash
# 1. Navigate to backend
cd backend

# 2. Create virtual environment
python -m venv .venv

# 3. Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Create .env file
# Add: MONGODB_URL, JWT_SECRET_KEY, GEMINI_API_KEY (see Environment Variables section)

# 6. Run the server
uvicorn app.main:app --reload --port 8000
```

👉 Backend runs on: `http://127.0.0.1:8000`
👉 API docs (Swagger): `http://127.0.0.1:8000/docs`

### Frontend Setup

```bash
# 1. Navigate to frontend
cd frontend

# 2. Install dependencies
npm install

# 3. Create .env file
# Add: VITE_CLERK_PUBLISHABLE_KEY, VITE_API_BASE_URL

# 4. Start development server
npm run dev
```

👉 Frontend runs on: `http://localhost:5173`

---

## 🔗 API Base URLs Configured in Frontend

The frontend uses **two different API base URLs** depending on the module:

1. **Builder module** (`builder/api/axios.js`): `http://localhost:3030/api` — ⚠️ Note: The builder pages (`Dashboard.jsx`, `ResumeBuilderPage.jsx`, `Navbar.jsx`) use **direct axios calls to `http://localhost:8000/builder/*`** instead, so this axios instance appears largely unused.

2. **Score module** (`score/services/api.js`): Uses `VITE_API_BASE_URL` environment variable — should be set to `http://localhost:8000/api`.

---

## 🐛 Known Issues & Notes

1. **Dual Auth Systems**: The builder module uses Clerk while the score module has its own JWT auth. This means users need separate accounts for full functionality in the score module's auth-protected features.

2. **`score_controller.py` — `score_saved_resume`**: The `/api/score/from-db/{resume_id}` endpoint references `current_user` without declaring it as a `Depends()` parameter, which would cause a `NameError` at runtime.

3. **Builder Axios Instance Mismatch**: The `builder/api/axios.js` configures `baseURL: "http://localhost:3030/api"`, but actual API calls in builder pages use `http://localhost:8000/builder/*` directly. The axios instance is not used by builder pages.

4. **Legacy JS Controllers**: `backend/app/builder/controllers/GeneratePDF.js` and `GenerateWord.js` are Node.js/Puppeteer-based files that appear to be legacy/unused since the backend is Python-based. PDF/DOCX generation is handled by `score/services/pdf_service.py`.

5. **Client-side Export Stubs**: `frontend/src/builder/lib/export-utils.js` contains mock/stub implementations for PDF and Word generation that produce placeholder content, not real formatted documents.

6. **Template Duplication**: The "minimal" template ID maps to the same `PurpleResume` component as "modern" — it's a placeholder.

---

## 📊 Scoring Categories

When a resume is scored by Gemini AI, it is evaluated across these 5 categories:

| Category | What It Measures |
|----------|------------------|
| **Content Quality** | Clarity, completeness, and relevance of resume content |
| **Format & Structure** | Layout, organization, section ordering, visual hierarchy |
| **Impact & Achievements** | Use of quantifiable results, action verbs, impact statements |
| **Skills Relevance** | Alignment of listed skills with industry/role expectations |
| **ATS Optimization** | Keyword usage, formatting compatibility with ATS parsers |

Each category receives:
- A score (0-100)
- Detailed feedback text
- Specific improvement suggestions

Additionally, the analysis includes:
- **Overall score** (0-100, weighted average)
- **ATS Friendly** flag (boolean)
- **Top 3 Strengths**
- **Top 3 Weaknesses**
- **4+ Actionable Recommendations**

---

## 📜 NPM Scripts (Frontend)

| Script | Command | Description |
|--------|---------|-------------|
| `dev` | `vite --host 0.0.0.0` | Start dev server (accessible on network) |
| `build` | `vite build` | Production build to `dist/` |
| `vercel-build` | `vite build` | Vercel deployment build |
| `preview` | `vite preview` | Preview production build |
| `lint` | `eslint .` | Run ESLint |

---

## 🚢 Deployment Notes

- **Frontend**: Configured for Vercel deployment (`vercel-build` script, `base: "/"` in Vite config)
- **Backend**: Standard FastAPI deployment (Uvicorn, compatible with Railway, Render, AWS, etc.)
- **CORS**: Currently set to allow all origins (`"*"`) — should be restricted in production
- **Database**: MongoDB Atlas (cloud-hosted, connection with TLS and certifi CA bundle)
