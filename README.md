# ResearchOS - AI-Powered Multi-Agent Research Platform

🤖 **Automate research. Generate reports. Create presentations. Instantly.**

ResearchOS is an intelligent, full-stack research automation platform that leverages collaborative AI agents to conduct comprehensive research, verify facts, and generate professional reports and presentations from a single query. Built with Python backend (FastAPI + CrewAI) and modern React frontend.

---

## 🎯 Features

- **🔍 Intelligent Search Pipeline** — Multi-source web search with relevance scoring
- **📊 Automated Report Generation** — Creates comprehensive PDF reports with citations
- **🎤 PowerPoint Generation** — Generates professional presentation decks automatically
- **✅ AI Fact Verification** — Fact-checks claims with confidence scoring
- **🎚️ Flexible Research Depth** — Standard or Deep research modes for tailored results
- **⚡ Real-Time Agent Progress** — Live progress tracking and status updates in UI
- **🧠 Vector Memory System** — Learns from previous research sessions using ChromaDB
- **🌐 Multi-Source Integration** — Tavily API for comprehensive web search coverage
- **🛡️ Conversation History** — Maintains context across multiple research queries
- **📱 Responsive UI** — Modern React interface with real-time results streaming

---

## 🚀 Quick Start

### Prerequisites
- **Python** 3.10+
- **Node.js** 18+ (for frontend)
- **pip** / **npm** package managers
- API Keys:
  - [Groq API Key](https://console.groq.com)
  - [Tavily API Key](https://tavily.com)

### Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file with API keys
echo GROQ_API_KEY=your_key_here > .env
echo TAVILY_API_KEY=your_key_here >> .env
echo LLM_PROVIDER=groq >> .env
echo GROQ_MODEL=llama-3.3-70b-versatile >> .env
echo DEBUG=false >> .env
```

**Start Backend Server:**
```bash
python main.py
```
Backend will run on `http://localhost:8080`

### Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```
Frontend will run on `http://localhost:5173`

---

## 📊 Project Structure

```
ResearchOS/
├── README.md                      # This file
├── CONVERSATION_HISTORY_GUIDE.md  # Conversation history documentation
│
├── backend/
│   ├── main.py                    # FastAPI application entry point
│   ├── requirements.txt           # Python dependencies
│   ├── .env                       # Environment variables (create locally)
│   │
│   ├── agents/                    # CrewAI agent implementations
│   │   ├── search_agent.py        # Web search and source discovery
│   │   ├── research_agent.py      # In-depth research synthesis
│   │   ├── fact_check_agent.py    # Fact verification and scoring
│   │   ├── report_agent.py        # Report writing and formatting
│   │   ├── presentation_agent.py  # Presentation outline generation
│   │   └── memory_agent.py        # Memory management
│   │
│   ├── crew/                      # Agent orchestration & file generation
│   │   ├── research_crew.py       # Main research pipeline orchestrator
│   │   ├── pdf_generator.py       # PDF report generation
│   │   └── pptx_generator.py      # PowerPoint presentation generation
│   │
│   ├── models/                    # Pydantic request/response models
│   │   ├── request_models.py      # API request schemas
│   │   └── conversation_models.py # Conversation data models
│   │
│   ├── routes/                    # FastAPI route handlers
│   │   ├── research_routes.py     # Research pipeline endpoints
│   │   └── conversation_routes.py # Conversation history endpoints
│   │
│   ├── services/                  # Business logic services
│   │   └── db_service.py          # Database operations
│   │
│   ├── tools/                     # External tool integrations
│   │   ├── tavily_tools.py        # Tavily web search wrapper
│   │   └── search_tools.py        # Generic search tools
│   │
│   └── outputs/                   # Generated files
│       ├── reports/               # PDF reports directory
│       └── presentations/         # PowerPoint presentations directory
│
├── frontend/
│   ├── index.html                 # HTML entry point
│   ├── package.json               # NPM dependencies
│   ├── tsconfig.json              # TypeScript configuration
│   ├── vite.config.ts             # Vite build configuration
│   │
│   └── src/
│       ├── main.tsx               # React entry point
│       ├── App.tsx                # Main App component
│       ├── App.css                # Global styles
│       │
│       ├── api/
│       │   └── research.ts        # API client for backend calls
│       │
│       ├── components/            # React UI components
│       │   ├── SearchForm.tsx     # Main research query form
│       │   ├── ResultView.tsx     # Display research results
│       │   ├── PartialResultView.tsx  # Stream results display
│       │   ├── AgentProgress.tsx  # Agent execution progress
│       │   ├── FactCheckPanel.tsx # Fact verification display
│       │   ├── ConversationHistory.tsx # Chat history panel
│       │   ├── SourceCard.tsx     # Individual source display
│       │   └── ConversationHistory.css # History styles
│       │
│       ├── hooks/
│       │   └── useResearch.ts     # Custom hook for research logic
│       │
│       └── types/
│           └── index.ts           # TypeScript type definitions
```

---

## 🔗 API Endpoints

### Research Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/research` | Start new research pipeline |
| `GET` | `/api/v1/health` | Server health check |

### File Retrieval

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/reports/{filename}` | Download generated PDF report |
| `GET` | `/api/v1/presentations/{filename}` | Download generated PowerPoint |

### Conversation History

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/conversation/history` | Retrieve conversation history |
| `DELETE` | `/api/v1/conversation/clear` | Clear conversation history |

### Example Requests

**Basic Research Request:**
```bash
curl -X POST http://localhost:8080/api/v1/research \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is reinforcement learning from human feedback?",
    "depth": "standard",
    "generate_pdf": true,
    "generate_presentation": false
  }'
```

**Deep Research Request:**
```bash
curl -X POST http://localhost:8080/api/v1/research \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Compare RLHF vs DPO in large language models",
    "depth": "deep",
    "generate_pdf": true,
    "generate_presentation": true
  }'
```

**Response Format:**
```json
{
  "query": "What is RLHF?",
  "summary": "RLHF is a technique...",
  "sources": [
    {
      "title": "Understanding RLHF",
      "url": "https://...",
      "snippet": "..."
    }
  ],
  "fact_check_results": [
    {
      "claim": "RLHF improves model alignment",
      "verified": true,
      "confidence": 0.92
    }
  ],
  "pdf_filename": "report_20240101_120000.pdf",
  "presentation_filename": "presentation_20240101_120000.pptx"
}
```

---

## 🛠 Tech Stack

### Backend
- **FastAPI** — Modern, fast web framework for Python
- **CrewAI** — Multi-agent orchestration framework
- **Groq** — Fast LLM API provider
- **Tavily** — Web search API integration
- **ReportLab** — PDF generation library
- **python-pptx** — PowerPoint file generation
- **Pydantic** — Data validation and serialization
- **Loguru** — Advanced logging
- **ChromaDB** — Vector database for memory (optional)
- **Uvicorn** — ASGI web server

### Frontend
- **React 18** — UI framework
- **TypeScript** — Type-safe JavaScript
- **Vite** — Modern build tool
- **Tailwind CSS** — Utility-first CSS framework
- **Axios** — HTTP client

### Optional Services
- **MongoDB** — Document database (for persistence)
- **ChromaDB** — Vector embeddings and memory

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the `backend/` directory:

```env
# LLM Configuration (Groq)
GROQ_API_KEY=your_groq_api_key_here
LLM_PROVIDER=groq
GROQ_MODEL=llama-3.3-70b-versatile

# Web Search (Tavily)
TAVILY_API_KEY=your_tavily_api_key_here

# Database Configuration (Optional)
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=researchos
CHROMA_HOST=localhost
CHROMA_PORT=8000

# Server Configuration
APP_HOST=0.0.0.0
APP_PORT=8080
FRONTEND_URL=http://localhost:5173

# Logging
DEBUG=false
LOG_LEVEL=INFO

# Research Parameters
DEFAULT_RESEARCH_DEPTH=standard
MAX_SOURCES=12
FACT_CHECK_THRESHOLD=0.7
```

---

## 🤖 How It Works

### Research Pipeline Flow

```
User Query (UI)
    ↓
[1] Search Agent
    └─→ Queries Tavily API
    └─→ Returns 6-12 relevant sources
    └─→ Extracts snippets and metadata
    ↓
[2] Research Agent
    └─→ Synthesizes sources
    └─→ Creates comprehensive summary
    └─→ Identifies key themes
    ↓
[3] Fact-Check Agent
    └─→ Verifies extracted claims
    └─→ Scores confidence (0-1)
    └─→ Flags uncertain information
    ↓
[4] Report Agent
    └─→ Writes multi-section report
    └─→ Includes citations
    └─→ Formats for readability
    ↓
[5] Presentation Agent
    └─→ Creates presentation outline
    └─→ Generates 8-10 slide structure
    └─→ Prepares speaker notes
    ↓
[6] File Generation
    └─→ PDF Report (ReportLab)
    └─→ PowerPoint Deck (python-pptx)
    ↓
Results Delivered to Frontend
    └─→ Display in UI
    └─→ Available for download
    └─→ Stored in conversation history
```

### Agent Responsibilities

| Agent | Role | Key Tasks |
|-------|------|-----------|
| **Search Agent** | Information Gathering | Web search, source discovery, snippet extraction |
| **Research Agent** | Synthesis | Combine sources, identify patterns, extract insights |
| **Fact-Check Agent** | Verification | Validate claims, score confidence, flag uncertainties |
| **Report Agent** | Documentation | Write structured report, add citations, format content |
| **Presentation Agent** | Visualization | Create slide outlines, speaker notes, presentation flow |
| **Memory Agent** | Context | Store/retrieve conversation history, manage context |

---

## 🎨 Frontend Components

### Key Components

- **SearchForm** — Query input, depth selection, generation toggles
- **ResultView** — Display final research results with sections
- **PartialResultView** — Stream and display results in real-time
- **AgentProgress** — Visual indicator of agent execution stages
- **FactCheckPanel** — Display verified facts and confidence scores
- **ConversationHistory** — Panel showing previous queries and results
- **SourceCard** — Individual source card with title, URL, snippet
- **AgentProgress** — Timeline of agent execution with status

---

## 📦 Installation Details

### Backend Dependencies

Key packages from `requirements.txt`:
```
fastapi==0.111.0
uvicorn==0.30.1
crewai==0.51.0
groq>=0.4.1
tavily-python==0.3.3
reportlab==4.2.0
python-pptx==0.6.23
pydantic==2.0.0
httpx>=0.24.0
loguru>=0.7.0
```

### Frontend Dependencies

Key packages from `package.json`:
```json
{
  "dependencies": {
    "react": "^18.x",
    "react-dom": "^18.x",
    "axios": "^1.x",
    "typescript": "^5.x"
  },
  "devDependencies": {
    "vite": "^5.x",
    "@vitejs/plugin-react": "^4.x"
  }
}
```

---

## 📝 Usage Examples

### Standard Research Mode
```json
{
  "query": "What is transfer learning in machine learning?",
  "depth": "standard",
  "generate_pdf": true,
  "generate_presentation": false
}
```
- 4-6 sources
- 2-3 minute processing
- Single PDF report

### Deep Research Mode
```json
{
  "query": "Compare different LLM alignment techniques: RLHF, DPO, PPO",
  "depth": "deep",
  "generate_pdf": true,
  "generate_presentation": true
}
```
- 10-12 sources
- 3-5 minute processing
- PDF report + PowerPoint presentation
- Comprehensive fact-checking

---

## 🐛 Troubleshooting

### Common Issues & Solutions

**Issue: `RuntimeError: Missing env vars: GROQ_API_KEY`**
```
Solution: 
1. Create .env file in backend/ directory
2. Add: GROQ_API_KEY=your_actual_key
3. Restart the server
```

**Issue: `ChromaDB connection refused`**
```
Message: ChromaDB unavailable - Vector memory disabled (non-critical)
Solution: This is optional. Memory features will be skipped gracefully.
         To enable: Start ChromaDB server separately
```

**Issue: `TAVILY_API_KEY not found`**
```
Solution:
1. Verify TAVILY_API_KEY is in .env
2. Check for typos in environment variable name
3. Restart backend server
```

**Issue: Frontend can't connect to backend**
```
Solution:
1. Verify backend is running on http://localhost:8080
2. Check FRONTEND_URL in .env
3. Verify CORS is not blocking requests
4. Check browser console for specific errors
```

**Issue: PDF generation fails**
```
Solution:
1. Ensure reportlab is installed: pip install reportlab
2. Check output/reports/ directory exists
3. Verify write permissions on outputs folder
```

**Issue: PowerPoint generation is slow**
```
Solution: This is normal for first generation (large library load)
         Subsequent requests will be faster (caching)
```

---

## 🔒 Security Considerations

- **API Keys**: Never commit `.env` file to git (included in .gitignore)
- **CORS**: Configure appropriately for production
- **Rate Limiting**: Implement in production for API protection
- **Input Validation**: All requests validated via Pydantic
- **File Access**: Output files served with appropriate restrictions

---

## 📄 License

MIT License - See LICENSE file for details

---

## 👨‍💻 Contributing

Contributions are welcome! Please follow these steps:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Development Guidelines
- Use TypeScript on frontend, type hints in Python
- Follow PEP 8 for Python code
- Add tests for new features
- Update documentation

---

## 📞 Support & Contact

- **Issues**: GitHub Issues tracker
- **Documentation**: See `CONVERSATION_HISTORY_GUIDE.md` for conversation management
- **Questions**: Check existing issues first

---

## 🙏 Acknowledgments

- **Groq** — Fast LLM inference
- **Tavily** — Web search capabilities
- **CrewAI** — Multi-agent framework
- **React & Vite** — Modern frontend tooling

---

**Made with ❤️ by the ResearchOS Team**

*Last Updated: June 2024*
