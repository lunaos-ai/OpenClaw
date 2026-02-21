#!/usr/bin/env python3
"""Qestro API Client for OpenClaw Skill — stateless CLI against api.qestro.app"""

import os
import sys
import json
import urllib.request
import urllib.error

QESTRO_API = os.environ.get("QESTRO_API_URL", "https://api.qestro.app")
QESTRO_KEY = os.environ.get("QESTRO_API_KEY", "")


def api_request(method, path, data=None):
    """Make authenticated request to Qestro API."""
    url = f"{QESTRO_API}/api{path}"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {QESTRO_KEY}",
    }
    req_data = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=req_data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return {"error": True, "status": e.code, "message": e.read().decode()}
    except Exception as e:
        return {"error": True, "message": str(e)}


def dashboard():
    """Get dashboard statistics."""
    result = api_request("GET", "/dashboard/stats")
    if result.get("success"):
        d = result["data"]
        print("📊 Qestro Dashboard")
        print(f"• Test Cases: {d['testCases']['total']} ({d['testCases']['active']} active)")
        print(f"• Coverage: {d['execution']['coverage']}%")
        print(f"• Pass Rate: {d['execution']['statusBreakdown']['passed']}%")
        print(f"• Security: {d['security']['grade']} ({d['security']['score']}/100)")
        print(f"• AI Generated: {d['aiStats']['generated']} tests this week")
        print(f"• Self-Healed: {d['aiStats']['selfHealed']} tests saved")
    else:
        print(f"❌ Error: {result.get('message', 'Unknown error')}")


def run_suite(suite_name):
    """Execute a test suite."""
    result = api_request("POST", "/tests/execute", {"suite": suite_name, "browser": "chromium"})
    if result.get("success"):
        print(f"🧪 Suite '{suite_name}' started")
        print(f"Run ID: {result['data']['id']}")
        print(f"Status: {result['data']['status']}")
    else:
        print(f"❌ Failed to start: {result.get('message')}")


def generate_test(scenario, platform="web"):
    """Generate a test case using AI."""
    result = api_request("POST", "/ai/generate-test", {"scenario": scenario, "platform": platform})
    if result.get("success"):
        d = result["data"]
        print("✅ Test Generated!")
        print(f"Platform: {platform}")
        print(f"Confidence: {d.get('confidence', 'N/A')}%")
        print(f"\n```\n{d.get('code', 'No code generated')}\n```")
    else:
        print(f"❌ Generation failed: {result.get('message')}")


def analyze_failure(test_id):
    """Analyze a test failure."""
    result = api_request("POST", "/ai/analyze-failure", {"testId": test_id})
    if result.get("success"):
        d = result["data"]
        print(f"🔍 Failure Analysis for {test_id}")
        print(f"Root Cause: {d.get('rootCause', 'Unknown')}")
        print(f"Category: {d.get('category', 'Unknown')}")
        print(f"Suggestion: {d.get('suggestion', 'No suggestion')}")
    else:
        print(f"❌ Analysis failed: {result.get('message')}")


def get_failures():
    """Get latest test failures."""
    result = api_request("GET", "/automation-runs?status=failed&limit=5")
    if result.get("success"):
        runs = result.get("data", [])
        if not runs:
            print("✅ No recent failures!")
        else:
            print(f"⚠️ {len(runs)} Recent Failures:")
            for r in runs:
                print(f"  ❌ {r.get('name', 'Unknown')} — {r.get('error', 'No details')}")
    else:
        print(f"❌ Error: {result.get('message')}")


def self_heal():
    """Trigger AI self-healing for broken tests."""
    result = api_request("POST", "/ai/self-healing/trigger", {})
    if result.get("success"):
        d = result.get("data", {})
        print(f"🔧 Self-Healing triggered")
        print(f"Fixed: {d.get('fixed', 0)} tests")
        print(f"Skipped: {d.get('skipped', 0)}")
    else:
        print(f"❌ Self-healing failed: {result.get('message')}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "dashboard"

    if cmd == "dashboard":
        dashboard()
    elif cmd == "run-suite" and len(sys.argv) > 2:
        run_suite(sys.argv[2])
    elif cmd == "generate" and "--scenario" in sys.argv:
        idx = sys.argv.index("--scenario") + 1
        scenario = sys.argv[idx]
        platform = "web"
        if "--platform" in sys.argv:
            platform = sys.argv[sys.argv.index("--platform") + 1]
        generate_test(scenario, platform)
    elif cmd == "analyze" and len(sys.argv) > 2:
        analyze_failure(sys.argv[2])
    elif cmd == "failures":
        get_failures()
    elif cmd == "self-heal":
        self_heal()
    else:
        print("Usage: qestro-client.py <dashboard|run-suite|generate|analyze|failures|self-heal> [args]")
