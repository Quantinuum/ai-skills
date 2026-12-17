# Setup & Authentication

## Install

```bash
pip install -r qnexus/requirements.txt      # quantinuum-nexus~=26.2.0 (Platform v26.2)
pip install "qnexus[qiskit]" pytket-qir     # optional: Qiskit/Aer noise models & pytket-qir
```

- Requires **CPython 3.12–3.14** (`>=3.12, <3.15`; Python 3.14 is not supported
  on Intel macOS or `x86_64` Rosetta on Apple Silicon) for the Nexus Developer
  Platform v26.2 (`quantinuum-nexus~=26.2.0`, bundling `qnexus 0.52.x`,
  `quantinuum-schemas 8.1.x`, `pytket 2.18.x`, `guppylang 1.2.x`,
  `hugr-qir 0.4.x`, and `selene-core 0.3.x`).
- `quantinuum-nexus` is a dependency metapackage only — there is no
  `quantinuum_nexus` Python module to import; import `qnexus` directly.
- On standalone `pip install qnexus` (`0.50.0+`), `import qnexus` works without
  `selene-core`; `selene-core` is only needed when downloading Selene runtime
  traces (`download_runtime_traces()`), and `hugr-qir>=0.3.0` is only needed
  for `ExecutionResultRef.download_h2_qsysresult()`. Both are pre-bundled by
  `quantinuum-nexus~=26.2.0`.
- Alternative to local install: the **Nexus Lab** (hosted JupyterHub at
  `nexus.quantinuum.com`) has `qnexus` pre-installed and pre-authenticated.

## Login flows

```python
import qnexus as qnx

qnx.login()                       # recommended: prints a URL + code, verify in browser
qnx.login_with_credentials()      # interactive email/password prompt in terminal
qnx.auth.login_no_interaction(user="you@example.com", pwd=...)  # scripted (avoid hardcoding)
qnx.login_with_token(refresh_token)  # non-interactive, token held in memory
qnx.logout()                      # clear stored tokens
```

- `qnx.login(force=True)` re-authenticates even if tokens exist.
- Region: `qnx.login(region="us")` (default) or `"sg"`. The region can also be
  set per-job (`target_region=`) or via context
  (`qnx.context.set_active_target_region("sg")`).
- Tokens are cached on disk under `~/.qnx/auth` (config `token_path`), so login
  persists across sessions.

## Checking auth state

```python
qnx.auth.is_logged_in()        # True/False (validates tokens)
qnx.users.get_self()           # UserRef of the logged-in user (id, display_name)
qnx.auth.get_token_expiry()    # seconds until the refresh token expires
```

A script that may run unattended should start with:

```python
if not qnx.auth.is_logged_in():
    qnx.login()   # requires a human to complete the browser step
```

## Configuration (`qnx.config`)

`qnx.config.CONFIG` (an instance of `qnexus.config.Config`, backed by
`pydantic-settings`) controls the Nexus endpoint and token paths:

- Endpoint fields: `domain` (default `"nexus.quantinuum.com"`, alias
  `NEXUS_DOMAIN` or `NEXUS_HOST`), `protocol` (`"https"`),
  `websockets_protocol` (`"wss"`), `port` (`443`), `httpx_verify` (`True`),
  plus computed `.url` and `.websockets_url`.
- Auth fields: `store_tokens` (set `False` to keep tokens in memory only),
  `token_path` (`".qnx/auth"`), and `managed_token_path`
  (`".qnx/managed_auth"` for read-only mounted token environments).
- Configure custom Nexus deployments via `NEXUS_<FIELD>` environment variables
  (e.g. `NEXUS_DOMAIN`, `NEXUS_PORT`, `NEXUS_PROTOCOL`) or an env file at
  `~/.qnexus/config` (overridable via `NEXUS_CONFIG_FILE`).

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: quantinuum_nexus` | `quantinuum-nexus` is a metapackage only; `import qnexus` instead |
| `AuthenticationError` / 401 on any call | Refresh token expired → `qnx.login(force=True)` |
| Login loop in headless environment | Use `login_with_token(...)` or run once locally; tokens persist in `~/.qnx/auth` |
| Wrong account | `qnx.logout()` then `qnx.login(force=True)` |
