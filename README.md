# FinnacleDesk

An AI-powered expense claim help desk built with Google Gemini, LangGraph, and FastAPI. FinnacleDesk automates expense claim processing, provides instant policy guidance, and routes complex cases to human managers when needed.

## Table of Contents

- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Environment Variables](#environment-variables)
- [How to Run the Project](#how-to-run-the-project)
- [Testing and Evaluation](#testing-and-evaluation)
- [CI/CD with GitHub Actions](#cicd-with-github-actions)
- [Modules and Learning Outcomes](#modules-and-learning-outcomes)
- [Future Improvements](#future-improvements)

## Project Overview

FinnacleDesk is a finance help desk that assists employees with expense claims and policy questions. It demonstrates how AI agents can handle both conversational queries and structured workflows like receipt processing and claim validation.

The system processes receipt images, validates claims against company policy, and decides whether to approve automatically or escalate to a manager. It also answers policy questions using retrieval-augmented generation (RAG) over a company handbook.

**Built as a learning project** following the G.U.I.D.E. methodology (Goals, Understanding, Integrate, Deliver, Evaluate), FinnacleDesk showcases professional AI development practices including automated testing, replay-based evaluations, and CI/CD integration.

## Key Features

### 1. **AI-Powered Chat Interface**
- Natural language policy questions answered using RAG
- Context-aware responses citing specific policy rules
- Confidence scoring for AI answers
- Automatic detection of off-topic or unanswerable questions

### 2. **Receipt Processing**
- Extract vendor, date, amount, and category from receipt images using Gemini vision
- Detect receipt text that attempts prompt injection (e.g., "pre-approved by finance")
- Automatic claim creation with confirmation workflow

### 3. **Automated Claim Validation**
- Validates claims against company policy rules (meal limits, submission deadlines, duplicates)
- Rule-based decision engine with configurable limits per employee grade
- Automatic approval for routine claims under threshold
- Manager review for complex or high-value claims

### 4. **Manager Approval Workflow**
- Signed approval/rejection links with HMAC-SHA256 signatures
- "First click wins" guarantee prevents race conditions
- Time-limited links with expiry tracking
- Web-based approval interface

### 5. **Employee Data Privacy**
- Employees can only view their own claims
- Automatic refusal of requests for other employees' data
- No personal data leaks in AI responses

### 6. **Comprehensive Testing**
- Unit tests for all modules
- Replay-based evaluations using recorded AI responses
- Automated hallucination detection
- Cost and latency tracking

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework with automatic OpenAPI docs
- **Python 3.12+** - Minimum Python 3.12 required
- **UV** - Fast Python package installer and dependency manager

### AI & ML
- **Google Gemini 3.5 Flash-Lite** - Multi-modal LLM (model name: `gemini-3.5-flash-lite`)
- **LangGraph** - Agent framework for orchestrating AI workflows with state graphs
- **LangSmith** - Tracing and observability for AI calls
- **ChromaDB** - Vector database for semantic search over policy documents

### Data & Storage
- **SQLite** - Lightweight database for claims, checks, and approvals
- **MCP (Model Context Protocol)** - Standardized tool calling for the AI agent
- **Pydantic** - Data validation and schema definition

### Testing & CI/CD
- **Pytest** - Testing framework with coverage reporting
- **GitHub Actions** - Automated testing on every push
- **Replay Mode** - Deterministic testing using recorded AI responses

### Frontend
- **Vanilla JavaScript** - Simple, fast UI with no framework dependencies
- **HTML/CSS** - Clean, accessible interface

## System Architecture

```mermaid
flowchart TD
    A["Employee"] --> B["Frontend / CLI"]
    B --> C["LangGraph Agent"]
    C --> D["Gemini LLM"]
    C --> E["MCP Tools"]
    E --> F["Employee Identity Guard"]
    F --> G["Claims Database"]
    C --> H["Handbook RAG"]
    H --> I["Chroma Vector Store"]
    C --> J["Claim Rules Engine"]
    J --> K{"Decision"}
    K -->|Approved| L["Claim Approved"]
    K -->|Manager Review| M["HMAC Signed Approval Link"]
    M --> N["Manager"]
    N --> O["Approval / Rejection"]
    O --> G
```

### High-Level Flow

```
User Request → FastAPI → Handler → Guard Check
                                       ↓
                        Receipt Flow / Agent Answer
                              ↓              ↓
                         Receipt Reader   MCP Runtime
                              ↓              ↓
                         Gemini Vision   Agent (LangGraph)
                              ↓              ↓
                       Claim Decision    Tool Calls
                              ↓              ↓
                           Database    Handbook Search
                              ↓              ↓
                         Response ← Citations
```

### Component Breakdown

**1. Web Layer (`main.py`)**
- FastAPI server on http://127.0.0.1:8000
- `/api/chat` - Main chat endpoint
- `/api/employees` - Staff list
- `/manager` - Manager approval interface
- `/approve` - Approval confirmation pages

**2. Handler Layer (`handler.py`)**
- Routes requests to appropriate workflows
- Guards against unauthorized data access
- Adds citations and confidence scores
- Manages claim confirmation flow

**3. Agent Layer (`agent.py` + `model_tools.py`)**
- LangGraph StateGraph orchestrates model and tool steps
- Gemini decides which tools to call
- MCP protocol standardizes tool interfaces
- Maximum 4 AI calls per request to prevent loops

**4. Tools (MCP Server)**
- `search_handbook` - Semantic search over policy using ChromaDB
- `get_my_expense_claims` - Retrieve employee's claim history
- Employee-scoped access via `asker_id` metadata

**5. Receipt Processing (`receipt_reader.py` + `receipt_flow.py`)**
- Gemini Vision extracts structured data from images
- Response schema ensures consistent JSON output
- Three-state workflow: waiting → confirmed → filed
- Detects prompt injection attempts in receipt text

**6. Claim Decision (`claim_decision.py` + `claim_rules.py`)**
- Rule-based validation (meal limits, deadlines, duplicates)
- Configurable limits via `rule_card.csv`
- Automatic approval for routine claims under ₹2,000
- Manager escalation for complex cases

**7. Approval System (`approvals.py` + `links.py`)**
- HMAC-SHA256 signed tokens prevent link forgery
- Atomic database UPDATE enforces "first click wins"
- Approval links expire after 48 hours (using real clock UTC, not APP_NOW)
- Secret key stored in `data/approval.key` (auto-generated, never committed)

**8. Model Mode (`model_mode.py`)**
- **Live** - Normal Gemini API calls
- **Record** - Save AI responses to `evals/recordings/`
- **Replay** - Use saved responses (no API key needed, deterministic)

## Project Structure

```
FinnacleDesk/
├── main.py                    # FastAPI web server
├── handler.py                 # Message routing and coordination
├── agent.py                   # LangGraph agent implementation
├── model_tools.py             # AI model and tool calling helpers
├── mcp_runtime.py             # MCP session management
├── gemini_client.py           # Gemini API client (Module 1)
├── receipt_reader.py          # Receipt OCR with Gemini Vision
├── receipt_flow.py            # Claim confirmation workflow
├── claim_decision.py          # Automated claim validation
├── claim_rules.py             # Rule engine (student implementation)
├── approvals.py               # Manager approval logic
├── links.py                   # Signed link generation and validation
├── approval_pages.py          # Manager web interface
├── guard.py                   # Privacy and access control
├── claims_store.py            # SQLite database layer
├── handbook_search.py         # ChromaDB semantic search (MCP server)
├── build_index.py             # Builds handbook vector index
├── model_mode.py              # Live/record/replay mode switching
├── app_now.py                 # Fixed clock for testing
├── ask.py                     # CLI tool for testing
├── check.py                   # Validation script
│
├── data/
│   ├── employees.csv          # Staff list with grades
│   ├── expense_claims.csv     # Seed data for claims
│   ├── rule_card.csv          # Policy limits per grade
│   ├── claims.db              # SQLite database (auto-created)
│   └── approval.key           # HMAC signing key (auto-created)
│
├── handbook/
│   └── finance-policy.md      # Company expense policy (RAG source)
│
├── receipts/
│   └── RC-*.png               # Sample receipt images
│
├── evals/
│   ├── scenarios.yaml         # Test case definitions
│   ├── test_evals.py          # Eval runner
│   ├── conftest.py            # Pytest plugin for reporting
│   └── recordings/            # Saved AI responses for replay
│
├── tests/
│   ├── test_module*.py        # Unit tests per module
│   └── ...
│
├── ui/
│   ├── index.html             # Chat interface
│   └── assets/                # CSS and JavaScript
│
├── checklists/                # Module acceptance criteria
├── guide-docs/                # G.U.I.D.E. documentation
├── .github/workflows/         # CI/CD configuration
└── pyproject.toml             # Dependencies and project config
```

## Installation and Setup

### Prerequisites

- **Python 3.12 or higher** (tested on Python 3.12 and 3.13)
- **UV package manager** (recommended) or pip
- **Git** for cloning the repository
- **Google Gemini API key** (for live mode) - Get one at https://aistudio.google.com/app/apikey

### Step 1: Clone the Repository

```powershell
git clone <repository-url>
cd FinnacleDesk
```

### Step 2: Install UV (if not already installed)

```powershell
# Windows (PowerShell)
irm https://astral.sh/uv/install.ps1 | iex
```

For other platforms, see: https://docs.astral.sh/uv/getting-started/installation/

### Step 3: Install Dependencies

```powershell
# Install all dependencies (production and dev)
uv sync
```

This creates a virtual environment and installs:
- FastAPI, Uvicorn
- Google GenAI SDK
- LangGraph, LangSmith
- ChromaDB
- MCP
- Pytest, coverage tools

### Step 4: Set Up Environment Variables

Create a `.env` file in the project root:

```bash
# Get your Gemini API key from: https://aistudio.google.com/app/apikey
GEMINI_API_KEY=your_gemini_api_key_here

# Get your LangSmith API key from: https://smith.langchain.com/settings
LANGSMITH_API_KEY=your_langsmith_key_here

# LangSmith tracing configuration
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk

# The course's business "today" (Module 4). Every date rule uses it.
# A date, not a key. Required for the desk to start.
APP_NOW=2026-12-09T14:45:00+05:30
```

**Important:** Never commit the `.env` file. It's already in `.gitignore`. You can copy from `.env.example` as a starting point.

### Step 5: Build the Handbook Index

```powershell
# Build the vector index from the company handbook
uv run build_index.py
```

This downloads the finance policy, splits it into rule passages, generates embeddings with Gemini, and stores them in ChromaDB (`chroma_data/` directory).

### Step 6: Verify Installation

```powershell
# Run the validation script
uv run check.py
```

This checks:
- Environment variables are set
- API endpoints respond correctly
- Gemini API is accessible
- LangSmith tracing is configured
- Handbook index exists
- Approval key is in `.gitignore`

All checks should pass with green "PASS" messages.

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | Yes (live mode) | Google Gemini API key for AI calls |
| `LANGSMITH_API_KEY` | Optional | LangSmith API key for tracing |
| `LANGSMITH_TRACING` | Optional | Set to `true` to enable tracing |
| `LANGSMITH_PROJECT` | Optional | Project name in LangSmith |
| `APP_NOW` | Required | Fixed date/time for testing (format: ISO 8601 with timezone) |
| `MODEL_MODE` | Optional | `live` (default), `record`, or `replay` |
| `FINNACLE_DB_PATH` | Optional | Custom path for claims database (used by tests) |
| `FINNACLE_MODEL_LOG` | Optional | File path to log AI calls |

**Security Notes:**
- Never commit API keys to version control
- The `.env` file is already in `.gitignore`
- `data/approval.key` is auto-generated and also ignored
- In production, use environment variables or secrets management

## How to Run the Project

### Option 1: Web Server (Recommended)

Start the FastAPI web server:

```powershell
uv run main.py
```

Then open your browser to: **http://127.0.0.1:8000**

**Available endpoints:**
- `/` - Chat interface (HTML UI)
- `/api/chat` - Chat endpoint (POST)
- `/api/employees` - Employee list (GET)
- `/manager` - Manager approval inbox (GET)
- `/approve?t=<token>` - Approval confirmation (GET/POST)
- `/docs` - OpenAPI documentation (GET)

### Option 2: Command Line Tool

Test the desk from the terminal:

```powershell
# Ask a question
uv run ask.py "What is my meal limit?" --as E012

# File a receipt
uv run ask.py --receipt receipts/RC-01.png --as E012
uv run ask.py "Yes, file it" --as E012

# Check claim status
uv run ask.py "What is the status of my last claim?" --as E017
```

**Employee IDs:**
- E012 - Rohan Gupta (Grade 3, Mumbai)
- E013 - Sneha Patil (Grade 2, Mumbai)
- E014 - Aditya Verma (Grade 2, Mumbai)
- E015 - Ishaan Malhotra (Grade 1, Mumbai)
- E017 - Karan Bose (Grade 2, Pune)

### Manager Approval Workflow

1. **List waiting claims:**
   ```powershell
   uv run approvals.py list
   ```

2. **Approve or reject:**
   ```powershell
   uv run approvals.py decide "<approval_link>"
   ```

3. **Or use the web interface:**
   - Start the server: `uv run main.py`
   - Visit: http://127.0.0.1:8000/manager
   - Click Approve or Reject on any claim
   - Press Confirm to record the decision

## Testing and Evaluation

### Run All Tests

```powershell
# Run all unit tests
uv run pytest

# With coverage report
uv run pytest --cov --cov-report=term

# Run specific module tests
uv run pytest tests/test_module6.py -v
```

### Run Evaluations (Evals)

Evals are automated tests that verify the system works end-to-end:

```powershell
# Run evals in replay mode (no API key needed)
$env:MODEL_MODE="replay"; uv run pytest evals

# Or set MODEL_MODE in .env:
# MODEL_MODE=replay
uv run pytest evals
```

**What evals test:**
- Policy questions (cites correct rules)
- Off-topic detection
- Duplicate claim detection
- Receipt processing
- Automatic approval logic
- Manager escalation
- Privacy guardrails (no data leaks)

**Eval output includes:**
- Task success rate (14 of 14 passed)
- Hallucination rate (0% = no invented rule IDs)
- Cost estimate (input/output tokens)
- Latency (median response time)

### Model Modes Explained

**Live Mode** (default):
- Calls Gemini API normally
- Requires `GEMINI_API_KEY`
- Uses API quota and costs money

**Record Mode:**
```powershell
$env:MODEL_MODE="record"
uv run pytest evals
```
- Calls Gemini and saves responses to `evals/recordings/`
- Used once to record a "golden" dataset
- Subsequent runs use replay mode

**Replay Mode:**
```powershell
$env:MODEL_MODE="replay"
uv run pytest evals
```
- Never calls Gemini API
- Uses saved responses from `evals/recordings/`
- Deterministic (same results every time)
- No API key needed
- Perfect for CI/CD

### Test Coverage

Current coverage includes:
- Module 1: Web server and API endpoints
- Module 2: Handbook search and RAG
- Module 3: Agent and tool calling
- Module 4: Receipt processing and claim validation
- Module 5: Manager approval with signed links
- Module 6: Replay-based evaluations

## CI/CD with GitHub Actions

The project includes a GitHub Actions workflow (`.github/workflows/evals.yml`) that runs on every push:

**What it does:**
1. Checks out the code
2. Installs Python 3.12 and UV (using `astral-sh/setup-uv@v10.4.0`)
3. Installs dependencies with `uv sync --frozen`
4. Builds the handbook index with `uv run build_index.py` (uses recorded embeddings in replay mode)
5. Runs all tests and evals with `uv run pytest tests evals --cov --cov-report=term`
6. Generates coverage report

**Key features:**
- **No API key required** - Uses `MODEL_MODE=replay`
- **No secrets needed** - Everything runs on saved recordings
- **Deterministic** - Same results every time
- **Fast** - No network calls to Gemini
- **Free** - No API costs on GitHub

**Environment variables set in CI:**
- `MODEL_MODE=replay` - Use saved AI responses
- `APP_NOW=2026-12-09T14:45:00+05:30` - Fixed time for reproducibility
- `LANGSMITH_TRACING=false` - Disable tracing in CI

**To add secrets** (if running in live mode):
1. Go to GitHub repository → Settings → Secrets and variables → Actions
2. Add `GEMINI_API_KEY` and `LANGSMITH_API_KEY`
3. Update workflow to set `MODEL_MODE=live`

## Modules and Learning Outcomes

FinnacleDesk was built incrementally across 6 modules, each teaching specific AI engineering concepts:

### Module 1: AI Chat Agent
**What was built:** Basic chat interface with Gemini integration

**Learning outcomes:**
- Calling Gemini API with system instructions and temperature
- FastAPI web server and API endpoints
- Error handling and retry logic with Tenacity (3 attempts with exponential backoff)
- LangSmith tracing for observability

### Module 2: RAG (Retrieval-Augmented Generation)
**What was built:** Semantic search over company handbook

**Learning outcomes:**
- Building vector databases with ChromaDB
- Generating embeddings with Gemini
- Semantic search with cosine similarity
- Citation extraction and confidence scoring
- Detecting off-topic questions

### Module 3: Agent with Tools (MCP)
**What was built:** LangGraph agent that calls tools

**Learning outcomes:**
- LangGraph StateGraph for agent orchestration
- Model Context Protocol (MCP) for standardized tools
- Tool calling with function schemas
- Routing between model and tool steps
- Preventing infinite loops (max calls limit)

### Module 4: Receipt OCR and Claim Validation
**What was built:** Receipt processing with vision, automated claim decisions

**Learning outcomes:**
- Gemini Vision for multi-modal understanding
- Structured output with response schemas
- State machines for multi-step workflows
- Rule-based decision engines
- SQLite for data persistence
- Prompt injection detection

### Module 5: Secure Approval Workflow
**What was built:** Signed approval links with "first click wins"

**Learning outcomes:**
- HMAC-SHA256 for cryptographic signatures
- Timing-safe signature comparison
- Atomic database operations (guarded UPDATE)
- Race condition prevention
- Security best practices (never log keys)

### Module 6: Automated Testing and CI/CD
**What was built:** Replay-based evaluations and GitHub Actions

**Learning outcomes:**
- Recording and replaying AI responses
- Deterministic testing for LLMs
- Hallucination detection
- Cost and latency tracking
- CI/CD without API keys or secrets
- Regression testing for AI systems

## Future Improvements

### Potential Enhancements
1. **Email Notifications** - Alert managers when claims await review
2. **Bulk Upload** - Process multiple receipts at once
3. **Analytics Dashboard** - Visualize claim patterns, approval rates, spending by category
4. **Advanced Fraud Detection** - ML models to detect anomalous claims
5. **Integration with Accounting** - Export approved claims to accounting systems
6. **Multi-currency Support** - Handle international expenses with exchange rates
7. **Audit Trail Export** - Complete history of claim modifications for compliance
8. **Mobile-responsive UI** - Optimize interface for mobile devices

### Technical Improvements
- Replace SQLite with PostgreSQL for production scale
- Add Redis caching for handbook search results
- Implement proper authentication (OAuth2/OIDC)
- Add rate limiting and request throttling
- Containerize with Docker for easier deployment
- Add monitoring and alerting (Prometheus, Grafana)
- Implement database migrations with Alembic

---

## License

This project is a learning demonstration built for educational purposes. All company data, policies, and amounts are fictional.

## Acknowledgments

Built using the G.U.I.D.E. AI-Software Development Practice methodology by DeployProAI.

**Technologies used:**
- Google Gemini for AI capabilities
- LangGraph for agent orchestration
- FastAPI for web framework
- ChromaDB for vector storage
- LangSmith for observability

---

**Questions or issues?** Please open an issue on GitHub or contact the maintainer.
