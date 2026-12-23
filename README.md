# YatraMitra – AI-Powered Travel Planning Assistant

YatraMitra is an AI-powered travel planning application designed to help users explore travel options and generate personalized trip plans based on their destination, budget, and preferences.

The project uses Python, FastAPI, and an AI agent workflow to generate travel recommendations and provide an approval-based booking experience through a web interface.

## Features

- **AI-Powered Trip Planning:** Generate travel plans based on destination, budget, and user preferences.
- **Budget Validation:** Check whether the proposed travel plan fits the user's budget.
- **Agent Workflow:** Coordinate planning tasks through an agent-based architecture.
- **Approval-Based Booking:** Require user confirmation before creating a booking.
- **Duplicate Booking Protection:** Prevent duplicate bookings when the same approval is submitted again.
- **Web Interface:** Simple and responsive interface for interacting with the travel assistant.
- **Flexible Model Integration:** Supports Groq-powered LLM execution with a scripted fallback mode.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API |
| LangGraph | Agent workflow orchestration |
| Groq | LLM integration |
| HTML, CSS, JavaScript | Frontend |
| Uvicorn | ASGI server |
| Pytest | Testing |
| Render | Deployment |

## Project Structure

```text
yatramitra-travel-agent/
│
├── app.py
├── agent.py
├── llm.py
├── tools.py
├── fw.py
├── travel_data.py
├── test_app.py
├── requirements.txt
├── .python-version
├── .gitignore
│
└── static/
    └── index.html
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/Sai-juttu-1/yatramitra-travel-agent.git
cd yatramitra-travel-agent
```

### 2. Create a virtual environment using uv

```bash
uv venv
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
uv pip install -r requirements.txt
```

### 5. Start the application

```bash
uv run uvicorn app:app --reload
```

Open the application:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## Environment Variables

To enable real LLM responses, configure these environment variables in your local environment or deployment platform:

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | API key for Groq |
| `GROQ_MODEL` | Groq model supporting tool calling |
| `ACCESS_CODE` | Optional access code to protect agent usage |
| `MAX_PLANS_PER_MINUTE` | Maximum planning requests per minute |

Never upload API keys or `.env` files to GitHub.

## Testing

Run the test suite:

```bash
uv run pytest -q
```

## Deployment

The application can be deployed as a Python Web Service on [Render](https://render.com/).

**Build Command:**

```bash
pip install -r requirements.txt
```

**Start Command:**

```bash
uvicorn app:app --host 0.0.0.0 --port $PORT
```

## Important Notes

- This is a demonstration travel-planning application.
- Travel information is based on synthetic sample data.
- Booking operations are simulated; no real flights, hotels, or payments are booked.
- Booking records are stored in memory and are lost when the application restarts.

## Author

**Sai Kumar Juttu**

AI/ML Engineering | Generative AI | Agentic AI | Python

[GitHub Profile](https://github.com/Sai-juttu-1)

---

*Built as a hands-on project to explore AI agents, backend API development, LLM integration, and deployment.*
