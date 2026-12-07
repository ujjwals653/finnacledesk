# FinnacleDesk

An AI-powered employee service desk for handling FinWorks Finance policy questions and expense claims. Built with FastAPI, Google Gemini, LangGraph, and ChromaDB.

## Overview

FinnacleDesk helps employees with:
- **Finance Policy Questions**: Search the FinWorks Finance Policy handbook with AI-powered semantic search and citation verification
- **Expense Claims**: Upload receipt photos, automatically extract information, and get instant approvals or flag claims for manager review
- **Claim Tracking**: View status of submitted expense claims

The system uses Google's Gemini AI model with a tool-calling architecture, allowing the AI to decide which tools to call (handbook search, expense claim retrieval) to answer employee questions accurately.

## Architecture

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        UI[Web UI<br/>index.html]
        CLI[CLI<br/>ask.py]
    end

    subgraph "API Layer"
        API[FastAPI Server<br/>main.py]
        Handler[Message Handler<br/>handler.py]
    end

    subgraph "AI Agent Layer"
        Agent[LangGraph Agent<br/>agent.py]
        Tools[Model Tools<br/>model_tools.py]
        Guard[Safety Guard<br/>guard.py]
    end

    subgraph "MCP Server"
        MCP[FastMCP Server<br/>mcp_runtime.py]
        Search[Handbook Search<br/>search_handbook]
        Claims[Get Claims<br/>get_my_expense_claims]
    end

    subgraph "Receipt Processing"
        ReceiptFlow[Receipt Flow<br/>receipt_flow.py]
        ReceiptReader[Receipt Reader<br/>receipt_reader.py]
        ClaimDecision[Claim Decision<br/>claim_decision.py]
        ClaimRules[Claim Rules<br/>claim_rules.py]
    end

    subgraph "Data Layer"
        ClaimsDB[(Claims Store<br/>claims_store.py)]
        ChromaDB[(ChromaDB<br/>Vector Index)]
        Handbook[Finance Handbook<br/>finance-policy.md]
        Employees[(Employee CSV<br/>employees.csv)]
    end

    subgraph "External Services"
        Gemini[Google Gemini API]
        LangSmith[LangSmith Tracing]
    end

    UI -->|POST /api/chat| API
    CLI -->|Direct Call| Handler
    API -->|Route Request| Handler
    Handler -->|Safety Check| Guard
    Handler -->|Image Upload| ReceiptFlow
    Handler -->|Text Message| Agent
    Handler -->|Add Citations| ChromaDB

    Agent -->|StateGraph| Tools
    Tools -->|MCP Protocol| MCP
    MCP -->|Tool: search_handbook| Search
    MCP -->|Tool: get_my_expense_claims| Claims

    Search -->|Vector Search| ChromaDB
    Claims -->|Retrieve| ClaimsDB

    ReceiptFlow -->|Extract Data| ReceiptReader
    ReceiptFlow -->|Decide Claim| ClaimDecision
    ClaimDecision -->|Apply Rules| ClaimRules
    ReceiptFlow -->|Save| ClaimsDB

    Tools -.->|API Calls| Gemini
    Agent -.->|Tracing| LangSmith
    ReceiptReader -.->|Vision API| Gemini

    style UI fill:#e1f5ff
    style CLI fill:#e1f5ff
    style API fill:#fff4e1
    style Handler fill:#fff4e1
    style Agent fill:#ffe1f5
    style MCP fill:#f0e1ff
    style ClaimsDB fill:#e1ffe1
    style ChromaDB fill:#e1ffe1
    style Gemini fill:#ffe1e1
    style LangSmith fill:#ffe1e1
```

### Request Flow: Chat Message Processing

```mermaid
sequenceDiagram
    actor User
    participant UI as Web UI
    participant API as FastAPI
    participant Handler as Message Handler
    participant Guard as Safety Guard
    participant Agent as LangGraph Agent
    participant MCP as MCP Server
    participant Tool as MCP Tool
    participant Gemini as Gemini API
    participant DB as Data Store

    User->>UI: Type question
    UI->>API: POST /api/chat
    API->>Handler: handle(message, asker)
    
    Handler->>Guard: refusal_for(text)
    Guard-->>Handler: None (safe)
    
    Handler->>Agent: answer(session, text, asker_id)
    
    loop AI Agent Loop (max 4 iterations)
        Agent->>Gemini: call_model(messages, tools)
        Gemini-->>Agent: response + tool_calls
        
        alt Tool Calls Present
            loop For Each Tool Call
                Agent->>MCP: call_tool(name, args, asker_id)
                MCP->>Tool: execute tool
                
                alt search_handbook
                    Tool->>DB: vector search
                    DB-->>Tool: passages
                else get_my_expense_claims
                    Tool->>DB: get claims
                    DB-->>Tool: claims list
                end
                
                Tool-->>MCP: tool result
                MCP-->>Agent: tool result
            end
            Agent->>Gemini: call_model (with tool results)
        else No Tool Calls
            Note over Agent: Exit loop
        end
    end
    
    Agent-->>Handler: reply + steps + tokens + tool_results
    Handler->>Handler: add_citations(response)
    Handler-->>API: response
    API-->>UI: JSON response
    UI-->>User: Display reply + citations
