# Add a tool

1. Add the smallest domain function in its own module and unit-test it.
2. Define typed inputs and a Pydantic output model in `server.py`.
3. Register the function with `@mcp.tool()` and write a concrete docstring.
4. Call `require_scope()` before reading data or performing work.
5. Return actionable validation errors without credentials or sensitive data.
6. Add an MCP transport test when schema or protocol behavior changes.

Prefer deterministic examples. External systems belong behind an adapter with
timeouts, cancellation, and tests using a fake implementation.

