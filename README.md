# SupportSync

An end-to-end **Forward Deployed Engineer (FDE) project** that transforms a notebook-style Agentic RAG workflow into a functional internal IT Support Copilot using **LangGraph, FastAPI, Pinecone, Groq, Tavily, FastEmbed, HTML, CSS, and JavaScript**.

SupportSync helps employees find accurate answers to internal IT-related questions by retrieving information from private company documents, evaluating the retrieved evidence, and using external web search only when internal knowledge is insufficient.

---

## 1. Business Problem

### Customer

**Nexus** — a fictional retail company with 3,000 employees.

### Problem

The internal IT department maintains several documents, including:

- VPN configuration instructions
- Password and MFA policies
- Software installation guidelines
- Laptop troubleshooting guides
- Internal IT support runbooks

Despite having this documentation, employees continue creating repetitive support tickets because:

- They cannot easily locate the correct documentation.
- Traditional keyword search often returns irrelevant results.
- Generic chatbots can generate unsupported or inaccurate answers.
- Internal documents may not contain the latest external information.
- Some questions require information from current public sources.

### Example Scenarios

**Scenario 1: Internal Knowledge**

An employee asks:

> How do I connect to the company VPN from home?

The answer exists in the private company knowledge base. SupportSync retrieves the relevant internal documentation and generates an answer without accessing the public internet.

**Scenario 2: External Knowledge**

An employee asks:

> What is the latest Microsoft Teams outage guidance?

If the internal knowledge base does not contain sufficient evidence, SupportSync can search the web using Tavily, evaluate the retrieved results, and generate an answer based on relevant external information.

### Business Goal

Build an IT Support Copilot that:

1. Prioritizes trusted internal company documentation.
2. Evaluates the relevance and quality of retrieved evidence.
3. Uses external web search when private knowledge is insufficient.
4. Rewrites weak queries and retries retrieval when necessary.
5. Generates answers grounded in retrieved information.
6. Exposes the decision-making trace for transparency and debugging.
7. Allows authorized administrators to upload new company documents.

---

## 2. Why This Is an FDE Project

A Forward Deployed Engineer does more than build an isolated AI model or notebook.

The objective is to understand a customer's operational problem and translate it into a working software solution.

SupportSync demonstrates this process:

```text
Customer Problem
      |
      v
Requirements & Problem Analysis
      |
      v
Solution Architecture
      |
      v
Knowledge Base Integration
      |
      v
Agentic RAG Development
      |
      v
Backend API Development
      |
      v
Frontend Development
      |
      v
Security & Testing
      |
      v
Working IT Support Copilot
```

The project combines AI engineering, backend development, knowledge integration, and user-facing application development.

---

## 3. System Architecture

```text
                 +----------------------+
                 |    Employee / User   |
                 +----------+-----------+
                            |
                            v
                 +----------------------+
                 |   HTML / CSS / JS    |
                 |      Web UI          |
                 +----------+-----------+
                            |
                            | HTTP Requests
                            v
                 +----------------------+
                 |       FastAPI        |
                 |     Backend API      |
                 +----------+-----------+
                            |
                            v
                 +----------------------+
                 |      LangGraph       |
                 |  Agentic RAG Workflow|
                 +----------+-----------+
                            |
               +------------+------------+
               |                         |
               v                         v
      +------------------+      +------------------+
      |  Private KB      |      |   Tavily Search  |
      |    Pinecone      |      |   External Web   |
      +--------+---------+      +--------+---------+
               |                         |
               +------------+------------+
                            |
                            v
                 +----------------------+
                 |       Groq LLM       |
                 | Evidence-Based Answer|
                 +----------+-----------+
                            |
                            v
                 +----------------------+
                 | Answer + Trace       |
                 | + Source Information |
                 +----------------------+
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| Frontend | Accepts employee questions and displays answers and execution traces |
| FastAPI | Handles HTTP requests, document uploads, and application endpoints |
| LangGraph | Controls routing, retrieval, grading, rewriting, and answer generation |
| Pinecone | Stores and retrieves company knowledge embeddings |
| FastEmbed | Generates local text embeddings |
| Groq | Powers LLM-based routing, evidence evaluation, rewriting, and generation |
| Tavily | Retrieves external information when internal evidence is insufficient |
| SQLite | Stores basic query audit information |

---

## 4. Agentic RAG Workflow

SupportSync uses LangGraph to implement a stateful retrieval and decision-making workflow.

Unlike conventional RAG, which follows a simple retrieval-and-generation pipeline, SupportSync evaluates retrieved information and determines the next action dynamically.

### Workflow

```text
                 User Question
                       |
                       v
                [1] Route Question
                       |
             +---------+---------+
             |                   |
             v                   v
        Direct Chat          IT Support
             |                   |
             v                   v
       Direct Answer     [2] Retrieve from
                            Private KB
                                |
                                v
                       [3] Grade KB Evidence
                                |
                     +----------+----------+
                     |                     |
                     v                     v
                   GOOD                  WEAK
                     |                     |
                     v                     v
              Generate Answer       [4] Tavily Search
              from Private KB              |
                                           v
                                  [5] Grade Web Evidence
                                           |
                                 +---------+---------+
                                 |                   |
                                 v                   v
                               GOOD                WEAK
                                 |                   |
                                 v                   v
                           Generate Web       [6] Rewrite Query
                              Answer                 |
                                                     v
                                              Retry Retrieval
                                                     |
                                                     v
                                           Retry Limit Reached?
                                                     |
                                                     v
                                           Insufficient Evidence
