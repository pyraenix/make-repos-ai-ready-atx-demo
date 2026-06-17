# AGENTS.md

## Project Overview

order-service is an order management REST API built with Python 3.11+, FastAPI 0.109+, Pydantic 2.x for request/response validation, structlog 24.x for structured logging, and httpx 0.27+ as an HTTP client. It uses hatchling as the build backend and uvicorn as the ASGI server. Data is stored in-memory (no database).

## Architecture

```
.
├── src/                    # Application source code
│   ├── __init__.py
│   ├── main.py             # FastAPI app instantiation and router registration
│   ├── api/                # Route handlers (one file per resource)
│   │   ├── __init__.py
│   │   ├── orders.py
│   │   └── users.py
│   ├── schemas/            # Pydantic request/response models (one file per resource)
│   │   ├── __init__.py
│   │   ├── orders.py
│   │   └── users.py
│   └── services/           # Business logic classes (one file per resource)
│       ├── __init__.py
│       ├── order_service.py
│       └── user_service.py
├── tests/                  # Test suite (only orders covered currently)
│   ├── __init__.py
│   └── test_orders.py
├── .gitignore
├── pyproject.toml          # Project metadata, dependencies, tool config
└── README.md
```

Every directory under `src/` and `tests/` contains an `__init__.py` to mark it as a Python package. New directories must include one.

Data flows through three layers: **API routes** (src/api/) receive HTTP requests, validate input via **schemas** (src/schemas/), and delegate to **services** (src/services/) which contain business logic and data storage. Routes return Pydantic response models directly.

A `/health` endpoint is defined directly in `src/main.py` for liveness checks.

## Build and Run

```bash
# Install dependencies
pip install -e ".[dev]"

# Run locally
uvicorn src.main:app --reload

# Run full test suite
pytest

# Run a single test file
pytest tests/test_orders.py

# Run a single test
pytest tests/test_orders.py::test_create_order

# Lint
ruff check src tests

# Format
ruff format src tests

# Build for production
pip install build && python -m build
```

## Conventions

### Naming

- Files: `snake_case.py`
- Classes: `PascalCase` (e.g., `OrderService`, `OrderCreate`, `OrderResponse`)
- Functions/variables: `snake_case`
- Router instances: always named `router`
- Service instances in route files: always named `service`
- Pydantic models: `<Resource>Create` for input, `<Resource>Response` for output
- Service files: `<resource>_service.py` (with `_service` suffix); API and schema files: `<resource>.py` (no suffix)

### Imports

- Standard library first, then third-party, then local (`src.*`). Separated by blank lines.
- Always use absolute imports from the `src` package (e.g., `from src.schemas.orders import OrderCreate`).

### Types

- Strict type annotations on all function signatures and class attributes.
- Use `dict | None` union syntax (Python 3.10+ style), not `Optional` for new code (existing code uses `Optional` in Pydantic models for compatibility).
- Use `list[T]` not `List[T]`.

### Style

- Line length: 100 characters (enforced by ruff, configured in `pyproject.toml`).
- Target Python version for linting: 3.11.

### Error Handling

- Raise `fastapi.HTTPException` in route handlers for client errors (404, 400, etc.).
- Services return `None` for not-found cases; the route handler translates to HTTP 404.
- No try/except blocks around internal logic — let FastAPI handle unexpected errors.
- Route handlers are synchronous (`def`, not `async def`) since all current logic is CPU-bound and in-memory. Use `async def` only if the handler needs to `await` an I/O call.

### Logging

- Use `structlog.get_logger()` at module level, assigned to `logger`.
- Log events as snake_case strings with keyword arguments for context: `logger.info("order_created", order_id=order["id"])`.
- Log at `info` level for successful operations, `warning` for recoverable issues.

### Tests

- Framework: pytest with pytest-asyncio (auto mode).
- File naming: `test_<resource>.py` in the `tests/` directory.
- Use `httpx.AsyncClient` with `ASGITransport` for integration tests against the FastAPI app.
- Fixtures defined per-file using `@pytest.fixture`.
- Assertions use plain `assert` statements, not unittest-style methods.
- All test functions are `async def`.

### Module Structure

Each source file starts with a module docstring, followed by imports, then module-level setup (logger, router), then class/function definitions.

## Do Not Modify

- `pyproject.toml` — dependency versions and tool configuration are project-wide settings; coordinate changes carefully
- `.gitignore` — shared ignore rules

## Common Tasks

### Add a New API Resource (e.g., "products")

1. Create schema file `src/schemas/products.py`:
   - Define `ProductCreate(BaseModel)` with input fields
   - Define `ProductResponse(BaseModel)` with output fields
   - Template: `src/schemas/orders.py`

2. Create service file `src/services/product_service.py`:
   - Define `ProductService` class with `__init__`, `create`, `get`, `list_all`, and any state-change methods (e.g., `cancel`)
   - Add `logger = structlog.get_logger()` at module level
   - State-change methods return `None` when the resource is not found
   - Template: `src/services/order_service.py`

3. Create route file `src/api/products.py`:
   - Create `router = APIRouter()`
   - Instantiate `service = ProductService()`
   - Add route handlers: `POST /`, `GET /{id}`, `GET /`, and `PATCH /{id}/<action>` for state changes
   - Raise `HTTPException(404)` when service returns `None`
   - Template: `src/api/orders.py`

4. Register the router in `src/main.py`:
   - Import: `from src.api.products import router as products_router`
   - Add: `app.include_router(products_router, prefix="/api/products", tags=["products"])`

5. Create test file `tests/test_products.py`:
   - Add `client` fixture using `AsyncClient` with `ASGITransport(app=app)`
   - Write async test functions for each endpoint
   - Template: `tests/test_orders.py`

### Add a New Endpoint to an Existing Resource

1. If new fields are needed, add them to the schema in `src/schemas/<resource>.py`.
2. Add business logic method to the service class in `src/services/<resource>_service.py`.
3. Add route handler in `src/api/<resource>.py` using the existing `router` and `service`.
4. Add test case in `tests/test_<resource>.py`.

### Add a New Test File

1. Create `tests/test_<name>.py`.
2. Import the app: `from src.main import app`.
3. Add async `client` fixture with `AsyncClient(transport=ASGITransport(app=app), base_url="http://test")`.
4. Write `async def test_<name>(client):` functions with `assert` statements.
