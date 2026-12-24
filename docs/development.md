# Development and release checks

`orbit-ai-agents` owns typed tool registration, authorization-first dispatch, and agent/memory
protocols. It does not own model clients, autonomous loops, durable memory, or application identity.
Read [the architecture guide](architecture.md) before changing public behavior.

## Local setup

The package supports CPython 3.11 through 3.14. From the workspace root, install its local contract
dependencies and development tools:

```bash
python -m pip install -e ./orbit-ai -e ./orbit-ai-security -e './orbit-ai-agents[dev]'
```

Run the same checks as CI from the repository root:

```bash
python -m pytest -q
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy
python -m build
pip-audit --skip-editable --progress-spinner off
```

Use deterministic local tests. Provider calls, model downloads, credentials, and paid services
must remain opt-in.

## Tool-dispatch changes

- Preserve deny-by-default behavior. A model-requested tool is untrusted input and must not run
  without an explicit `ALLOW` decision from the configured `orbit-ai-security` policy.
- A `REQUIRE_REVIEW` decision blocks dispatch. Human approval and any later dispatch are owned by
  the application; the dispatcher does not implement an approval flow or autonomous loop.
- Preserve strict `ToolInput` validation and bounded JSON input/output. Test malformed schemas,
  oversized values, invalid JSON, unknown tools, policy failures, handler failures, and cancellation.
- Keep handler exception details and tool arguments out of public errors, logs, and repr output.
  Tool results are untrusted data and need application filtering before they are sent to a model or
  shown to a user.
- Add a changelog entry and migration notes when authorization order, validation, limits, public
  tool schemas, or result/error semantics change. Review compatibility with `orbit-ai` and
  `orbit-ai-security` consumers.

## Release readiness

This repository is in pre-alpha development and has no published release. CI validates the source
checkout on CPython 3.11–3.14, builds artifacts, and audits dependencies; it does not install the
built artifacts or publish a package.

Before a release:

- Align the version and dated changelog entry. Review Python support, Pydantic, `orbit-ai`, and
  `orbit-ai-security` dependency bounds, Apache-2.0 metadata, and wheel/source contents.
- Require the hosted Python 3.11–3.14 matrix on the exact release commit, including tool-dispatch
  tests, lint/format checks, strict typing, package builds, and dependency audit.
- Install the wheel and source distribution in clean environments. Verify public agent/tool
  modules and `py.typed` are packaged, and the runtime install has no development-only tools or
  provider SDKs.
- Review deny-by-default dispatch, authorization-before-handler behavior, strict argument
  validation, input/output size bounds, review-required denial, and sanitized failure paths.
  Confirm the package is not described as an autonomous agent or durable memory system.
- Verify package ownership, release permissions, and protected publishing controls. Use artifact
  provenance and short-lived credentials where supported.

Until artifact installation and publishing controls are verified, do not publish from a local
checkout or describe pre-alpha contracts as a complete agent runtime.