```

### Workflow Stages

**1. Question Routing**

The system determines whether the incoming message is a greeting or an IT support question.

Simple conversational messages are handled directly without unnecessary retrieval.

**2. Private Knowledge Retrieval**

IT-related questions are converted into embeddings and searched against the Pinecone knowledge base.

**3. Evidence Grading**

The retrieved documents are evaluated for relevance to the original question.

The workflow determines whether the internal evidence is sufficient to generate a grounded answer.

**4. External Web Search**

If internal evidence is insufficient, Tavily retrieves potentially relevant information from the public web.

**5. Web Evidence Grading**

External search results are evaluated before being used for answer generation.

**6. Query Rewriting**

If retrieval does not provide sufficient evidence, the system can rewrite the original question and retry retrieval, subject to a retry limit.

**7. Answer Generation**

The LLM generates a response using the available relevant evidence. If sufficient evidence cannot be established, the system should communicate that limitation instead of inventing an answer.

### Why Agentic RAG?

Traditional RAG:

```text
Question → Retrieve → Generate
```

SupportSync:

```text
Question
   ↓
Route
   ↓
Retrieve
   ↓
Evaluate Evidence
   ↓
Select Information Source
   ↓
Rewrite if Necessary
   ↓
Retry
   ↓
Generate Grounded Answer
```

The workflow is agentic because it makes conditional decisions about retrieval, information sources, and subsequent actions.

---

## 5. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Agent orchestration | LangGraph | Stateful workflow and conditional routing |
| LLM | Groq | Routing, grading, rewriting, and answer generation |
| Embeddings | FastEmbed | Local text embedding generation |
| Embedding model | `BAAI/bge-small-en-v1.5` | Semantic representation of documents and queries |
| Vector database | Pinecone | Vector storage and similarity search |
| External search | Tavily | Web search fallback |
| Backend | FastAPI | REST API and application logic |
| Frontend | HTML, CSS, JavaScript | Employee-facing interface |
| Audit storage | SQLite | Basic query and execution auditing |
| Document processing | LangChain document loaders and text splitters | Document loading and chunking |

### Embedding Configuration

SupportSync uses FastEmbed with:

```text
BAAI/bge-small-en-v1.5
```

This embedding model produces **384-dimensional vectors**.

The Pinecone index dimension must match the embedding model output dimension.

The same embedding model must be used during document ingestion and question retrieval to maintain vector compatibility.

---

## 6. Project Structure

```text
SupportSync/
│
├── app/
│   ├── api/
│   │   └── routes.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── logging.py
│   │
│   ├── rag/
│   │   ├── state.py
│   │   ├── vectorstore.py
│   │   └── workflow.py
│   │
│   ├── services/
│   │   ├── audit.py
│   │   └── ingestion.py
│   │
│   └── main.py
│
├── data/
│   └── sample_kb/
│       ├── company_it_handbook.md
│       └── service_desk_runbook.md
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
│
├── templates/
│   └── index.html
│
├── tests/
│   └── test_ingestion.py
│
├── uploads/
│
├── .env.example
├── .gitignore
├── Dockerfile
├── ingest_sample_kb.py
├── requirements.txt
├── run.py
└── README.md
```

### Important Files

| File | Responsibility |
|---|---|
| `main.py` | Initializes the FastAPI application |
| `routes.py` | Defines chat, health, and document ingestion endpoints |
| `config.py` | Loads application configuration and environment variables |
| `state.py` | Defines the LangGraph workflow state |
| `vectorstore.py` | Initializes FastEmbed and Pinecone |
| `workflow.py` | Implements the complete Agentic RAG workflow |
| `ingestion.py` | Loads, processes, chunks, and indexes documents |
| `audit.py` | Handles basic query auditing |
| `ingest_sample_kb.py` | Loads the initial sample knowledge base |
| `run.py` | Starts the application |

---

## 7. Getting Started

### Prerequisites

- Python 3.10 or later
- Pinecone account and API key
- Groq API key
- Tavily API key

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd SupportSync
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

Add your API keys and application configuration.

```env
# Groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b

