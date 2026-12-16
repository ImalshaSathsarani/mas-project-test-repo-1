"""Sample E-Commerce Portal API matching docs/srs_samples/sample_srs_v1.pdf.

Designed for testing AutoTestGen AI's codebase-grounded test generation:
- REQ-001 (POST /users/register): Implemented & matches SRS V1.0.
- REQ-002 (POST /auth/login): Implemented & matches SRS V1.0.
- REQ-003 (GET /users/profile): Intentionally omitted -> triggers MISSING_IN_CODE.
- REQ-004 (POST /cart/items): Implemented with intentional bug (missing 1..10 quantity validation) -> triggers BUG_FOUND.
"""

from contextlib import asynccontextmanager
import re
import secrets
from typing import Dict, List, Optional

from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field, field_validator

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
STRONG_PASSWORD_REGEX = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$"
)

# In-memory storage for simple standalone execution
users_by_username: Dict[str, Dict] = {}
tokens_to_username: Dict[str, str] = {}
carts_by_username: Dict[str, List[Dict]] = {}


def reset_store() -> None:
    """Clears in-memory state on app startup/shutdown for clean test isolation."""
    users_by_username.clear()
    tokens_to_username.clear()
    carts_by_username.clear()


@asynccontextmanager
async def lifespan(_: FastAPI):
    reset_store()
    yield
    reset_store()


app = FastAPI(
    title="E-Commerce Portal API (Test Fixture)",
    version="1.0.0",
    description="Sample FastAPI codebase aligned with sample_srs_v1.pdf for testing AutoTestGen AI.",
    lifespan=lifespan,
)


class RegisterRequest(BaseModel):
    email: str
    username: str = Field(..., min_length=3, max_length=50)
    password: str
    age: int

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Invalid email format.")
        return cleaned

    @field_validator("password")
    @classmethod
    def validate_strong_password(cls, value: str) -> str:
        if not STRONG_PASSWORD_REGEX.match(value):
            raise ValueError(
                "Password must be at least 8 characters and include uppercase, "
                "lowercase, digit, and special character."
            )
        return value

    @field_validator("age")
    @classmethod
    def validate_age(cls, value: int) -> int:
        if value < 18:
            raise ValueError("Users must be aged 18 or older to register.")
        return value


class RegisterResponse(BaseModel):
    user_id: str
    username: str
    email: str
    age: int


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    auth_token: str
    token_type: str = "bearer"


class CartItemRequest(BaseModel):
    product_id: str = Field(..., min_length=1)
    quantity: int


class CartItemResponse(BaseModel):
    product_id: str
    quantity: int
    cart_total_items: int


def _get_authenticated_username(authorization: Optional[str]) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization Bearer token.",
        )
    token = authorization.split(" ", 1)[1].strip()
    username = tokens_to_username.get(token)
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired auth_token.",
        )
    return username


@app.post(
    "/users/register",
    status_code=status.HTTP_201_CREATED,
    response_model=RegisterResponse,
)
def register_user(payload: RegisterRequest) -> RegisterResponse:
    """REQ-001: Registers a new user aged 18+ with strong password and returns 201 + user_id."""
    if payload.username in users_by_username:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already registered.",
        )

    user_id = f"usr_{secrets.token_hex(6)}"
    users_by_username[payload.username] = {
        "user_id": user_id,
        "username": payload.username,
        "email": payload.email,
        "password": payload.password,
        "age": payload.age,
    }
    carts_by_username[payload.username] = []
    return RegisterResponse(
        user_id=user_id,
        username=payload.username,
        email=payload.email,
        age=payload.age,
    )


@app.post(
    "/auth/login",
    status_code=status.HTTP_200_OK,
    response_model=LoginResponse,
)
def login_user(payload: LoginRequest) -> LoginResponse:
    """REQ-002: Authenticates user credentials and returns an auth_token."""
    user = users_by_username.get(payload.username)
    if not user or user["password"] != payload.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    token = secrets.token_urlsafe(24)
    tokens_to_username[token] = payload.username
    return LoginResponse(auth_token=token)


# NOTE: REQ-003 (GET /users/profile) is intentionally omitted to verify MISSING_IN_CODE detection.


@app.post(
    "/cart/items",
    status_code=status.HTTP_200_OK,
    response_model=CartItemResponse,
)
def add_item_to_cart(
    payload: CartItemRequest,
    authorization: Optional[str] = Header(default=None),
) -> CartItemResponse:
    """
    REQ-004: Adds an item to the authenticated user's cart.
    INTENTIONAL BUG: Missing validation enforcing 1 <= quantity <= 10!
    """
    username = _get_authenticated_username(authorization)
    cart = carts_by_username.setdefault(username, [])
    cart.append({"product_id": payload.product_id, "quantity": payload.quantity})
    total_items = sum(item["quantity"] for item in cart)
    return CartItemResponse(
        product_id=payload.product_id,
        quantity=payload.quantity,
        cart_total_items=total_items,
    )
