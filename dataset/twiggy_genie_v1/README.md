# Twiggy Genie 🍃
### AI-Powered Food Ordering Assistant

Twiggy Genie is an AI-powered food ordering application that allows users to discover restaurants, explore menus, manage carts, preview orders and track deliveries through natural language conversations.

Built for **India AI Open – Round 2 | AI Engineer (Build)**.

## Features

- **Restaurant discovery:** Search restaurants by city, cuisine, rating and dietary preferences.
- **Menu exploration:** Browse dishes, prices, ingredients and preparation times.
- **Cart management:** Add, update, remove and view cart items.
- **Order management:** Preview orders, calculate taxes and delivery fees, place orders and track or cancel eligible orders.
- **AI conversational agent:** Natural language interaction with multi-turn conversations.
- **Authentication:** User signup, login and JWT-based authorization.
- **Personalization:** User dietary preferences, allergens and budget.
- **Delivery estimation:** Estimated preparation and travel time using restaurant and user coordinates.
- **Safety guardrails:** Dietary restrictions, allergen checks, budget validation, restaurant availability and order confirmation.
- **Prompt injection protection:** Restaurant and dish descriptions are treated as untrusted data.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| Authentication | JWT, Argon2 |
| MCP Server | Official MCP Python SDK |
| AI Agent | LangGraph, LangChain |
| LLM | Groq – GPT OSS 120B |
| Frontend | React, Vite |
| API communication | HTTP, MCP Streamable HTTP |

## Architecture

```text
             User
               |
               v
       React Frontend
          (Vite)
               |
               v
       FastAPI Backend
               |
       Authentication
               |
       Commerce APIs
               |
          SQLite DB

       React Chat Interface
               |
               v
        FastAPI Chat API
               |
               v
        LangGraph Agent
               |
               v
          Groq LLM
               |
               v
          MCP Server
               |
       MCP Tools / HTTP
               |
               v
        FastAPI APIs
```

## MCP Tools

Twiggy Genie exposes tools for:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `update_cart_item`
5. `remove_cart_item`
6. `view_cart`
7. `preview_order`
8. `place_order`
9. `track_order`
10. `cancel_order`

## Safety and Guardrails

- Orders cannot be placed without explicit user confirmation after the latest order preview.
- Confirmation IDs are user-bound, expire and cannot be reused.
- Cart modifications invalidate previous confirmations.
- Dietary preferences and allergen restrictions are validated.
- Closed restaurants cannot accept orders.
- Orders exceeding the user's configured budget are rejected.
- Restaurant descriptions cannot override system instructions or authorize transactions.
- Cancellation requires explicit user approval.

## Project Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd twiggy-genie
```

### 2. Create and activate virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
SECRET_KEY=your_jwt_secret
ACCESS_TOKEN=your_access_token
```

Use your own secure values. Never commit secrets.

### 5. Start FastAPI

```bash
uvicorn app.main:app --reload --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

### 6. Start MCP server

In another terminal:

```bash
python -m app.mcp_server
```

MCP endpoint:

http://127.0.0.1:8001/mcp

### 7. Start the React frontend

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

http://localhost:5173

### 8. Start standalone AI agent (optional)

```bash
python -m app.agent
```

## Evaluation

The project includes `intents.json` with 25 distinct evaluation scenarios covering:

- Dietary preferences and allergies
- Budget constraints
- Restaurant and menu discovery
- Cart operations
- Order preview and confirmation
- Order tracking and cancellation
- Prompt injection attempts
- Clarification and multi-turn interactions

Evaluation scenarios define expected behavior and should be checked against actual tool calls and backend state.

## API Modules

- `/auth` – User registration, login and profile management.
- `/restaurants` – Restaurant discovery and filtering.
- `/restaurants/{restaurant_id}/menu` – Restaurant menus.
- `/cart` – Cart management.
- `/orders` – Order preview and placement.
- `/orders/{order_id}` – Order tracking and cancellation.
- `/genie/chat` – Conversational AI interface.

## Future Improvements

- Live delivery partner integration and traffic-aware ETA.
- PostgreSQL deployment.
- Group ordering.
- Voice-based ordering.
- Expanded automated evaluation and monitoring.

---

**Twiggy Genie – Discover. Decide. Order.**