# Tavily
TAVILY_API_KEY=your_tavily_api_key

# Pinecone
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=fde-it-support-rag
PINECONE_NAMESPACE=company-it-kb

# Embeddings
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5

# Security
ADMIN_API_KEY=your_secure_admin_key

# Application
APP_ENV=development
```

**Note:** These are the documented configuration values based on the project details. If your `config.py` uses additional variables or different defaults, update this example to match it exactly.

### Step 5: Configure Pinecone

Create a Pinecone index with the following configuration:

| Setting | Value |
|---|---|
| Index name | `fde-it-support-rag` |
| Dimension | `384` |
| Metric | `cosine` |
| Cloud | Supported serverless cloud |
| Namespace | `company-it-kb` |

Make sure the index dimension matches the output dimension of `BAAI/bge-small-en-v1.5`.

### Step 6: Ingest Sample Knowledge

```bash
python ingest_sample_kb.py
```

The ingestion process:

```text
Company Documents
       |
       v
Document Loading
       |
       v
Text Extraction
       |
       v
Recursive Text Chunking
       |
       v
FastEmbed Embeddings
       |
       v
Pinecone Vector Database
```

Once ingestion completes, the sample company documents are available for semantic retrieval.

### Step 7: Run the Application

```bash
python run.py
```

Open the application:

```text
http://127.0.0.1:8080
```

FastAPI interactive API documentation:

```text
http://127.0.0.1:8080/docs
```

---

## 8. Demonstration Scenarios

### Demo A: Private Knowledge Retrieval

**Question:**

> How do I connect to the company VPN from home?

Expected workflow:

```text
Question
   ↓
Router → IT Support
   ↓
Private KB Retrieval
   ↓
KB Evidence Grade → GOOD
   ↓
Generate Answer from Private KB
```

**What this demonstrates:** The system prioritizes internal company documentation and avoids unnecessary external searches.

### Demo B: Company Policy Question

**Question:**

> Can IT support ask me to share my MFA code?

Expected workflow:

```text
Question
   ↓
Private KB Retrieval
   ↓
KB Evidence Grade → GOOD
   ↓
Generate Policy-Based Answer
```

**What this demonstrates:** The system can retrieve company-specific policies that are not part of the LLM's original training knowledge.

### Demo C: External Information Retrieval

**Question:**

> What is the latest Microsoft Teams outage guidance?

Expected workflow when the internal KB is insufficient:

```text
Question
   ↓
Private KB Retrieval
   ↓
KB Evidence Grade → WEAK
   ↓
Tavily Web Search
   ↓
Web Evidence Grade → GOOD
   ↓
