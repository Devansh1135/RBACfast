# FastAPI RBAC + JWT — Project Structure & Build Order

---

## Project Structure

```
rbac_project/
├── main.py                    # App entry point, registers routers
├── config.py                  # JWT secret, algorithm, token expiry
├── models.py                  # Role enum, User, UserInDB, TokenData schemas
├── fake_db.py                 # Mock user store (replace with real DB later)
├── auth/
│   ├── jwt_handler.py         # create_access_token, verify_token
│   ├── dependencies.py        # get_current_user (FastAPI Depends)
│   └── rbac.py                # require_role() dependency factory
└── routes/
    ├── auth_routes.py          # POST /auth/login
    └── protected_routes.py    # Role-guarded endpoints
```

---

## Build Order

### Step 1 — `models.py`
Define the **Role enum** and all **Pydantic schemas**: `User`, `UserInDB`, `TokenData`.
Everything else depends on these types.

---

### Step 2 — `config.py`
Set constants: `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`.
Keeps credentials out of business logic.

---

### Step 3 — `fake_db.py`
Create a mock in-memory user store with helper functions:
`get_user_from_db(username)` and `verify_user_password(username, password)`.
Swap this out for a real DB later without touching auth logic.

---

### Step 4 — `auth/jwt_handler.py`
Pure utility functions — no FastAPI dependency here:
- `create_access_token(data: dict) → str`
- `verify_token(token: str) → TokenData`

---

### Step 5 — `auth/dependencies.py`
Bridge between JWT and FastAPI's dependency injection system.
- Declares `OAuth2PasswordBearer(tokenUrl="/auth/login")`
- Implements `get_current_user(token)` using `verify_token` + `get_user_from_db`
- Raises `HTTP 401` on invalid or expired tokens

---

### Step 6 — `auth/rbac.py`
Sits on top of `get_current_user`.
- Implements `require_role(*allowed_roles)` — a **dependency factory**
- Raises `HTTP 403` if the user's role is not in the allowed list
- Usage in routes: `Depends(require_role(Role.ADMIN))`

---

### Step 7 — `routes/auth_routes.py`
The only public route.
- `POST /auth/login` — accepts credentials, returns a signed JWT
- Uses `OAuth2PasswordRequestForm` and calls `create_access_token`

---

### Step 8 — `routes/protected_routes.py`
All guarded endpoints.
- Use `Depends(get_current_user)` for any authenticated user
- Use `Depends(require_role(Role.X))` for role-restricted access

---

### Step 9 — `main.py`
Wire everything together.
- Create the `FastAPI()` app instance
- Register both routers with `app.include_router(...)`

---

## Dependency Chain (Mental Model)

```
Request
  └── OAuth2PasswordBearer         (extracts Bearer token from header)
        └── get_current_user       (verifies token, fetches user from DB)
              └── require_role()   (checks user.role against allowed roles)
                    └── Route Handler runs (or 401 / 403 is raised)
```

---

## Layer Responsibilities

| Layer             | File                    | Responsibility                          |
|-------------------|-------------------------|-----------------------------------------|
| Schemas           | `models.py`             | Data shapes and Role definitions        |
| Config            | `config.py`             | JWT settings                            |
| Mock DB           | `fake_db.py`            | User lookup and password verification   |
| JWT Logic         | `auth/jwt_handler.py`   | Token creation and verification         |
| Auth Dependency   | `auth/dependencies.py`  | Inject current user into routes         |
| RBAC Dependency   | `auth/rbac.py`          | Enforce role-based access               |
| Login Route       | `routes/auth_routes.py` | Issue JWT on valid credentials          |
| Protected Routes  | `routes/protected_routes.py` | Business endpoints with access control |
| Entry Point       | `main.py`               | App init and router registration        |
