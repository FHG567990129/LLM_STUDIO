# LLM Studio – Multi-Provider AI Platform

LLM Studio is an end-to-end multi-provider AI platform that allows users to interact with multiple Large Language Models through a unified application.

The platform follows a **Bring Your Own Key (BYOK)** approach, allowing each user to connect their own API credentials and use supported AI providers.

## Key Features

- Multi-provider LLM integration.
- Support for OpenAI, Google Gemini, Anthropic Claude, and Groq.
- Unified provider abstraction architecture.
- Configurable temperature and maximum output tokens.
- Centralized provider error handling.
- Request validation using Pydantic.
- Standardized LLM response format.
- Pytest-based automated testing.
- Planned secure user authentication and API key management.
- Planned chat history, usage tracking, and cloud deployment.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | FastAPI |
| Frontend | Streamlit |
| Language | Python 3.12 |
| Database | SQLite, SQLAlchemy |
| Validation | Pydantic |
| LLM Providers | OpenAI, Gemini, Anthropic, Groq |
| Testing | Pytest |
| Containerization | Docker |
| Authentication | JWT (planned) |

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

**Latest test status:** 65 passed, 1 skipped.

The skipped test is a live Gemini test that requires explicit activation.

**Upcoming development:**

- Phase 2: User authentication and secure API key management
- Phase 3: Database integration and backend APIs
- Phase 4: Streamlit frontend
- Phase 5: Testing, Docker, and deployment

## Local Development

### 1. Clone the repository

```bash
git clone https://github.com/FHG567990129/LLM_PLAYGROUND.git
cd LLM_PLAYGROUND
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

Create a `.env` file in the backend directory and configure your provider credentials and model settings.

Never commit your `.env` file or expose API keys publicly.

### 5. Run tests

```powershell
python -m pytest
```

## Security

LLM Studio is designed around a BYOK architecture. Each user will use their own provider credentials.

Planned security measures include:

- Encrypted API key storage.
- Password hashing.
- JWT-based authentication.
- User-level data isolation.
- Secure secret management.
- No API keys in application logs.

## Project Goal

The goal of LLM Studio is to demonstrate practical AI engineering skills through a modular, extensible, and secure multi-provider LLM application.

---

**Project:** LLM Studio – Multi-Provider AI Platform  
**Status:** Under Active Development
