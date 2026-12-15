# ShopFlow — AI Customer Support Agent

An AI-powered customer support platform built with React, FastAPI, and PostgreSQL. ShopFlow provides customer self-service for order tracking, refund requests, knowledge base queries, and human support escalation.

The project includes a modular agent architecture with a default rule-based Mock Agent and a prepared Claude Tool Use adapter. The application runs locally without requiring an Anthropic API key.

## Features

### Customer Experience

- Secure customer registration and login.
- JWT-based authentication.
- Order listing and order details.
- Order status and product information.
- Refund eligibility checks.
- Refund request submission.
- Refund request history and status tracking.
- AI customer support chat.
- Human support escalation through support tickets.

### Support Agent Experience

- Dedicated Support Dashboard.
- View pending refund requests.
- Review customer refund reasons.
- Approve or reject refund requests with a review note.
- View customer support tickets.
- Review ticket priority, status, customer information, and description.

### Agent Capabilities

- Order tracking through registered tools.
- Knowledge base search.
- Refund eligibility verification.
- Refund request creation.
- Human handoff and support ticket creation.
- Tool execution error handling.
- Maximum iteration limits to prevent infinite agent loops.
- Shared Tool Registry for Mock and Claude providers.

## Technology Stack

| Layer              | Technology                                   |
| ------------------ | -------------------------------------------- |
| Frontend           | React 18, JavaScript, Vite                   |
| UI                 | Ant Design, Ant Design Icons, Custom CSS     |
| HTTP Client        | Axios                                        |
| Backend            | Python 3.8, FastAPI                          |
| ORM                | SQLAlchemy                                   |
| Database           | PostgreSQL 17                                |
| Migrations         | Alembic                                      |
| Authentication     | JWT, Argon2                                  |
| AI SDK             | Anthropic Python SDK                         |
| Agent Architecture | Tool Registry, Agent Loop, Provider Selector |
| Containerization   | Docker Compose                               |

## Architecture

```text
React Frontend
     |
     v
FastAPI Backend
     |
     +----------------------+
     |                      |
     v                      v
 Mock Agent             Claude Agent
 (Default)              (Optional)
     |                      |
     +----------+-----------+
                |
                v
        Shared Tool Registry
                |
     +----------+-----------+----------------+
     |          |           |                |
     v          v           v                v
 Order      Knowledge    Refund          Support
 Tracking   Base Search  Management      Tickets
     |          |           |                |
     +----------+-----------+----------------+
                |
                v
            PostgreSQL
```

## Agent Providers

ShopFlow supports two agent providers through a single configuration setting.

### Mock Provider (Default)

The default provider works without an external AI API or API key.

```env
LLM_PROVIDER=mock
ANTHROPIC_API_KEY=
```

The Mock Agent uses predefined routing and decision logic to select tools based on customer messages.

### Claude Provider (Optional)

A Claude Agent adapter is included and uses the shared Tool Registry with Anthropic Tool Use.

To enable it in a future setup:

```env
LLM_PROVIDER=claude
ANTHROPIC_API_KEY=your_anthropic_api_key
CLAUDE_MODEL=your_available_model_id
```

A valid Anthropic API key, supported model ID, and API access are required. The live Claude API integration has not been verified as part of the default API-free setup.

## Business Rules and Security

- Customers can access only their own orders.
- Authentication is required for customer-specific operations.
- Support-only operations require the support agent role.
- Passwords are stored using Argon2 hashing.
- JWT tokens protect authenticated API endpoints.
- Refund eligibility must be checked before creating a refund request.
- Only delivered orders are eligible for refund requests.
- Refund requests start with `pending_approval`.
- A partial unique database index prevents multiple pending refund requests for the same order.
- Only human support agents can approve or reject refund requests.
- Refund approval does not automatically process a payment.
- Important actions are recorded through audit events.
- Tool execution failures must not be presented as successful operations.

## Project Structure

```text
shopflow/
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── claude_agent.py
│   │   │   ├── mock_agent.py
│   │   │   ├── tool_loop.py
│   │   │   ├── tool_registry.py
│   │   │   └── tool_setup.py
│   │   │
│   │   ├── api/
│   │   ├── core/
│   │   ├── database/
│   │   ├── knowledge_base/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── scripts/
│   ├── requirements.txt
│   └── alembic.ini
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── pages/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   │
│   └── package.json
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.8 or compatible environment for the current backend dependencies.
- Node.js and npm.
- Docker Desktop.
- Git.

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd shopflow
```

Replace `YOUR_REPOSITORY_URL` with the actual GitHub repository URL.

### 2. Start PostgreSQL

```bash
docker compose up -d db
```

Verify the database container:

```bash
docker ps
```

The development database uses PostgreSQL 17 and port `5432`.

Make sure the port is available before starting the container.

### 3. Configure the Backend

Navigate to the backend directory:

