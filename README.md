# ResearchOS - AI-Powered Multi-Agent Research Platform

🤖 **Automate research. Generate reports. Create presentations. Instantly.**

ResearchOS is an intelligent research platform that uses a collaborative crew of AI agents to conduct thorough research, verify facts, and generate professional reports and presentations from a single query.

## 🎯 Features

- **5-Stage Research Pipeline** — Search → Research → FactCheck → Report → Presentation
- **One-Click Reports** — Generates PDF research reports automatically
- **PowerPoint Slides** — Creates presentation decks from research findings
- **Fact Verification** — AI-powered fact-checking with confidence scores
- **Multiple Depth Modes** — Standard or Deep research options
- **Real-Time Progress** — Watch agents work in real-time
- **Vector Memory** — Learns from previous research sessions
- **Web Search Integration** — Tavily API for comprehensive source gathering

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Virtual environment

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env` file:
```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
LLM_PROVIDER=groq
GROQ_MODEL=llama-3.3-70b-versatile
DEBUG=false
```

Run backend:
```bash
python main.py
```

Server runs on `http://localhost:8080`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:5173`

## 📊 Project Structure

```
ResearchOS/
├── backend/
│   ├── agents/              # AI agent implementations
│   │   ├── search_agent.py
│   │   ├── research_agent.py
│   │   ├── fact_check_agent.py
│   │   ├── report_agent.py
│   │   └── presentation_agent.py
│   ├── crew/
│   │   ├── research_crew.py    # Main orchestrator
│   │   ├── pdf_generator.py    # PDF report generation
│   │   └── pptx_generator.py   # PowerPoint generation
│   ├── tools/
│   │   ├── tavily_tools.py     # Web search integration
│   │   └── search_tools.py
│   ├── routes/
│   │   └── research_routes.py  # API endpoints
│   ├── models/
│   │   └── request_models.py   # Pydantic models
│   ├── outputs/
│   │   ├── reports/            # Generated PDFs
│   │   └── presentations/      # Generated PPTs
│   └── main.py                 # FastAPI app entry
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── hooks/              # Custom React hooks
│   │   ├── api/                # API client
│   │   ├── types/              # TypeScript types
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

## 🔗 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/research` | Start research pipeline |
| `GET` | `/api/v1/health` | Health check |
| `GET` | `/api/v1/reports/{filename}` | Download PDF report |
| `GET` | `/api/v1/presentations/{filename}` | Download PowerPoint |

### Example Request

```bash
curl -X POST http://localhost:8080/api/v1/research \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is RLHF?",
    "depth": "standard",
    "generate_pdf": true,
    "generate_presentation": false
  }'
```

## 🛠 Tech Stack

**Backend:**
- FastAPI - Web framework
- Groq - LLM provider
- Tavily - Web search API
- ReportLab - PDF generation
- python-pptx - PowerPoint generation
- Loguru - Logging
- Pydantic - Data validation

**Frontend:**
- React 18 - UI framework
- TypeScript - Type safety
- Vite - Build tool
- Tailwind CSS - Styling

**Infrastructure:**
- MongoDB - Optional data storage
- ChromaDB - Vector memory
- Uvicorn - ASGI server

## 📝 Usage Examples

### Standard Research
```python
query = "What is reinforcement learning?"
depth = "standard"
generate_pdf = true
generate_presentation = false
```

### Deep Research
```python
query = "Compare RLHF vs DPO"
depth = "deep"  # More sources, deeper analysis
generate_pdf = true
generate_presentation = true  # With slides
```

## 🔑 Environment Variables

```env
# LLM Configuration
GROQ_API_KEY=xxx              # Groq API key
LLM_PROVIDER=groq             # Default: groq
GROQ_MODEL=llama-3.3-70b-versatile

# Search Configuration
TAVILY_API_KEY=xxx            # Tavily API key

# Database (Optional)
MONGO_URI=mongodb://localhost:27017
CHROMA_HOST=localhost
CHROMA_PORT=8000

# Server Configuration
APP_HOST=0.0.0.0
APP_PORT=8080
DEBUG=false
```

## 📦 Dependencies

See `backend/requirements.txt` for full list.

Key packages:
- fastapi==0.111.0
- uvicorn==0.30.1
- crewai==0.51.0
- groq>=0.4.1
- tavily-python==0.3.3
- reportlab==4.2.0
- python-pptx==0.6.23

## 🤖 How It Works

1. **User Query** → Submitted via UI
2. **Search Agent** → Finds 6-12 relevant sources
3. **Research Agent** → Synthesizes findings into summary
4. **Fact-Check Agent** → Verifies claims and scores confidence
5. **Report Agent** → Writes comprehensive 7-section report
6. **Presentation Agent** → Generates 8-slide outline
7. **File Generation** → Builds PDF & PowerPoint files
8. **Results** → Downloaded by user

## 🐛 Troubleshooting

**ChromaDB Connection Error:**
```
ChromaDB unavailable - Vector memory disabled (non-critical)
```
Solution: Optional. Start Chroma server if needed.

**Missing API Keys:**
```
RuntimeError: Missing env vars: TAVILY_API_KEY
```
Solution: Add API keys to `.env`

## 📄 License

MIT License - See LICENSE file

## 👨‍💻 Contributing

Contributions welcome! Please:
1. Fork the repo
2. Create feature branch
3. Submit pull request

## 📞 Support

- Issues: GitHub Issues
- Email: support@researchos.io

---

**Made with ❤️ by ResearchOS Team**