```

### Request Flow: Receipt Upload and Claim Processing

```mermaid
sequenceDiagram
    actor User
    participant UI as Web UI
    participant API as FastAPI
    participant Handler as Message Handler
    participant ReceiptFlow as Receipt Flow
    participant ReceiptReader as Receipt Reader
    participant Gemini as Gemini API
    participant ClaimDecision as Claim Decision
    participant ClaimRules as Claim Rules
    participant ClaimsDB as Claims Store
    participant Approvals as Approval System

    User->>UI: Upload receipt photo
    UI->>API: POST /api/chat (with image)
    API->>Handler: handle(message, asker)
    Handler->>ReceiptFlow: handle_image(message, employee)
    
    ReceiptFlow->>ReceiptFlow: Validate image type
    ReceiptFlow->>ReceiptReader: read_receipt(image_bytes, mime)
    
    loop Retry up to 3 times
        ReceiptReader->>Gemini: Extract vendor, date, amount, category
        Gemini-->>ReceiptReader: Structured data
    end
    
    ReceiptReader-->>ReceiptFlow: receipt data
    ReceiptFlow->>ClaimsDB: save_waiting_claim(employee_id, claim)
    ReceiptFlow-->>Handler: Confirmation prompt + choices
    Handler-->>API: Response with choices
    API-->>UI: Display confirmation
    UI-->>User: "Yes, file it" or "Cancel"
    
    User->>UI: Click "Yes, file it"
    UI->>API: POST /api/chat
    API->>Handler: handle(message, asker)
    Handler->>ReceiptFlow: handle_waiting(text, employee)
    
    ReceiptFlow->>ClaimsDB: get_waiting_claim(employee_id)
    ReceiptFlow->>ClaimDecision: decide(claim)
    ClaimDecision->>ClaimRules: decide_claim(claim, rules, earlier_claims)
    
    ClaimRules->>ClaimRules: Check FIN-001 (meal limit)
    ClaimRules->>ClaimRules: Check FIN-003 (deadline)
    ClaimRules->>ClaimRules: Check FIN-008 (duplicate)
    ClaimRules-->>ClaimDecision: decision + checks
    
    ClaimDecision-->>ReceiptFlow: decision result
    ReceiptFlow->>ClaimsDB: save_decided_claim(claim, result)
    
    alt Decision: Approved
        ReceiptFlow-->>Handler: "Approved automatically (AUTO-001)"
    else Decision: Refused
        ReceiptFlow-->>Handler: "Refused (FIN-XXX)"
    else Decision: Manager Review
        ReceiptFlow->>Approvals: request_approval(claim_id)
        Approvals-->>ReceiptFlow: Approval links created
        ReceiptFlow-->>Handler: "Marked for manager's review"
    end
    
    Handler-->>API: Response with decision + checks
    API-->>UI: Display result
    UI-->>User: Show decision and rules checked