```bash
cd backend
```

Create a local `.env` file:

```env
APP_NAME=ShopFlow
APP_ENV=development

DATABASE_URL=postgresql+psycopg://shopflow:YOUR_DATABASE_PASSWORD@localhost:5432/shopflow

ANTHROPIC_API_KEY=
CLAUDE_MODEL=
LLM_PROVIDER=mock

JWT_SECRET_KEY=replace_with_a_secure_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secure JWT secret locally. Never commit your `.env` file.

The database credentials shown above are development defaults and must be changed for production deployments.

### 4. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 5. Apply Database Migrations

```bash
alembic upgrade head
```

### 6. Seed Demo Data

From the backend directory:

```bash
python -m scripts.seed_test_data
python -m scripts.seed_order_items
```

The seed scripts prepare the sample customer accounts, orders, and order items used for development and testing.

### 7. Start the Backend

```bash
python -m uvicorn app.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 8. Install Frontend Dependencies

Open a separate terminal:

```bash
cd frontend
npm install
```

### 9. Start the Frontend

```bash
npm run dev
```

Frontend:

```text
http://localhost:5173
```

Keep the Backend and Frontend development servers running in separate terminals.

## API Endpoints

### Authentication

| Method | Endpoint             | Description                  |
| ------ | -------------------- | ---------------------------- |
| POST   | `/api/auth/register` | Register customer            |
| POST   | `/api/auth/login`    | Authenticate customer        |
| GET    | `/api/auth/me`       | Get current customer profile |

### Orders

| Method | Endpoint                     | Description                          |
| ------ | ---------------------------- | ------------------------------------ |
| GET    | `/api/orders/`               | List authenticated customer's orders |
| GET    | `/api/orders/{order_number}` | Get order details                    |

### Refunds

| Method | Endpoint                           | Description                       |
| ------ | ---------------------------------- | --------------------------------- |
| POST   | `/api/refunds/check-eligibility`   | Check refund eligibility          |
| POST   | `/api/refunds`                     | Create refund request             |
| GET    | `/api/refunds/my-requests`         | Get customer's refund history     |
| GET    | `/api/refunds/pending`             | List pending requests for support |
| POST   | `/api/refunds/{refund_id}/approve` | Approve a refund request          |
| POST   | `/api/refunds/{refund_id}/reject`  | Reject a refund request           |

### Knowledge Base

| Method | Endpoint                | Description           |
| ------ | ----------------------- | --------------------- |
| GET    | `/api/knowledge/search` | Search knowledge base |

### AI Agent

| Method | Endpoint          | Description                            |
| ------ | ----------------- | -------------------------------------- |
| POST   | `/api/agent/chat` | Send a message to the configured agent |

### Support

| Method | Endpoint               | Description                             |
| ------ | ---------------------- | --------------------------------------- |
| GET    | `/api/support/tickets` | List support tickets for support agents |

## Testing

Run from the backend directory.

### Python syntax checks

```bash
python -m compileall -q app scripts
```

### Agent Loop tests

```bash
python -m scripts.test_agent_loop
```

### Order service and authorization tests

```bash
python -m scripts.test_order_service
```

### Tool schema and Mock Agent tests

```bash
python -m scripts.test_tool_schemas
```

### Refund tool tests

```bash
python -m scripts.test_refund_tools
```

Some workflow and refund scripts create database records. Run them only against a development database.

### Frontend production build

From the frontend directory:

```bash
npm run build
```

## Current Implementation Status

| Component                     | Status                          |
| ----------------------------- | ------------------------------- |
| Customer authentication       | Implemented                     |
| Order tracking                | Implemented                     |
| Order details                 | Implemented                     |
| Refund eligibility            | Implemented                     |
| Refund requests               | Implemented                     |
| Refund approval and rejection | Implemented                     |
| Refund history                | Implemented                     |
| Support ticket creation       | Implemented                     |
| Support ticket listing        | Implemented                     |
| Mock Agent                    | Implemented                     |
| Shared Tool Registry          | Implemented                     |
| Claude Agent adapter          | Prepared; live API not verified |
| Provider selector             | Implemented                     |
| Automated payment processing  | Not implemented                 |

## Notes

ShopFlow is a portfolio and learning project using sample customer and order data.

Refund approval represents a support decision only. No real payment processor or automatic money transfer is integrated.

The Mock Agent uses deterministic message routing and is not equivalent to an LLM's natural-language reasoning capabilities.

The project should undergo additional production security, dependency, and deployment reviews before being used with real customer information.

## Future Improvements

- Persistent conversation memory.
- More advanced agent orchestration.
- Support ticket assignment and lifecycle management.
- Claude API integration and live Tool Use validation.
- Automated test coverage with pytest.
- API and frontend performance optimization.
- Production deployment and monitoring.

## License

Choose and add an appropriate open-source license before distributing this repository publicly.
