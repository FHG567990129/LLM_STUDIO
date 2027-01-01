# LLM Studio – Multi-Provider AI Platform

LLM Studio is an end-to-end multi-provider AI platform that allows users to interact with multiple Large Language Models through a unified application.

The platform follows a **Bring Your Own Key (BYOK)** approach: each user stores their own provider API keys, which are encrypted before they reach the database.

## Key Features

- Multi-provider LLM integration.
- Support for OpenAI, Google Gemini, Anthropic Claude, and Groq.
- Unified provider abstraction architecture.
- Configurable temperature and maximum output tokens.
- Centralized provider error handling.
- Request validation using Pydantic.
- Standardized LLM response format.
- Pytest-based automated testing.
- User registration and login with JWT-based authentication.
- Encrypted, per-user API key management.
- Planned chat history, usage tracking, and cloud deployment.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | FastAPI |
| Frontend | Streamlit (planned) |
| Language | Python 3.12 |
| Database | SQLite, SQLAlchemy |
| Validation | Pydantic |
| LLM Providers | OpenAI, Gemini, Anthropic, Groq |
| Testing | Pytest |
| Containerization | Docker (planned) |
| Authentication | JWT (PyJWT), password hashing with pwdlib |
| Encryption | AES-256-GCM (cryptography) |

## Architecture

```text
User
  |
  v
Streamlit Frontend
  |
  v
FastAPI Backend
  |
  v
LLM Service
  |
  v
Request Validator
  |
  v
Provider Factory
  |
  +---- OpenAI
  +---- Gemini
  +---- Anthropic
  +---- Groq
  |
  v
Standardized LLM Response
```

## Project Status

**Phase 1 – Multi-Provider Architecture**

- [x] Project structure and environment setup
- [x] Dependency and configuration setup
- [x] Provider abstraction architecture
- [x] Four provider integrations
- [x] Centralized provider error handling
- [x] Request validation
- [x] Provider factory and service layer
- [x] Automated tests

**Phase 2 – Authentication and Secure API Key Management**

- [x] SQLite database with SQLAlchemy `User` and `APIKey` models
- [x] User registration with email validation and password hashing
- [x] Login with expiring JWT access tokens (30 minutes by default)
- [x] Protected routes that resolve the current active user from the token
- [x] AES-256-GCM encryption of stored API keys
- [x] Add, update, list, view and delete API keys per user and provider
- [x] API responses never include the stored key
- [x] Automated tests for authentication, encryption, database and key routes

**Latest test status:** 125 passed, 1 skipped.

The skipped test is a live Gemini test that requires explicit activation.

**Upcoming development:**

- Phase 3: LLM backend APIs using each user's stored keys
- Phase 4: Streamlit frontend
- Phase 5: Testing, Docker, and deployment

## API Endpoints

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/api/v1/auth/register` | Create an account | No |
| POST | `/api/v1/auth/login` | Get an access token | No |
| GET | `/api/v1/auth/me` | Current user details | Yes |
| POST | `/api/v1/api-keys/` | Add or update a provider key | Yes |
| GET | `/api/v1/api-keys/` | List your saved providers | Yes |
| GET | `/api/v1/api-keys/{provider}` | Details of one saved key | Yes |
| DELETE | `/api/v1/api-keys/{provider}` | Delete a saved key | Yes |
| GET | `/health` | Health check | No |

Authenticated requests send the header `Authorization: Bearer <access_token>`. Supported providers: `openai`, `gemini`, `anthropic`, `groq`.

## Local Development

### 1. Clone the repository

```bash
git clone https://github.com/FHG567990129/LLM_STUDIO.git
cd LLM_STUDIO
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root (the folder that contains `backend`). Use `backend/.env.example` for the provider and model settings, then add these two required values:

```env
JWT_SECRET_KEY=
API_KEY_ENCRYPTION_KEY=
```

Generate them with:

```powershell
# JWT_SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(48))"

# API_KEY_ENCRYPTION_KEY (32 bytes, URL-safe base64)
python -c "import base64, secrets; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())"
```

Keep the encryption key safe. Saved API keys cannot be decrypted if it is lost or changed.

Set the model names (`OPENAI_MODEL`, `GEMINI_MODEL`, `ANTHROPIC_MODEL`, `GROQ_MODEL`) too, as some tests depend on them.

Never commit your `.env` file or expose API keys publicly.

### 5. Run tests

```powershell
python -m pytest
```

### 6. Start the API

From the `backend` directory:

```powershell
uvicorn app.main:app --reload
```

Interactive API docs are available at `http://127.0.0.1:8000/docs`.

## Security

LLM Studio is designed around a BYOK architecture.

Implemented:

- API keys encrypted with AES-256-GCM before storage.
- Passwords stored only as hashes.
- JWT-based authentication.
- User-level data isolation for stored keys.
- Secrets loaded from a `.env` file that Git ignores.

Planned:

- Using each user's stored key for model requests.

## Project Goal

The goal of LLM Studio is to demonstrate practical AI engineering skills through a modular, extensible, and secure multi-provider LLM application.

---

**Project:** LLM Studio – Multi-Provider AI Platform  
**Status:** Under Active Development
