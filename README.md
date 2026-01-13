# Multi-Agent Data Analysis System

A production-ready, end-to-end multi-agent orchestration system for automated data analysis, powered by AI. This system combines three specialized agents to perform SQL querying, business insight generation, and data visualization - all accessible via a REST API.

## Features

- **Multi-Agent Architecture**: Orchestrates three specialized AI agents working together
  - **SQL Agent**: Converts natural language to SQL queries and executes them
  - **Insight Agent**: Generates actionable business insights from data
  - **Visualization Agent**: Creates stunning visualizations (static and interactive)

- **REST API**: Full-featured FastAPI application with comprehensive endpoints
- **Production Ready**: Docker containerization, CI/CD pipeline, monitoring, and logging
- **Free Deployment**: Ready-to-deploy configurations for Railway, Render, Fly.io, and Heroku
- **Open Source**: 100% free and open-source tools and libraries

## Architecture

```
┌─────────────────┐
│   FastAPI API   │
│   (REST Layer)  │
└────────┬────────┘
         │
┌────────▼────────────────────┐
│  Multi-Agent Orchestrator   │
│  (Coordination Layer)       │
└──┬──────┬──────────┬────────┘
   │      │          │
┌──▼──┐ ┌─▼──┐ ┌────▼─────┐
│ SQL │ │Ins-│ │   Viz    │
│Agent│ │ight│ │  Agent   │
│     │ │Agnt│ │          │
└─────┘ └────┘ └──────────┘
```

## Technology Stack

- **Language**: Python 3.10+
- **AI/LLM**: Groq (llama-3.3-70b-versatile) via Phidata
- **API Framework**: FastAPI + Uvicorn
- **Data Processing**: Pandas, PandasSQL
- **Visualization**: Matplotlib, Seaborn, Plotly
- **Configuration**: Pydantic Settings
- **Logging**: Structlog
- **Containerization**: Docker + Docker Compose
- **CI/CD**: GitHub Actions

## Quick Start

### Prerequisites

- Python 3.10 or higher
- Docker (optional, for containerized deployment)
- Groq API key (free at [groq.com](https://groq.com))

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/suyog957/Multi_Agent_DA_System.git
cd Multi_Agent_DA_System
```

2. **Set up environment**
```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
# Required: GROQ_API_KEY
# Optional: KAGGLE_USERNAME, KAGGLE_KEY
```

3. **Install dependencies**
```bash
# Using pip
pip install -r requirements.txt

# Or using virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

4. **Run the application**
```bash
# Using Python directly
python main.py

# Or using uvicorn
uvicorn src.api.main:app --reload

# Or using Docker Compose
docker-compose up --build
```

5. **Access the API**
- API Documentation: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

## Usage Examples

### 1. Upload Data

```bash
curl -X POST "http://localhost:8000/data/upload" \
  -F "files=@sales.csv" \
  -F "files=@customers.csv"
```

### 2. Query Data with Natural Language

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the top 10 products by revenue?",
    "execute": true
  }'
```

### 3. Generate Business Insights

```bash
curl -X POST "http://localhost:8000/insights" \
  -H "Content-Type: application/json" \
  -d '{
    "table_name": "sales",
    "num_questions": 5
  }'
```

### 4. Create Visualizations

```bash
curl -X POST "http://localhost:8000/visualizations" \
  -H "Content-Type: application/json" \
  -d '{
    "table_name": "sales",
    "charts": [
      {
        "type": "bar",
        "x_col": "product",
        "y_col": "revenue",
        "title": "Revenue by Product"
      }
    ]
  }'
```

### 5. Run Full Analysis

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show monthly sales trends",
    "generate_insights": true,
    "create_visualizations": true,
    "num_insights": 5
  }'
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/health` | GET | Health check |
| `/summary` | GET | System summary |
| `/data/load` | POST | Load data from file paths |
| `/data/upload` | POST | Upload CSV files |
| `/data/{table_name}` | DELETE | Delete a loaded table |
| `/query` | POST | Query data with natural language |
| `/insights` | POST | Generate business insights |
| `/visualizations` | POST | Create visualizations |
| `/visualizations/{filename}` | GET | Download visualization |
| `/analyze` | POST | Run full analysis workflow |

## Project Structure

```
Multi_Agent_DA_System/
├── src/
│   ├── agents/              # AI Agents
│   │   ├── sql_agent.py     # SQL query generation
│   │   ├── insight_agent.py # Insight generation
│   │   └── visualization_agent.py # Visualization creation
│   ├── orchestrator/        # Agent orchestration
│   │   └── orchestrator.py  # Multi-agent coordinator
│   ├── api/                 # FastAPI application
│   │   ├── main.py          # API endpoints
│   │   └── models.py        # Pydantic models
│   └── core/                # Core utilities
│       ├── config.py        # Configuration management
│       └── logging.py       # Logging setup
├── tests/                   # Test suite
├── data/                    # Data storage
├── logs/                    # Application logs
├── outputs/                 # Generated outputs
│   └── visualizations/      # Saved charts
├── .github/
│   └── workflows/           # CI/CD pipelines
├── Dockerfile              # Docker image definition
├── docker-compose.yml      # Multi-container setup
├── requirements.txt        # Python dependencies
├── .env.example           # Environment template
├── main.py                # Application entry point
└── README.md              # This file
```

## Deployment

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Free Cloud Platforms

#### Railway
1. Install Railway CLI: `npm install -g @railway/cli`
2. Login: `railway login`
3. Deploy: `railway up`
4. Set environment variables in Railway dashboard

#### Render
1. Connect your GitHub repository
2. Render will auto-detect `render.yaml`
3. Set `GROQ_API_KEY` in environment variables
4. Deploy!

#### Fly.io
```bash
# Install Fly CLI
curl -L https://fly.io/install.sh | sh

# Login
fly auth login

# Deploy
fly launch

# Set secrets
fly secrets set GROQ_API_KEY=your_key_here
```

#### Heroku
```bash
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Set environment variables
heroku config:set GROQ_API_KEY=your_key_here

# Deploy
git push heroku main
```

## Configuration

All configuration is managed through environment variables. See `.env.example` for available options:

- `GROQ_API_KEY`: Your Groq API key (required)
- `DEFAULT_LLM_MODEL`: LLM model to use (default: llama-3.3-70b-versatile)
- `API_PORT`: API port (default: 8000)
- `LOG_LEVEL`: Logging level (default: INFO)
- `ENVIRONMENT`: deployment environment (development/production)

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

### Code Quality

```bash
# Format code
black src/

# Sort imports
isort src/

# Lint
flake8 src/
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Phidata](https://github.com/phidatahq/phidata) for the agent framework
- [Groq](https://groq.com) for fast LLM inference
- [FastAPI](https://fastapi.tiangolo.com/) for the amazing web framework
- All the open-source libraries that make this possible

## Support

- GitHub Issues: [Report a bug](https://github.com/suyog957/Multi_Agent_DA_System/issues)
- Documentation: [Full documentation](https://github.com/suyog957/Multi_Agent_DA_System/wiki)

## Roadmap

- [ ] Add support for more data sources (PostgreSQL, MongoDB, etc.)
- [ ] Implement user authentication and authorization
- [ ] Add real-time streaming analysis
- [ ] Create web UI dashboard
- [ ] Add more visualization types
- [ ] Implement caching layer for improved performance
- [ ] Add support for custom agent configurations
- [ ] Integrate with more LLM providers

---

**Built with ❤️ using only free and open-source tools**