---
name: qestro
description: "Interact with Qestro AI Testing Platform — run test suites, generate tests, analyze failures, check QA health, and trigger self-healing. Use `{baseDir}/scripts/qestro-client.py` for all API calls."
metadata: { "openclaw": { "emoji": "🧪", "requires": { "env": ["QESTRO_API_KEY"] } } }
---

# Qestro QA Platform

Use this skill when the user wants to manage QA testing, run test suites, generate test cases, or analyze failures on the Qestro platform.

## Setup

Set these environment variables:

- `QESTRO_API_URL` — Qestro API endpoint (default: `https://api.qestro.app`)
- `QESTRO_API_KEY` — Your Qestro API key

## Commands

### Dashboard / Status

When the user asks for QA status, coverage, or health:

```bash
python3 {baseDir}/scripts/qestro-client.py dashboard
```

### Run Tests

When the user asks to run a test suite:

```bash
python3 {baseDir}/scripts/qestro-client.py run-suite "<suite-name>"
```

### Generate Tests

When the user describes a test scenario:

```bash
python3 {baseDir}/scripts/qestro-client.py generate --scenario "<description>" --platform <web|mobile|api>
```

### Analyze Failures

When the user asks about test failures:

```bash
python3 {baseDir}/scripts/qestro-client.py failures
python3 {baseDir}/scripts/qestro-client.py analyze <test-id>
```

### Self-Healing

When the user asks to fix broken tests:

```bash
python3 {baseDir}/scripts/qestro-client.py self-heal
```

## Response Guidelines

- Keep responses concise for messaging (under 500 chars for WhatsApp).
- Use emoji for visual clarity: ✅ ❌ 🔄 ⚠️ 📊 🧪
- Include links to the Qestro dashboard when relevant.
- For detailed results, offer summary vs full report.
