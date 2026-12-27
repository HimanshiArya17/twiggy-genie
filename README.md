
# Twiggy Genie

### Order food from any AI assistant over MCP



Twiggy Genie is an AI-powered food ordering application built for India AI Open, Round 2 – AI Engineer (Build).



It combines a FastAPI commerce backend, an MCP server and a LangGraph-powered AI agent to let users discover restaurants, explore menus, manage carts and place orders using natural language.



## Features



- User signup, login and JWT authentication.

- User profiles with delivery city, dietary preferences, allergens and budget.

- Restaurant discovery and menu browsing.

- Cart creation, updates and removal.

- Order preview with itemized pricing, taxes, delivery fees and estimated delivery time.

- Explicit confirmation before order placement.

- Order tracking and cancellation.

- MCP tools for food ordering operations.

- LangGraph conversational AI agent.

- Dietary, allergen, budget and delivery-city validation.

- Evaluation dataset with 40 sample intents.



## Architecture

```text
User
  |
  v
React Frontend
  |
  v
FastAPI Commerce Backend
  |
  +-- Authentication and User Profiles
  +-- Restaurant and Menu APIs
  +-- Cart and Order APIs
  |
  v
MCP Server
  |
  v
LangGraph AI Agent
  |
  v
Groq LLM
