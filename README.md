# Task Manager API

A Python backend built with FastAPI, SQLAlchemy and PostgreSQL. It provides user registration, JWT authentication and user-owned task management, including filtering, pagination and task status updates.

## Architecture

The application uses a layered architecture. The primary request path is shown below; authentication and dependency resolution may also access the database before a protected endpoint executes.

```mermaid
flowchart TD
    Client["HTTP client"] --> Routes["FastAPI routes<br/>app/routes"]
    Routes --> Services["Application services<br/>AuthService · TaskService"]
    Services --> Repos["Repositories<br/>UserRepository · TaskRepository"]
    Repos --> Session["SQLAlchemy session<br/>app/database.py"]
    Session --> DB[("PostgreSQL")]
```

Results return back through the layers. FastAPI uses response schemas to serialise the result into an HTTP response.

### Supporting components

The dashed arrows indicate dependencies or usage, rather than the main request execution path.

```mermaid
flowchart TD
    Main["main.py"] --> Routes["Routes"]
    Routes -.-> DI["dependencies.py"]
    DI -.-> Services["Services"]
    DI -.-> Repos["Repositories"]
    DI -.-> Database["database.py"]
    DI -.-> Security["security.py"]
    Routes -.-> Schemas["schemas.py"]
    Services -.-> Schemas
    Routes -.-> Exceptions["exceptions.py"]
    Services -.-> Exceptions
    Services -.-> Models["database_models.py"]
    Repos -.-> Models
    Services -.-> Security
    Main -.-> Config["config.py"]
    Security -.-> Config
    Database -.-> Config
    Routes -.-> Services
    Routes -.-> Models
    DI -.-> Models
    Services -.-> Repos
    Database -.-> Models
```

| Component | Responsibility |
| --- | --- |
| `main.py` | Creates the FastAPI application, registers routers, configures the logging level and exposes a basic health endpoint. |
| `routes/` | Handles HTTP requests and responses, delegates operations to services and translates application exceptions into HTTP errors. |
| `services/` | Coordinates application logic: registration, credential verification, task ownership checks, validation and status transitions. |
| `repositories/` | Encapsulates SQLAlchemy queries and database writes. |
| `dependencies.py` | Defines FastAPI dependency providers that supply sessions, repositories and services. Resolves the authenticated user by verifying a JWT and looking up the user. |
| `database.py` | Creates the engine and session factory; supplies and closes database sessions through `get_db()`. |
| `database_models.py` | Defines SQLAlchemy ORM mappings for persisted entities. |
| `schemas.py` | Defines Pydantic request/response contracts and shared task types. |
| `security.py` | Provides password hashing and verification, plus JWT creation and validation. |
| `config.py` | Loads and validates environment-based configuration through Pydantic Settings. |
| `exceptions.py` | Defines application-specific failures that routes can translate into HTTP errors. |

### Key design decisions

- **Dependency injection:** services receive their repositories rather than constructing them, making business logic easier to test independently of a live database. FastAPI dependency providers perform the wiring.
- **Separation of concerns:** routes manage HTTP concerns; services enforce business rules; repositories encapsulate persistence. Task ownership checks are shared by retrieval, update and delete operations.
- **Externalised configuration:** database URL, JWT secret, token expiry and log level are loaded through validated settings instead of being hardcoded.
- **Transaction boundaries:** repository write methods currently commit their own transactions. This is sufficient for the current single-write operations, but a future operation spanning multiple repositories would need a shared session and a single transaction boundary. A separate Unit of Work abstraction has deliberately not been introduced yet.

### Example: registering a user

1. FastAPI validates the registration payload using the request schema and resolves the authentication service and its dependencies.
2. `AuthService.register_user()` checks whether the email exists, hashes the password and creates a user ORM object.
3. `UserRepository.create_user()` adds, commits and refreshes the user using the SQLAlchemy session.
4. The route returns the user using the response schema, without exposing the password hash. If the email already exists, the route translates the application exception into HTTP 400.
5. The database dependency closes its session during cleanup.
