import time

import pytest
from fastapi import HTTPException

from app.main import require_auth


class DummyRequest:
    def __init__(self, claims):
        self.scope = {"aws.event": {"requestContext": {"authorizer": {"claims": claims}}}}


def test_require_auth_accepts_valid_claims():
    claims = {"sub": "user-1", "exp": str(int(time.time()) + 3600), "token_use": "access"}
    assert require_auth(DummyRequest(claims))["sub"] == "user-1"


def test_require_auth_rejects_missing_claims():
    with pytest.raises(HTTPException) as error:
        require_auth(DummyRequest({}))
    assert error.value.status_code == 401


def test_require_auth_rejects_expired_token():
    claims = {"sub": "user-1", "exp": "1", "token_use": "access"}
    with pytest.raises(HTTPException) as error:
        require_auth(DummyRequest(claims))
    assert error.value.status_code == 401

