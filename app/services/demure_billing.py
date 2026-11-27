"""Central DemureGram Billing & RAG Indexing Quota Guard for rag-api."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

BILLING_URL = os.environ.get("DEMURE_BILLING_URL", "https://billing.demuregram.com")


def check_rag_quota(email: str, metric: str = "rag_query", enforce_monthly: bool = True) -> dict[str, Any]:
    """Verify RAG indexing or query quota against billing.demuregram.com."""
    payload = json.dumps(
        {
            "email": email.strip().lower(),
            "app": "librechat",
            "metric": metric,
            "cost": 1,
            "enforceMonthlyQuota": enforce_monthly,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{BILLING_URL}/api/ratelimit/check",
        data=payload,
        headers={"content-type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=2.0) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        try:
            data = json.loads(body)
        except Exception:
            data = {"allowed": False, "message": f"RAG quota error (HTTP {exc.code})"}
        data["status"] = exc.code
        return data
    except Exception:
        return {"allowed": True, "status": 200}
