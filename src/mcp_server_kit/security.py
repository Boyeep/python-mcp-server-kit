import contextvars
import hashlib
import hmac
from dataclasses import dataclass

from mcp_server_kit.config import Settings


@dataclass(frozen=True)
class Principal:
    subject: str
    scopes: frozenset[str]


ANONYMOUS = Principal("anonymous", frozenset())
current_principal: contextvars.ContextVar[Principal] = contextvars.ContextVar(
    "current_principal", default=ANONYMOUS
)


class PermissionDeniedError(RuntimeError):
    pass


def require_scope(scope: str) -> Principal:
    principal = current_principal.get()
    if scope not in principal.scopes and "*" not in principal.scopes:
        raise PermissionDeniedError(f"Permission denied: required scope '{scope}'")
    return principal


class TokenStore:
    """Small deployment boundary; replace with JWT/OAuth verification in production."""

    def __init__(self, settings: Settings) -> None:
        self._tokens = self._parse(settings)

    @staticmethod
    def _digest(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    def _parse(self, settings: Settings) -> dict[str, Principal]:
        entries = settings.bearer_tokens
        if settings.auth_mode == "demo":
            entries = "demo-reader:catalog:read;demo-operator:catalog:read,calculator:use"
        if settings.auth_mode == "disabled":
            return {}

        tokens: dict[str, Principal] = {}
        for index, entry in enumerate(filter(None, (part.strip() for part in entries.split(";")))):
            token, separator, scopes_text = entry.partition(":")
            if not separator or not token or not scopes_text:
                raise ValueError("Each MCP_BEARER_TOKENS entry must be token:scope[,scope]")
            scopes = frozenset(scope.strip() for scope in scopes_text.split(",") if scope.strip())
            tokens[self._digest(token)] = Principal(f"token-{index + 1}", scopes)
        return tokens

    def verify(self, token: str) -> Principal | None:
        digest = self._digest(token)
        for candidate, principal in self._tokens.items():
            if hmac.compare_digest(digest, candidate):
                return principal
        return None