Generate Answer from Web Evidence
```

**What this demonstrates:** The system can dynamically switch information sources instead of relying on irrelevant internal documents.

### Demo D: Query Rewriting

**Question:**

> My work communication app is acting strange after the new update. What should I do?

Expected behavior:

- The system first attempts retrieval using the original question.
- If the evidence is insufficient, it can rewrite the query.
- It retries retrieval using the improved query.
- It follows the configured retry limit.
- If evidence remains insufficient, it avoids generating an unsupported answer.

**What this demonstrates:** Query rewriting can improve retrieval when the original question is vague or poorly formulated.

### Demo E: Direct Conversation

**Question:**

> Hello!

Expected workflow:

```text
Question
   ↓
Router → DIRECT
   ↓
Direct Response
```

**What this demonstrates:** Simple conversational messages do not need to trigger expensive retrieval operations.

---

## 9. Document Ingestion

SupportSync includes an administrative document upload capability through the application interface.

Authorized administrators can add company documents without manually modifying the ingestion code.

### Supported Formats

- PDF (`.pdf`)
- Text (`.txt`)
- Markdown (`.md`)
- Word documents (`.docx`)

### Ingestion Pipeline

```text
Document Upload
       |
       v
File Type Validation
       |
       v
Document Loading
       |
       v
Text Extraction
       |
       v
Recursive Character Chunking
       |
       v
FastEmbed Embeddings
       |
       v
Pinecone Indexing
       |
       v
Available for Retrieval
```

The ingestion pipeline converts uploaded documents into smaller text chunks, generates embeddings, and stores them in Pinecone.

This allows the internal knowledge base to be extended as company policies and IT documentation change.

### Authentication

The document ingestion endpoint is protected using an administrator API key.

The key is supplied through the `X-Admin-Key` request header.

---

## 10. API Endpoints

### `GET /api/health`

Checks the application's health status.

### `POST /api/chat`

Accepts an employee question and executes the Agentic RAG workflow.

**Example Request:**

```json
{
  "question": "How do I reset my company password?"
}
```

**Example Response:**

```json
{
  "answer": "Follow the password reset instructions...",
  "source_used": "private_kb",
  "trace": [
    "Router → KB",
    "Private KB retrieval",
    "KB evidence grade → GOOD",
    "Answer generation → PRIVATE KB"
  ],
  "citations": []
}
```

The response provides:

- `answer`: Generated response.
- `source_used`: Information source selected by the workflow.
- `trace`: Execution path followed by the agent.
- `citations`: Source references, when available.

### `POST /api/ingest`

Accepts document uploads and adds the extracted content to Pinecone.

**Authentication Header:**

```http
X-Admin-Key: your_secure_admin_key
```

The endpoint processes supported documents through the ingestion pipeline.

---

## 11. Security Considerations

SupportSync incorporates basic security practices:

- API keys are managed through environment variables.
- Administrative document ingestion requires authentication.
- Uploaded files undergo file-type validation.
- Internal company knowledge is prioritized over public web results.
- The application maintains basic query audit information.

For a real enterprise environment, additional controls would be needed, including user authentication, role-based access control, document-level permissions, and stronger audit retention.

---

## 12. Key Engineering Concepts Demonstrated

Through this project, the following concepts are implemented:

- Agentic RAG architecture
- Stateful AI workflows with LangGraph
- Conditional graph routing
- Semantic search and vector databases
- Local embedding generation with FastEmbed
- Retrieval relevance grading
- Query rewriting and retry mechanisms
- Hybrid private and external information retrieval
- REST API development using FastAPI
- Document ingestion and recursive chunking
- API key-based administrative authentication
- Basic application auditing
- Frontend and backend integration

---

## 13. Future Improvements

Potential improvements include:

- User authentication and role-based access control.
- Document-level access permissions.
- Conversation history and persistent chat sessions.
- More advanced source attribution and citation display.
- Automated document updates and deletion.
- Retrieval evaluation using Recall@K, MRR, and context relevance.
- Observability for latency, token usage, and retrieval quality.
- Feedback collection to improve answer quality.

---

## 14. Project Objective

SupportSync demonstrates how an AI-powered workflow can be transformed into a practical internal enterprise application.

Rather than simply retrieving documents and generating text, the system evaluates evidence, chooses information sources, retries retrieval when necessary, and exposes its decision path.

The project brings together **AI engineering, backend development, vector search, document processing, and product-oriented problem solving** to address a realistic enterprise IT support problem.

**Built to demonstrate the engineering mindset of a Forward Deployed Engineer.**