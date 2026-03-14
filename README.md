# 🧠 SynapseAI — AI Command Center

> **A neural-inspired AI system where agents and tools connect like synapses to solve complex multi-step tasks.**

SynapseAI is a **chat-powered personal assistant** with a premium dark-mode web UI that connects to multiple backend **MCP services** (Notes, Tasks, Shop, Weather) and uses an **intelligent LangGraph agent** to route queries, chain tools, and maintain conversation memory.

---

## 🎯 What Makes It Stand Out

| Feature | Why It Matters |
|---------|----------------|
| **4 MCP Servers** | Shows real multi-service orchestration via the Model Context Protocol |
| **LangGraph Agent** | ReAct loop with conditional routing, state management, and memory |
| **Function Calling** | Live invoke → execute → return cycle across isolated microservices |
| **Premium Web UI** | Glassmorphism dashboard — not just a script, a real product you can demo |
| **Clean Architecture** | Modular servers, separation of concerns, proper `.env` configuration |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────┐
│       Premium Web Dashboard         │
│     FastAPI  ·  /chat  ·  HTML/JS   │
└────────────────┬────────────────────┘
                 │
    ┌────────────▼─────────────┐
    │   LangGraph Agent Core   │
    │  (ReAct + State + Memory)│
    └──┬──────┬──────┬─────┬───┘
       │      │      │     │
  ┌────▼──┐ ┌─▼───┐ ┌▼───┐ ┌▼────────┐
  │ Notes │ │Tasks│ │Shop│ │ Weather  │
  │  MCP  │ │ MCP │ │MCP │ │   MCP   │
  └───────┘ └─────┘ └────┘ └──────────┘
```

---

## 📂 Project Structure

```
SynapseAI/
├── app.py                  ← FastAPI web app (/chat endpoint + UI)
├── requirements.txt        ← Python dependencies
├── .env.example            ← API key template
├── .gitignore
│
├── agent/                  ← LangGraph agent core
│   ├── graph.py            ← StateGraph + ReAct agent with memory
│   ├── tools.py            ← MultiServerMCPClient config for all 4 servers
│   └── prompts.py          ← System prompt and personality
│
├── servers/                ← MCP microservices
│   ├── notes_server.py     ← Notes CRUD, tagging, search
│   ├── tasks_server.py     ← Tasks with priority & status tracking
│   ├── shop_server.py      ← Product catalog, discounts, shipping, inventory
│   └── weather_server.py   ← City weather, comparisons, recommendations
│
└── static/                 ← Premium dashboard
    ├── index.html          ← Chat UI with panels and live stats
    └── style.css           ← Dark-mode glassmorphism styling
```

---

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/SynapseAI.git
cd SynapseAI
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Add your API key
```bash
cp .env.example .env
# Edit .env and add your Google Gemini API key
```

### 4. Run it
```bash
python app.py
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

---

## 💬 Example Conversations

| What to Ask | What Happens |
|-------------|-------------|
| *"What laptops do you have under $1000 with a 15% discount?"* | Shop MCP: product search → discount calculation |
| *"Save the best deal as a note and create a task to order it"* | Notes MCP + Tasks MCP chained together |
| *"Compare the weather in Toronto vs Halifax"* | Weather MCP: city comparison |
| *"Find laptops, apply 15% discount, save the best one as a note, and create a task to order it by Friday"* | **All 3 services** chained in one request |

---

## 🔧 MCP Services Detail

### 📝 Notes Server
- `add_note` — Save a note with title and content
- `search_notes` — Search by keyword
- `tag_note` — Add tags for organization
- `search_by_tag` — Find notes by tag
- `delete_note` — Remove a note
- Resources: `notes://list`, `notes://tags`

### ✅ Tasks Server
- `add_task` — Create with priority (low/medium/high)
- `list_tasks` — Filter by status (all/pending/done)
- `complete_task` — Mark as done
- `update_priority` — Change priority level
- `delete_task` — Remove a task
- Resources: `tasks://list`, `tasks://pending`, `tasks://stats`

### 🛒 Shop Server
- `search_products` — Query by name/category
- `get_product_info` — Detailed product lookup
- `calculate_discount` — Price + discount math
- `check_shipping` — Shipping estimates by destination
- `check_inventory_across_stores` — Multi-location stock levels
- Resources: `shop://catalog`, `shop://categories`

### 🌤️ Weather Server
- `get_weather` — Current weather for a city
- `compare_cities` — Side-by-side comparison
- `recommend_city` — Best city by preference (warm/sunny/calm/lively)
- `get_population` — City population data
- Resources: `weather://all`, `weather://cities`

---

## 🛠️ Tech Stack

- **Backend**: Python, FastAPI, Uvicorn
- **AI Agent**: LangGraph, LangChain, Google Gemini
- **Protocol**: MCP (Model Context Protocol) via `mcp` & `langchain-mcp-adapters`
- **Frontend**: Vanilla HTML/CSS/JS with glassmorphism + micro-animations

---

## 📄 License

MIT — Built as a portfolio project to demonstrate MCP multi-service orchestration with LangGraph agents.
