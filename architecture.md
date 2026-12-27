# Twiggy Genie — Architecture

## 1. Overview

Twiggy Genie is an AI-powered food ordering application. It combines a FastAPI commerce backend, a Model Context Protocol (MCP) server, and a LangGraph-powered AI agent.

The application supports restaurant discovery, menu browsing, cart management, order confirmation, and order tracking.

## 2. System Architecture

```text
                 User
                   |
          React Frontend / Chat
                   |
             FastAPI Backend
                   |
        Authentication (JWT)
                   |
          SQLAlchemy + SQLite
                   |
             MCP Server
          (11 exposed tools)
                   |
           LangGraph Agent
                   |
             Groq LLM
       (openai/gpt-oss-20b)