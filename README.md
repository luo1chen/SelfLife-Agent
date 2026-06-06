# SelfLife-Agent

A personal digital avatar intelligent agent based on multi-Agent collaborative architecture. It automatically learns users' learning/schedule/programming habits through three sub-Agents: behavior collection, personality modeling, and autonomous decision-making. It independently plans tasks, generates learning plans, and iterates exclusive knowledge bases without frequent Prompt inputs.

## ✨ Features

- **Multi-Agent Collaborative Autonomy**: Three specialized Agents work together seamlessly
- **Local Private Storage**: User behavior data stored locally, never uploaded to third parties
- **Modular Design**: Easy to add custom Agents (Fitness Agent, Finance Agent, etc.)
- **RESTful API**: Built-in FastAPI server for easy integration
- **CLI Interface**: Command-line interface for quick operations
- **Structured Logging**: Comprehensive logging system
- **Student Developer Friendly**: Ideal for college innovation projects and competitions

## 🚀 Quick Start

```bash
# Clone the project
git clone https://github.com/xxx/SelfLife-Agent.git
cd SelfLife-Agent

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp config/.env.example config/.env
# Edit config/.env and add your LLM_API_KEY

# Run in direct mode
python main.py

# Or run API server
python main.py --mode api

# Or use CLI
python main.py --mode cli start
```

## 📁 Project Structure

```
SelfLife-Agent/
├── agent_core/          # Agent scheduling core
│   ├── observer_agent.py    # Behavior perception Agent
│   ├── personality_agent.py # Personality modeling Agent
│   ├── executor_agent.py    # Autonomous task execution Agent
│   └── agent_scheduler.py   # Multi-Agent scheduler
├── memory_engine/       # Long-term vector memory
│   ├── vector_store.py      # Chroma/FAISS vector storage
│   └── user_database.py     # SQLite database
├── data_collect/        # Behavior data collection
├── config/              # Configuration
├── api/                 # RESTful API (FastAPI)
│   └── main.py
├── cli/                 # Command-line interface
│   └── main.py
├── utils/               # Utility modules
│   └── logger.py
├── tests/               # Test suite
├── demo/                # Quick start examples
├── docs/                # Documentation
└── main.py              # Project entry point
```

## 🔧 Tech Stack

- Python 3.9+
- FastAPI 0.115+
- Uvicorn (ASGI server)
- Typer (CLI framework)
- Chroma / FAISS (vector storage)
- SQLite (database)

## 🎮 CLI Commands

```bash
# Start scheduler
python main.py --mode cli start

# Stop scheduler
python main.py --mode cli stop

# Check status
python main.py --mode cli status

# Show user profile
python main.py --mode cli profile

# Generate weekly report
python main.py --mode cli report

# Query memory
python main.py --mode cli memory "query text"

# Add memory
python main.py --mode cli add-memory "content"
```

## 🌐 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/api/v1/status` | GET | Get scheduler status |
| `/api/v1/scheduler/start` | POST | Start scheduler |
| `/api/v1/scheduler/stop` | POST | Stop scheduler |
| `/api/v1/user/profile` | GET | Get user profile |
| `/api/v1/tasks` | GET | Get pending tasks |
| `/api/v1/report/weekly` | GET | Generate weekly report |
| `/api/v1/memory` | GET | Query memory |
| `/api/v1/memory` | POST | Add memory |

**API Documentation**: http://localhost:8000/docs

## 📝 Configuration

Configure in `.env` file:

```env
LLM_PROVIDER=openai
LLM_API_KEY=your-api-key-here
LLM_MODEL=gpt-4o-mini

VECTOR_STORE_TYPE=chroma

OBSERVER_INTERVAL=300
EXECUTOR_CHECK_INTERVAL=60
PERSONALITY_UPDATE_INTERVAL=3600

LOG_LEVEL=INFO
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_main.py::TestSettings -v
```

## 📄 License

MIT License