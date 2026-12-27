@'

\# Twiggy Genie

\### Order food from any AI assistant over MCP



Twiggy Genie is an AI-powered food ordering application built for India AI Open, Round 2 – AI Engineer (Build).



It combines a FastAPI commerce backend, an MCP server and a LangGraph-powered AI agent to let users discover restaurants, explore menus, manage carts and place orders using natural language.



\## Features



\- User signup, login and JWT authentication.

\- User profiles with delivery city, dietary preferences, allergens and budget.

\- Restaurant discovery and menu browsing.

\- Cart creation, updates and removal.

\- Order preview with itemized pricing, taxes, delivery fees and estimated delivery time.

\- Explicit confirmation before order placement.

\- Order tracking and cancellation.

\- MCP tools for food ordering operations.

\- LangGraph conversational AI agent.

\- Dietary, allergen, budget and delivery-city validation.

\- Evaluation dataset with 40 sample intents.



\## Architecture



```text

User

&#x20; |

&#x20; v

React Frontend

&#x20; |

&#x20; v

FastAPI Commerce Backend

&#x20; |

&#x20; +-- Authentication and User Profiles

&#x20; +-- Restaurant and Menu APIs

&#x20; +-- Cart and Order APIs

&#x20; |

&#x20; v

MCP Server

&#x20; |

&#x20; v

LangGraph AI Agent

&#x20; |

&#x20; v

Groq LLM

