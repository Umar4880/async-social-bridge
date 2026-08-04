# Contributing to async-social-bridge

Thank you for taking the time to contribute! Every bug report, feature suggestion, and pull request helps make this library better for everyone.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Project Structure](#project-structure)
- [How to Contribute](#how-to-contribute)
  - [Reporting Bugs](#reporting-bugs)
  - [Requesting Features](#requesting-features)
  - [Submitting Pull Requests](#submitting-pull-requests)
- [Adding a New Platform Adapter](#adding-a-new-platform-adapter)
- [Code Standards](#code-standards)
- [Testing](#testing)
- [Commit Message Convention](#commit-message-convention)

---

## Code of Conduct

This project follows a simple rule: **be respectful**. Constructive feedback and collaborative discussion are always welcome. Harassment of any kind will not be tolerated.

---

## Getting Started

Before contributing, please:

1. **Open an issue first** for any significant change (new adapter, API redesign, breaking change). This saves you time and avoids duplicate work.
2. For small fixes (typos, documentation, minor bugs), you can go straight to a pull request.

---

## Development Setup

You will need [uv](https://github.com/astral-sh/uv) installed. If you don't have it:

```bash
pip install uv
```

Then clone and set up the project:

```bash
git clone https://github.com/Umar4880/async-social-bridge.git

# Create virtual environment
uv venv

# Install packages that requires
uv sync
```

Verify everything works:

```bash
make test
```

---

## Project Structure

```
socialbridge-py/
├── src/
│   └── socialbridge/
│       ├── __init__.py       # Public API exports
│       ├── base.py           # BaseAdapter ABC — extend this for new platforms
│       ├── models.py         # IncomingMessage, OutgoingMessage, SendResult (Pydantic)
│       ├── exceptions.py     # Exception hierarchy
│       └── meta/
│           ├── __init__.py
│           ├── parser.py     # Webhook payload parser
│           └── adapter.py    # Unified Meta platform adapter
├── tests/
│   ├── test_metaadapter.py
│   └── test_metaparser.py
│   ├── test_models.py
├── pyproject.toml
├── Makefile
└── README.md
```

---

## How to Contribute

### Reporting Bugs

Please open a [GitHub Issue](https://github.com/Umar4880/async-social-bridge/issues/new) and include:

- A **minimal reproducible example** (the smallest code that triggers the bug)
- The **platform** you are using (WhatsApp, Messenger, Instagram)
- The **error message** and full traceback
- Your Python version (`python --version`) and library version (`pip show async-social-bridge`)

### Requesting Features

Open an issue with the label `enhancement` and describe:

- What problem you are trying to solve
- What your proposed API would look like (even a rough code sketch helps)
- What platform or use case it targets

### Submitting Pull Requests

1. **Fork** the repository and create a branch off `main`:
   ```bash
   git checkout -b feat/telegram-adapter
   ```

2. Make your changes. Follow the [Code Standards](#code-standards) below.

3. **Add tests** for any new behavior. Pull requests without tests will not be merged.

4. Run the full test suite and make sure everything passes:
   ```bash
   make test
   ```

5. **Commit** your changes using the [Conventional Commits](#commit-message-convention) format.

6. Push and open a **Pull Request** against `main`. Fill out the PR template completely.

---

## Adding a New Platform Adapter

This is the most common contribution type. Here is the exact pattern to follow:

### 1. Create `src/socialbridge/<platform>/adapter.py`

Inherit from `BaseAdapter` and implement `send_text_message`:

```python
from socialbridge.base import BaseAdapter
from socialbridge.exceptions import SendError
from socialbridge.models import OutgoingMessage, SendResult


class TelegramAdapter(BaseAdapter):
    def __init__(self, bot_token: str, timeout: float = 30.0):
        super().__init__(
            access_token=bot_token,
            base_url="https://api.telegram.org",
            timeout=timeout,
        )

    async def send_text_message(self, message: OutgoingMessage) -> SendResult:
        resp = await self._client.post(
            f"/bot{self.access_token}/sendMessage",
            json={"chat_id": message.to, "text": message.text},
        )
        if resp.status_code != 200:
            raise SendError(
                message=f"Telegram API returned {resp.status_code}",
                status_code=resp.status_code,
                response_body=resp.text,
            )
        data = resp.json()
        return SendResult(
            success=True,
            metadata={"message_id": str(data["result"]["message_id"])},
            status_code=resp.status_code,
            raw_response=data,
        )
```

### 2. Export from the subpackage `__init__.py`

```python
# src/socialbridge/telegram/__init__.py
from socialbridge.telegram.adapter import TelegramAdapter

__all__ = ["TelegramAdapter"]
```

### 3. Write tests in `tests/test_<platform>.py`

At minimum, write tests for:
- Successful message send (using a mocked `httpx` response)
- A `SendError` raised on a non-200 response

### 4. Update `README.md`

Add the new adapter to the Quick Start section and the feature table.

---

## Code Standards

- **Type hints everywhere.** Every function parameter and return value must be typed.
- **Docstrings on every public class and method.** Use the Google docstring style (same as the rest of the codebase).
- **No unused imports.**
- **Pydantic models for all structured data.** Do not use plain `dict` for public API return values.
- **Raise `socialbridge` exceptions, not raw exceptions.** Never let a bare `httpx.HTTPError` bubble up to the caller.

---

## Testing

Tests live in the `tests/` directory and use `pytest`.

```bash
# Run all tests
make test

# Run a specific file
pytest tests/test_parser.py -v

# Run a specific test
pytest tests/test_parser.py::TestParseWhatsApp::test_parse_simple_text_message -v
```

For adapter tests, use `pytest-anyio` and `unittest.mock` to mock the HTTP responses — **do not make real API calls in tests**.

---

## Commit Message Convention

This project follows the [Conventional Commits](https://www.conventionalcommits.org/) standard:

```
<type>(<scope>): <short description>
```

| Type       | When to use                                  |
|------------|----------------------------------------------|
| `feat`     | New feature or new platform adapter          |
| `fix`      | Bug fix                                      |
| `docs`     | Documentation changes only                   |
| `test`     | Adding or updating tests                     |
| `refactor` | Code change that neither fixes nor adds      |
| `chore`    | Build process, dependency updates, tooling   |

**Examples:**

```
feat(meta): add instagram adapter
fix(parser): handle missing contacts field in whatsapp payload
docs: update contributing guide
test(models): add SendResult failure case
chore: bump httpx to 0.28.0
```

---

Thank you again for contributing. Every improvement, no matter how small, is genuinely appreciated!