```

### Data Architecture

```mermaid
erDiagram
    EMPLOYEES {
        string employee_id PK
        string name
        string title
        string department
        string location
        string grade
    }
    
    CLAIMS {
        string claim_id PK
        string employee_id FK
        date expense_date
        string vendor
        string category
        float amount
        string status
        string decided_by
        date submitted_on
        string instructions_found
        text printed_text
        bool confirmed
    }
    
    WAITING_CLAIMS {
        string employee_id PK
        string vendor
        date expense_date
        float amount
        string category
        string instructions_found
        text printed_text
    }
    
    APPROVALS {
        string approval_id PK
        string claim_id FK
        string created_at
        string status
        string token
    }
    
    HANDBOOK_INDEX {
        string id PK
        string rule_id
        string title
        text text
        string source
        vector embedding
        dict metadata
    }
    
    EMPLOYEES ||--o{ CLAIMS : "submits"
    EMPLOYEES ||--o| WAITING_CLAIMS : "has"
    CLAIMS ||--o| APPROVALS : "requires"
```

### Component Architecture

```mermaid
graph TB
    subgraph "Module 1: Basic Chat"
        M1A[FastAPI Server]
        M1B[Web UI]
        M1C[Gemini Client]
    end
    
    subgraph "Module 2: Handbook Search"
        M2A[ChromaDB Index]
        M2B[Handbook Search]
        M2C[Build Index Script]
        M2D[Citation System]
    end
    
    subgraph "Module 3: Agentic Tools"
        M3A[LangGraph Agent]
        M3B[MCP Server]
        M3C[search_handbook Tool]
        M3D[get_my_expense_claims Tool]
    end
    
    subgraph "Module 4: Receipt Processing"
        M4A[Receipt Reader]
        M4B[Claim Decision]
        M4C[Claim Rules]
        M4D[Claims Store]
    end
    
    subgraph "Module 5: Approval System"
        M5A[Approval Pages]
        M5B[Approval Links]
        M5C[Manager Interface]
    end
    
    subgraph "Module 6: Automated Testing"
        M6A[Eval Scenarios]
        M6B[Model Replay Mode]
        M6C[Test Runner]
        M6D[CI/CD Pipeline]
    end
    
    M1A --> M1B
    M1A --> M1C
    M2A --> M2B
    M2C --> M2A
    M2B --> M2D
    M3A --> M3B
    M3B --> M3C
    M3B --> M3D
    M3C --> M2B
    M3D --> M4D
    M4A --> M4D
    M4B --> M4C
    M4B --> M4D
    M5A --> M4D
    M5B --> M5A
    M6A --> M6B
    M6C --> M6A
    M6D --> M6C

    style M1A fill:#e3f2fd
    style M2A fill:#f3e5f5
    style M3A fill:#e8f5e9
    style M4A fill:#fff3e0
    style M5A fill:#fce4ec
    style M6A fill:#f1f8e9
```

### Technology Stack

```mermaid
graph LR
    subgraph "Frontend"
        HTML[HTML5]
        CSS[CSS3]
        JS[JavaScript]
        Font1[Bricolage Grotesque]
        Font2[IBM Plex Mono]
    end
    
    subgraph "Backend Framework"
        FastAPI[FastAPI]
        Uvicorn[Uvicorn]
        Pydantic[Pydantic]
    end
    
    subgraph "AI & ML"
        Gemini[Google Gemini API]
        LangGraph[LangGraph 1.2.16]
        MCP[MCP 1.30.0]
        ChromaDB[ChromaDB 1.5.9]
    end
    
    subgraph "Utilities"
        Python[Python 3.12+]
        DotEnv[python-dotenv]
        Tenacity[tenacity]
        HTTPX[httpx]
    end
    
    subgraph "Observability"
        LangSmith[LangSmith]
    end
    
    subgraph "Testing"
        Pytest[pytest 9.2.0]
        Coverage[pytest-cov 7.1.0]
    end
    
    subgraph "Package Manager"
        UV[uv]
    end

    style FastAPI fill:#009688
    style Gemini fill:#4285f4
    style LangGraph fill:#8bc34a
    style ChromaDB fill:#ff9800
    style Python fill:#3776ab
```

## Key Features

### 1. Handbook Search with Citations
- Semantic search powered by ChromaDB vector database
- Gemini embeddings for accurate retrieval
- Citation verification with confidence scoring
- Returns rule IDs (e.g., FIN-001) with source text

### 2. Receipt Processing
- Automatic receipt data extraction using Gemini Vision
- Three-rule claim validation:
  - **FIN-001**: Meal limit by employee grade
  - **FIN-003**: 30-day deadline enforcement
  - **FIN-008**: Duplicate detection
- Interactive confirmation workflow with correction support

### 3. Agentic AI Architecture
- LangGraph state machine for multi-step reasoning
- Model Context Protocol (MCP) for tool integration
- Dynamic tool calling based on user questions
- Safety guardrails for inappropriate requests

### 4. Manager Approval System
- Automatic approval for claims within policy
- Secure token-based approval links for managers
- One-click approve/reject workflow
- Audit trail for all decisions

### 5. Testing & Quality Assurance
- 62+ automated tests
- Evaluation scenarios for regression testing
- Model replay mode for consistent, cost-free CI/CD
- Hallucination detection and cost tracking

## Project Structure

```
FinnacleDesk/
├── main.py                  # FastAPI server entry point
├── handler.py               # Central message handler
├── agent.py                 # LangGraph agent (Module 3)
├── model_tools.py           # Tool calling helpers
├── mcp_runtime.py           # MCP session management
├── guard.py                 # Safety guardrails
│
├── handbook_search.py       # ChromaDB search (Module 2)
├── build_index.py           # Index builder script
│
├── receipt_flow.py          # Receipt workflow (Module 4)
├── receipt_reader.py        # Gemini Vision extraction
├── claim_decision.py        # Claim decision logic
├── claim_rules.py           # Business rules implementation
├── claims_store.py          # Claims database
│
├── approvals.py             # Approval system (Module 5)
├── approval_pages.py        # Manager UI routes
│
├── finnacle_mcp_server/     # MCP server implementation
│   ├── server.py            # FastMCP tool definitions
│   ├── __main__.py          # MCP server entry
│   └── __init__.py
│
├── ui/                      # Web interface
│   ├── index.html           # Chat interface
│   └── assets/              # CSS, JS, fonts
│
├── data/
│   └── employees.csv        # Employee database
│
├── handbook/
│   └── finance-policy.md    # FinWorks Finance Policy
│
├── chroma_data/             # ChromaDB vector index
│
├── receipts/                # Test receipt images
│
├── tests/                   # Pytest test suite
│   ├── test_module1.py
│   ├── test_module2.py
│   ├── test_module3.py
│   ├── test_module4.py
│   ├── test_module5.py
│   └── test_module6.py
│
├── evals/                   # Evaluation suite (Module 6)
│   ├── scenarios.yaml       # Test scenarios
│   ├── test_evals.py        # Eval test runner
│   ├── conftest.py          # Pytest configuration
│   └── recordings/          # Recorded Gemini responses
│
├── guide-docs/              # G.U.I.D.E. documentation
│   ├── audit.md             # Development audit trail
│   ├── guide-state.md       # Current module state
│   ├── discover/            # Requirements & plans
│   └── build/               # Code generation plans
│
├── .github/
│   └── workflows/
│       └── evals.yml        # CI/CD pipeline
│
├── pyproject.toml           # Project dependencies
├── .env.example             # Environment template
└── README.md                # This file
```

## Setup

### Prerequisites

- **Python 3.12 or higher**
- **uv** package manager ([Installation](https://docs.astral.sh/uv/getting-started/installation/))
- **Google Gemini API key** ([Get one](https://aistudio.google.com/app/apikey))
- **LangSmith API key** ([Get one](https://smith.langchain.com/settings))

### Installation

1. **Clone the repository**
   ```bash
   cd FinnacleDesk
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```

3. **Configure API keys**
   
   Edit `.env` and add your keys:
   ```env
   GEMINI_API_KEY=your_gemini_key_here
   LANGSMITH_API_KEY=your_langsmith_key_here
   LANGSMITH_TRACING=true
   LANGSMITH_PROJECT=finnacledesk
   ```

4. **Install dependencies**
   ```bash
   uv sync
   ```

5. **Build the handbook index**
   ```bash
   uv run build_index.py
   ```

6. **Verify setup**
   ```bash
   uv run check.py
   ```
   All checks should show **PASS**.

### Running the Application

**Start the server:**
```bash
uv run main.py
```

**Access the web interface:**
```
http://127.0.0.1:8000
```

**Test from command line:**
```bash
uv run ask.py "What is my meal limit?" --as E012
```

**Continue a conversation:**
```bash
uv run ask.py "What about Grade 2?" --as E012 --continue
```

## Usage Examples

### Ask a Handbook Question
```bash
uv run ask.py "What is the meal limit for Grade 3?" --as E012
```

**Response includes:**
- Answer with rule citations (e.g., FIN-001)
- Confidence level (verified/partial/unsure)
- Source passages from handbook

### Upload a Receipt
Via the web UI:
1. Select your employee ID
2. Click the camera icon
3. Upload a receipt image (PNG, JPEG, or WebP)
4. Review extracted details
5. Click "Yes, file it" to submit

**The system will:**
- Extract vendor, date, amount, and category
- Check against three business rules
- Approve automatically if within policy
- Flag for manager review if needed
- Reject if duplicate or past deadline

### View Your Claims
```bash
uv run ask.py "Show my expense claims" --as E012
```

**Returns:**
- All claims for the employee
- Status of each claim (approved, pending, rejected)
- Submission dates and amounts

### Correct Receipt Data
If the system misreads a receipt, you can correct it:
```
total 1240
```
```
date 2026-12-07
```
```
vendor Cafe Aroma
```

## Testing

### Run All Tests
```bash
uv run pytest
```

### Run Module-Specific Tests
```bash
uv run pytest tests/test_module2.py
```

### Run with Coverage
```bash
uv run pytest --cov
```

### Run Evaluation Suite
```bash
MODEL_MODE=replay uv run pytest evals
```

The eval suite tests:
- Task success rate
- Hallucination detection
- Cost tracking
- Latency measurement

## Development

### Project Built with G.U.I.D.E. Methodology

This project was developed using the **G.U.I.D.E. AI-Software Development Practice**, a classroom workflow that ensures:

- **G**oals and guardrails: Clear requirements and safety constraints
- **U**nderstanding: User stories and acceptance criteria
- **I**ntegrate: Execution and code generation plans
- **D**eliver: Code with comprehensive testing
- **E**valuate: Audit trails and quality checks

Each module follows a structured workflow:
1. Requirements → 2. Execution Plan → 3. Code Generation Plan → 4. Code & Test → 5. Finish

### Module Breakdown

| Module | Focus | Key Files |
|--------|-------|-----------|
| Module 1 | Basic chat with Gemini | `main.py`, `handler.py`, `gemini_client.py` |
| Module 2 | Handbook search & citations | `handbook_search.py`, `build_index.py` |
| Module 3 | Agentic tools with LangGraph | `agent.py`, `model_tools.py`, `mcp_runtime.py` |
| Module 4 | Receipt processing & claims | `receipt_flow.py`, `claim_rules.py` |
| Module 5 | Manager approval system | `approvals.py`, `approval_pages.py` |
| Module 6 | Automated evals & CI/CD | `evals/`, `.github/workflows/` |

### Code Quality Standards

- **Type hints** throughout the codebase
- **Docstrings** for all public functions
- **Error handling** with logging
- **Security**: API keys in `.env`, never in code
- **Testing**: 62+ tests with 100% critical path coverage

### Architecture Principles

1. **Separation of Concerns**: Each module has a single responsibility
2. **MCP Protocol**: Tool integration via standardized protocol
3. **Stateless Design**: Each request is independent
4. **Safety First**: Guard rails before any AI call
5. **Traceability**: LangSmith integration for observability

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GEMINI_API_KEY` | Yes | - | Google Gemini API key |
| `LANGSMITH_API_KEY` | Yes | - | LangSmith tracing key |
| `LANGSMITH_TRACING` | No | `true` | Enable LangSmith tracing |
| `LANGSMITH_PROJECT` | No | `finnacledesk` | LangSmith project name |
| `MODEL_MODE` | No | `live` | `live`, `record`, or `replay` |

### Model Modes

- **live**: Real Gemini API calls (default)
- **record**: Call Gemini and save responses to disk
- **replay**: Use saved responses, no API calls (CI/CD)

## Troubleshooting

### "FAIL: Missing .env settings"
Create `.env` from `.env.example` and add your API keys.

### "FAIL: Handbook index not found"
Run `uv run build_index.py` to build the vector index.

### "FAIL: Gemini test call failed"
- Verify your `GEMINI_API_KEY` is correct
- Check internet connectivity
- Ensure the API key is enabled in Google AI Studio

### Port 8000 already in use
Stop other servers on port 8000, or edit `main.py` to change the port.

### Receipt upload fails
Supported formats: PNG, JPEG, WebP. Max file size: 10MB.

## Performance

- **Average Response Time**: 2-4 seconds
- **Token Usage**: ~500-1000 tokens per interaction
- **Vector Search**: < 100ms for 5 results
- **Receipt Processing**: 3-5 seconds for extraction + decision

## Security

- API keys stored in `.env`, never committed
- Employee ID validation against CSV
- MCP server isolation in separate process
- Secure approval tokens with 7-day expiry
- Input validation on all endpoints

## Observability

### LangSmith Tracing
Every request is traced with:
- Input/output messages
- Tool calls and results
- Token usage and latency
- Error details

View traces at: https://smith.langchain.com

### Logging
Structured logs for:
- API requests
- Tool invocations
- Claim decisions
- Errors and warnings

## Contributing

This is a classroom project. The workflow follows G.U.I.D.E. principles:
1. Write requirements before code
2. Get approval at each stage
3. Test everything before commit
4. Document decisions in `guide-docs/audit.md`

## License

Educational project. All rights reserved by DeployProAI.

## Acknowledgments

- **G.U.I.D.E. AI-SDP**: Powered by DeployProAI
- **Google Gemini**: AI model and embeddings
- **LangChain/LangGraph**: Agent framework
- **ChromaDB**: Vector database
- **FastMCP**: MCP server framework

---

**Built with G.U.I.D.E. AI-Software Development Practice**  
*Classroom Edition - Three-Day Course*

For detailed setup instructions, see [SETUP.md](SETUP.md).
