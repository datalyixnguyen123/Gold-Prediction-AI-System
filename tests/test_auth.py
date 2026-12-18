
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from goldai import auth
from goldai.config import get_settings


class FakeSigningKey:
    def __init__(self, key):
        self.key = key


class FakeJwksClient:
    def __init__(self, key):
        self.key = key

    def get_signing_key_from_jwt(self, _token):
        return FakeSigningKey(self.key)


@pytest.fixture()
def oidc(monkeypatch):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    settings = get_settings()
    monkeypatch.setattr(settings, "oidc_issuer", "https://identity.example.test/")
    monkeypatch.setattr(settings, "oidc_audience", "goldai-api")
    monkeypatch.setattr(settings, "oidc_jwks_url", "https://identity.example.test/.well-known/jwks.json")
    monkeypatch.setattr(settings, "oidc_algorithms", "RS256")
    monkeypatch.setattr(settings, "oidc_roles_claim", "roles")
    monkeypatch.setattr(settings, "oidc_subject_claim", "sub")
    monkeypatch.setattr(settings, "oidc_azp_claim", "azp")
    monkeypatch.setattr(settings, "oidc_expected_azp", None)
    monkeypatch.setattr(settings, "oidc_clock_skew_seconds", 30)
    monkeypatch.setattr(auth, "_jwks_client", lambda _url: FakeJwksClient(private_key.public_key()))
    return private_key


def make_token(
    key,
    *,
    issuer="https://identity.example.test/",
    audience="goldai-api",
    subject="external-user-123",
    roles=None,
    extra_claims=None,
):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "iss": issuer,
        "aud": audience,
        "iat": now,
        "exp": now + timedelta(minutes=5),
        "roles": roles if roles is not None else ["source_compliance_owner", "market_data_steward", "project_owner"],
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, key, algorithm="RS256")


def test_external_oidc_token_produces_verified_actor(oidc):
    token = make_token(oidc, extra_claims={"jti": "tok-abc-123", "token_use": "access"})
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    actor = auth.get_current_actor(credentials)
    assert actor.subject == "external-user-123"
    assert "project_owner" in actor.roles
    assert actor.token_id == "tok-abc-123"


def test_external_oidc_wrong_issuer_is_rejected(oidc):
    token = make_token(oidc, issuer="https://attacker.example/")
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    with pytest.raises(HTTPException) as error:
        auth.get_current_actor(credentials)
    assert error.value.status_code == 401


def test_external_oidc_wrong_audience_is_rejected(oidc):
    token = make_token(oidc, audience="other-api")
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    with pytest.raises(HTTPException) as error:
        auth.get_current_actor(credentials)
    assert error.value.status_code == 401


def test_blank_bearer_token_is_rejected(oidc):
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="   ")
    with pytest.raises(HTTPException) as error:
        auth.get_current_actor(credentials)
    assert error.value.status_code == 401


def test_non_access_token_use_is_rejected(oidc):
    token = make_token(oidc, extra_claims={"token_use": "id"})
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    with pytest.raises(HTTPException) as error:
        auth.get_current_actor(credentials)
    assert error.value.status_code == 401


def test_azp_validation_when_configured(oidc, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "oidc_expected_azp", "goldai-web")

    bad_token = make_token(oidc, extra_claims={"azp": "other-client"})
    with pytest.raises(HTTPException) as error:
        auth.get_current_actor(HTTPAuthorizationCredentials(scheme="Bearer", credentials=bad_token))
    assert error.value.status_code == 401

    good_token = make_token(oidc, extra_claims={"azp": "goldai-web"})
    actor = auth.get_current_actor(HTTPAuthorizationCredentials(scheme="Bearer", credentials=good_token))
    assert actor.subject == "external-user-123"


def test_nested_roles_claim_and_subject_strip(oidc, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "oidc_roles_claim", "realm_access.roles")
    token = make_token(
        oidc,
        subject="  user-with-spaces  ",
        roles=[],
        extra_claims={"realm_access": {"roles": ["market_data_steward", "  ", 123]}},
    )
    actor = auth.get_current_actor(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token))
    assert actor.subject == "user-with-spaces"
    assert actor.roles == frozenset({"market_data_steward"})


def test_invalid_algorithm_config_returns_503(oidc, monkeypatch):
    monkeypatch.setattr(get_settings(), "oidc_algorithms", "HS256")
    token = make_token(oidc)
    with pytest.raises(HTTPException) as error:
        auth.get_current_actor(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token))
    assert error.value.status_code == 503


def test_invalid_clock_skew_config_returns_503(oidc, monkeypatch):
    monkeypatch.setattr(get_settings(), "oidc_clock_skew_seconds", 120)
    token = make_token(oidc)
    with pytest.raises(HTTPException) as error:
        auth.get_current_actor(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token))
    assert error.value.status_code == 503


def test_require_roles_validates_and_enforces():
    with pytest.raises(ValueError):
        auth.require_roles()
    with pytest.raises(ValueError):
        auth.require_roles("   ")

    dep = auth.require_roles("project_owner")
    actor = auth.Actor(subject="u1", roles=frozenset({"project_owner"}))
    assert dep(actor) is actor

    unauthorized = auth.Actor(subject="u2", roles=frozenset({"viewer"}))
    with pytest.raises(HTTPException) as error:
        dep(unauthorized)
    assert error.value.status_code == 403