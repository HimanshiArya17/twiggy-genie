# Twiggy Genie

### AI-powered food ordering through natural language and MCP

Built for **India AI Open — Round 2, AI Engineer (Build)**.

Twiggy Genie combines a FastAPI commerce backend, an MCP server, and a LangGraph-powered AI agent to help users discover restaurants, explore menus, manage carts, and place food orders using natural language.

## Features

- User signup, login, and JWT authentication.
- User profiles with delivery city, dietary preferences, allergens, and budget.
- Restaurant discovery and menu browsing.
- Cart creation, updates, and removal.
- Itemized order previews with taxes and delivery fees.
- Explicit confirmation before order placement.
- Order tracking and cancellation.
- 11 MCP tools for food-ordering operations.
- LangGraph conversational AI agent using Groq.
- Dietary, allergen, budget, and delivery-city validation.
- Evaluation dataset containing 40 sample intents.

## Architecture

```text
User
  |
React Frontend / Chat
  |
FastAPI Commerce Backend
  |
Authentication + SQLite Database
  |
MCP Server (11 Tools)
  |
LangGraph AI Agent
  |
Groq (openai/gpt-oss-20b)