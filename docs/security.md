# Security and deployment

The HTTP boundary rejects unknown hosts, oversized requests, invalid bearer
tokens, and callers above the configured rate limit before MCP dispatch.
Individual tools then enforce scopes again in the application layer.

`demo` authentication exists only for local development. Production startup
rejects it. Set `MCP_AUTH_MODE=bearer` and provide semicolon-separated entries
through a secret manager:

```text
MCP_BEARER_TOKENS=random-token:catalog:read;another-token:catalog:read,calculator:use
```

Tokens are hashed on startup and are never logged. For internet-facing use,
replace `TokenStore` with an OAuth 2.1/JWT verifier that checks signature,
issuer, audience, expiry, and scopes. Keep TLS termination and coarse rate
limiting at the gateway; retain application-level scope checks.

Set `MCP_ALLOWED_HOSTS` to the exact public hostname and configure trusted
proxy behavior deliberately. The default server ignores forwarded headers.

