<div align="center">

# 🔬 Deep Research Agent

### Multi-Agent System for Autonomous, Verifiable Knowledge Synthesis

[![Kestra](https://img.shields.io/badge/Orchestration-Kestra-6366f1?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSIxMCIgZmlsbD0id2hpdGUiLz48L3N2Zz4=)](https://kestra.io)
[![Together AI](https://img.shields.io/badge/LLM-Together%20AI-10b981?style=for-the-badge)](https://together.ai)
[![Vercel](https://img.shields.io/badge/Deploy-Vercel-000000?style=for-the-badge&logo=vercel)](https://vercel.com)
[![Python](https://img.shields.io/badge/Python-3.11+-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://python.org)

[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Hackathon](https://img.shields.io/badge/Built%20for-Hackathon-ff6b6b?style=flat-square)](https://hackathon.dev)
[![Stars](https://img.shields.io/github/stars/yourusername/Deep-Research-Agent?style=flat-square)](https://github.com/yourusername/Deep-Research-Agent)

[📖 Documentation](#-quick-start) · [🎯 Features](#-features) · [🏗️ Architecture](#%EF%B8%8F-architecture) · [🚀 Deploy](#-quick-start)

</div>

---

## ✨ Features

- 🧠 **Adaptive Query Decomposition** - Breaks complex queries into parallel, targeted searches
- 🔍 **Multi-Source Search** - Web, academic, and technical sources via Exa/Tavily APIs
- ✅ **Source Validation** - LLM-as-a-Judge reliability scoring for every source
- 🔄 **Reflexion Loop** - Self-correction until quality thresholds are met
- 🎛️ **Kestra Orchestration** - Production-ready, auditable workflow management
- 📊 **Verifiable Output** - Every claim backed by scored, cited sources

---

## 🎯 Sponsor Technologies

<table>
<tr>
<td align="center" width="150"><img src="https://img.shields.io/badge/-Kestra-6366f1?style=for-the-badge" /><br/><b>Kestra</b><br/>Agentic OS</td>
<td align="center" width="150"><img src="https://img.shields.io/badge/-Together%20AI-10b981?style=for-the-badge" /><br/><b>Together AI</b><br/>LLM Inference</td>
<td align="center" width="150"><img src="https://img.shields.io/badge/-Oumi-f59e0b?style=for-the-badge" /><br/><b>Oumi</b><br/>Model Tuning</td>
</tr>
<tr>
<td align="center" width="150"><img src="https://img.shields.io/badge/-Vercel-000000?style=for-the-badge" /><br/><b>Vercel</b><br/>Frontend</td>
<td align="center" width="150"><img src="https://img.shields.io/badge/-CodeRabbit-8b5cf6?style=for-the-badge" /><br/><b>CodeRabbit</b><br/>Code Review</td>
<td align="center" width="150"><img src="https://img.shields.io/badge/-Cline-ec4899?style=for-the-badge" /><br/><b>Cline</b><br/>Development</td>
</tr>
</table>

---

## 🏗️ Architecture

```mermaid
flowchart TB
    subgraph User["🖥️ User Interface (Vercel)"]
        UI[Research Query Input]
    end

    subgraph Kestra["⚙️ Kestra - Agentic OS"]
        MPA["🧠 Master Planning Agent<br/>Query Decomposition"]
        
        subgraph SSA["🔍 Specialized Search Agents (Parallel)"]
            direction LR
            WSA["🌐 Web Search<br/>Exa/Tavily"]
            ASA["📚 Academic Search<br/>ArXiv/Scholar"]
            TSA["💻 Technical Search<br/>Firecrawl/GitHub"]
        end
        
        subgraph Validation["✅ Validation Layer"]
            SVA["🛡️ Source Validation Agent<br/>Oumi Fine-tuned"]
        end
        
        RA["🔄 Reflexion Agent<br/>Self-Correction Loop"]
        VA["📊 Visualization Agent<br/>Report Generator"]
    end

    subgraph LLM["🤖 Together AI"]
        TG["Llama-3.1-70B<br/>LLM Inference"]
    end

    UI --> |"1. Query"| MPA
    MPA --> |"2. Decompose"| SSA
    WSA & ASA & TSA --> |"3. Evidence"| SVA
    SVA --> |"4. Validated"| RA
    RA --> |"5a. Gaps Found"| MPA
    RA --> |"5b. Complete"| VA
    VA --> |"6. Report"| UI
    
    MPA & WSA & ASA & TSA & SVA & RA -.-> |"LLM Calls"| TG

    style User fill:#1e1e2e,stroke:#cba6f7,color:#cdd6f4
    style Kestra fill:#1e1e2e,stroke:#89b4fa,color:#cdd6f4
    style LLM fill:#1e1e2e,stroke:#a6e3a1,color:#cdd6f4
    style MPA fill:#6366f1,stroke:#818cf8,color:#fff
    style SVA fill:#10b981,stroke:#34d399,color:#fff
    style RA fill:#f59e0b,stroke:#fbbf24,color:#fff
```

---

## 📁 Project Structure

```
Deep-Research-Agent/
├── src/
│   ├── agents/              # Agent implementations
│   │   ├── master_planner.py
│   │   ├── web_search.py
│   │   ├── source_validator.py
│   │   └── reflexion.py
│   ├── core/                # Core utilities
│   │   ├── llm_client.py    # Together AI client
│   │   └── context_manager.py
│   └── tools/               # External APIs
│       └── search_tools.py
├── prompts/                 # System prompts
│   ├── master_planner_prompt.md
│   ├── web_search_prompt.md
│   ├── source_validator_prompt.md
│   └── reflexion_prompt.md
├── kestra/                  # Kestra workflows
│   └── main-research-flow.yaml
├── main.py                  # Orchestrator
├── docker-compose.yaml      # Kestra setup
└── requirements.txt
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker (for Kestra)
- API Keys: Together AI, Exa/Tavily (optional)

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/Deep-Research-Agent.git
cd Deep-Research-Agent

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys
```

### Run Research Query

```bash
# Set API key (Windows PowerShell)
$env:TOGETHER_API_KEY = "your_api_key"

# Run research
python main.py "What are the latest advancements in AI agent architectures?"
```

### Run with Kestra (Production)

```bash
# Start Kestra
docker compose up -d

# Access Kestra UI at http://localhost:8080
# Import flow: kestra/main-research-flow.yaml
```

---

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TOGETHER_API_KEY` | ✅ | Together AI API key |
| `EXA_API_KEY` | ❌ | Exa search API |
| `TAVILY_API_KEY` | ❌ | Tavily search API |
| `FIRECRAWL_API_KEY` | ❌ | Firecrawl scraping |

### Model Selection

| Model | Use Case | Speed |
|-------|----------|-------|
| `Llama-3.1-70B-Instruct-Turbo` | Default, high quality | Medium |
| `Llama-3.1-8B-Instruct-Turbo` | Fast inference | Fast |
| `Mixtral-8x7B-Instruct` | Alternative reasoning | Medium |

---

## 📊 How It Works

1. **Query Decomposition** → Master Planner breaks query into sub-queries
2. **Parallel Search** → Specialized agents search web, academic, technical sources
3. **Validation** → Source Validator scores each source for reliability
4. **Reflexion** → System checks for gaps, iterates if needed
5. **Synthesis** → Final report with cited, validated sources

---

## 🏆 Hackathon Highlights

- ✅ **Kestra Integration** - Core orchestration with AI Agents feature
- ✅ **Together AI** - Powers all agent reasoning
- ✅ **Verifiable Output** - Source validation with reliability scores
- ✅ **Self-Correction** - Reflexion loop for quality assurance
- ✅ **Production Ready** - Docker + Kestra for scalability

---

## 📄 License

MIT License - Built for Hackathon Demo

---

<div align="center">

**Built with ❤️ using the 6 Sponsor Technologies**

[![Kestra](https://img.shields.io/badge/Kestra-6366f1?style=flat-square)](https://kestra.io)
[![Together AI](https://img.shields.io/badge/Together%20AI-10b981?style=flat-square)](https://together.ai)
[![Oumi](https://img.shields.io/badge/Oumi-f59e0b?style=flat-square)](https://oumi.ai)
[![Vercel](https://img.shields.io/badge/Vercel-000000?style=flat-square)](https://vercel.com)
[![CodeRabbit](https://img.shields.io/badge/CodeRabbit-8b5cf6?style=flat-square)](https://coderabbit.ai)
[![Cline](https://img.shields.io/badge/Cline-ec4899?style=flat-square)](https://cline.dev)

</div>
