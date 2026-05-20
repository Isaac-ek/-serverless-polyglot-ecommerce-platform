import json
import os
import time
import uuid
from typing import Any

import boto3
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum
from pydantic import BaseModel, EmailStr, Field


TABLE_NAME = os.environ.get("TABLE_NAME", "local-commerce")
USER_POOL_ID = os.environ.get("USER_POOL_ID", "local-user-pool")
USER_POOL_CLIENT_ID = os.environ.get("USER_POOL_CLIENT_ID", "local-client-id")
USER_POOL_DOMAIN = os.environ.get("USER_POOL_DOMAIN", "https://example.auth.us-east-1.amazoncognito.com")
ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "*")

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)
cognito = boto3.client("cognito-idp")

app = FastAPI(title="User Service", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[ALLOWED_ORIGIN] if ALLOWED_ORIGIN != "*" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def log(level: str, message: str, **fields: Any) -> None:
    payload = {"level": level, "message": message, "service": "user-service", **fields}
    print(json.dumps(payload))


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12)
    given_name: str | None = None
    family_name: str | None = None


class UpdateProfileRequest(BaseModel):
    display_name: str | None = None
    phone_number: str | None = None
    marketing_opt_in: bool | None = None


def get_claims(request: Request) -> dict[str, Any]:
    event = request.scope.get("aws.event", {})
    claims = (
        event.get("requestContext", {})
        .get("authorizer", {})
        .get("claims")
        or event.get("requestContext", {}).get("authorizer", {}).get("jwt", {}).get("claims", {})
    )
    return claims


def require_auth(request: Request) -> dict[str, Any]:
    claims = get_claims(request)
    if not claims:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing JWT claims")
    exp = int(claims.get("exp", "0"))
    if exp and exp < int(time.time()):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    if claims.get("token_use") not in (None, "access", "id"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unsupported token use")
    return claims


def require_role(*roles: str):
    def dependency(claims: dict[str, Any] = Depends(require_auth)) -> dict[str, Any]:
        raw_groups = claims.get("cognito:groups", "")
        groups = set(raw_groups.split(",")) if raw_groups else set()
        if roles and not groups.intersection(roles):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return claims

    return dependency


@app.middleware("http")
async def correlation_middleware(request: Request, call_next):
    correlation_id = request.headers.get("x-correlation-id", str(uuid.uuid4()))
    request.state.correlation_id = correlation_id
    response = await call_next(request)
    response.headers["x-correlation-id"] = correlation_id
    return response


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.post("/users/register", status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, x_correlation_id: str | None = Header(default=None)):
    attributes = [{"Name": "email", "Value": payload.email}]
    if payload.given_name:
        attributes.append({"Name": "given_name", "Value": payload.given_name})
    if payload.family_name:
        attributes.append({"Name": "family_name", "Value": payload.family_name})

    response = cognito.sign_up(
        ClientId=USER_POOL_CLIENT_ID,
        Username=payload.email,
        Password=payload.password,
        UserAttributes=attributes,
    )
    log(
        "INFO",
        "user sign up submitted",
        correlationId=x_correlation_id,
        email=payload.email,
        userSub=response["UserSub"],
    )
    return {
        "userSub": response["UserSub"],
        "userConfirmed": response["UserConfirmed"],
        "message": "Registration submitted. Check email for confirmation link.",
    }


@app.get("/users/login-url")
async def login_url():
    redirect = os.environ.get("COGNITO_CALLBACK_URL", "https://localhost/callback")
    url = (
        f"{USER_POOL_DOMAIN}/login?client_id={USER_POOL_CLIENT_ID}"
        f"&response_type=code&scope=openid+email+profile&redirect_uri={redirect}"
    )
    return {"loginUrl": url}


@app.get("/users/profile")
async def profile(claims: dict[str, Any] = Depends(require_auth)):
    user_id = claims.get("sub")
    response = table.get_item(Key={"PK": f"USER#{user_id}", "SK": "PROFILE"})
    profile_item = response.get("Item", {})
    return {
        "id": user_id,
        "email": claims.get("email"),
        "groups": claims.get("cognito:groups", "").split(",") if claims.get("cognito:groups") else [],
        "profile": profile_item,
    }


@app.put("/users/profile")
async def update_profile(
    payload: UpdateProfileRequest,
    claims: dict[str, Any] = Depends(require_auth),
):
    user_id = claims["sub"]
    current = table.get_item(Key={"PK": f"USER#{user_id}", "SK": "PROFILE"}).get("Item", {})
    version = int(current.get("version", 0))
    now = int(time.time())
    item = {
        "PK": f"USER#{user_id}",
        "SK": "PROFILE",
        "entityType": "UserProfile",
        "email": claims.get("email"),
        "displayName": payload.display_name or current.get("displayName"),
        "phoneNumber": payload.phone_number or current.get("phoneNumber"),
        "marketingOptIn": payload.marketing_opt_in
        if payload.marketing_opt_in is not None
        else current.get("marketingOptIn", False),
        "updatedAt": now,
        "version": version + 1,
        "GSI1PK": "ENTITY#USER",
        "GSI1SK": f"USER#{user_id}",
    }
    kwargs = {
        "Item": item,
        "ConditionExpression": "attribute_not_exists(PK) OR version = :version",
        "ExpressionAttributeValues": {":version": version},
    }
    table.put_item(**kwargs)
    log("INFO", "user profile updated", userId=user_id, version=item["version"])
    return {"message": "Profile updated", "version": item["version"]}


@app.get("/admin/users/{user_id}")
async def admin_get_user(user_id: str, _: dict[str, Any] = Depends(require_role("admin"))):
    response = table.get_item(Key={"PK": f"USER#{user_id}", "SK": "PROFILE"})
    if "Item" not in response:
        raise HTTPException(status_code=404, detail="User not found")
    return response["Item"]


handler = Mangum(app)
