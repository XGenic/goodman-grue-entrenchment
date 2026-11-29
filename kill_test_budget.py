"""Shared OpenAI Responses runner, atomic spend ledger, and statistical helpers for kill tests.

Leaves the historical study_budget.py / study_spend.sqlite3 untouched so earlier frozen manifests
keep verifying byte-for-byte. Tracks this kill-test wave in kill_test_spend.sqlite3 under a
hard cumulative cap (default $40.00) plus per-study caps.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import sqlite3
import ssl
import threading
import time
import urllib.error
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing
from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parent
LEDGER = ROOT / "kill_test_spend.sqlite3"
NANO = 1_000_000_000
ALLOWANCE = 40 * NANO  # $40.00 hard wave cap across all 9 kill tests
OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"

MODEL_PRICES: Dict[str, Dict[str, float]] = {
    "gpt-4.1-mini-2025-04-14": {"input": 0.40, "cached_input": 0.10, "output": 1.60},
    "gpt-4o-mini-2024-07-18": {"input": 0.15, "cached_input": 0.075, "output": 0.60},
    "gpt-4.1-2025-04-14": {"input": 2.00, "cached_input": 0.50, "output": 8.00},
    "gpt-6-luna": {"input": 0.10, "cached_input": 0.01, "output": 0.50},
    "gpt-5-mini-2025-08-07": {"input": 0.25, "cached_input": 0.025, "output": 2.00},
    "gpt-5.4-mini-2026-03-17": {"input": 0.75, "cached_input": 0.075, "output": 4.50},
    "gpt-5.4-2026-03-05": {"input": 2.50, "cached_input": 0.25, "output": 15.00},
    "o3-2025-04-16": {"input": 2.00, "cached_input": 0.50, "output": 8.00},
}


def money(units: int) -> str:
    return format(Decimal(units) / NANO, "f")


def sha256_json(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack(obj: Any) -> bytes:
    return zlib.compress(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8"), 6)


def unpack(blob: bytes) -> Any:
    return json.loads(zlib.decompress(blob).decode("utf-8"))


def extract_output_text(response: Dict[str, Any]) -> str:
    parts: List[str] = []
    for item in response.get("output", []) or []:
        if item.get("type") != "message":
            continue
        for content in item.get("content", []) or []:
            if content.get("type") == "output_text":
                parts.append(content.get("text", ""))
    return "".join(parts)


def load_openai_key() -> str:
    """Load an OpenAI API key from env or local repo .env files without ever logging it."""
    for var in ("OPENAI_API_KEY", "OPEN_API_KEY"):
        val = os.environ.get(var, "").strip()
        if re.fullmatch(r"sk-[\w-]+", val):
            os.environ["OPENAI_API_KEY"] = val
            return val
    candidates = [
        ROOT / ".env",
        ROOT / "c2_instruction_hierarchy_gang_effects" / ".env",
        ROOT / "epistemic_efference_copy" / ".env",
    ]
    for path in candidates:
        if path.is_file():
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                m = re.fullmatch(
                    r"""\s*(?:export\s+)?(?:OPENAI_API_KEY|OPEN_API_KEY)\s*=\s*['"]?(sk-[\w-]+)['"]?\s*(?:#.*)?""",
                    line,
                )
                if m:
                    os.environ["OPENAI_API_KEY"] = m[1]
                    return m[1]
    raise RuntimeError("No usable OpenAI API key found in environment or local .env files")


def cost_nano(model: str, input_tokens: int, output_tokens: int, cached_tokens: int = 0) -> int:
    if model not in MODEL_PRICES:
        raise ValueError(f"Unregistered model pricing for {model!r}")
    p = MODEL_PRICES[model]
    fresh = max(0, input_tokens - cached_tokens)
    val = (
        Decimal(fresh) * Decimal(str(p["input"]))
        + Decimal(cached_tokens) * Decimal(str(p["cached_input"]))
        + Decimal(output_tokens) * Decimal(str(p["output"]))
    ) * NANO / Decimal(1_000_000)
    return int(val.to_integral_value(rounding=ROUND_CEILING))


def upper_cost_nano(body: Dict[str, Any]) -> int:
    model = body["model"]
    max_out = body["max_output_tokens"]
    if type(max_out) is not int or max_out <= 0:
        raise ValueError("max_output_tokens must be a positive int")
    msgs = body["input"]
    if not isinstance(msgs, list) or not msgs:
        raise ValueError("input must be a non-empty list of messages")
    upper_in = 256
    for m in msgs:
        if not isinstance(m, dict) or not isinstance(m.get("content"), str):
            raise ValueError("Each message must be a dict with string content")
        upper_in += 32 + len(m["content"].encode("utf-8"))
    # OpenAI Responses API max_output_tokens already caps reasoning + visible output tokens combined.
    return cost_nano(model, upper_in, max_out, 0)


def init_ledger(path: Path = LEDGER) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=30)) as db:
        db.execute("PRAGMA journal_mode=DELETE")
        db.execute("PRAGMA synchronous=FULL")
        with db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS spend (
                    id INTEGER PRIMARY KEY,
                    study TEXT NOT NULL,
                    model TEXT NOT NULL,
                    request_hash TEXT NOT NULL,
                    reservation INTEGER NOT NULL,
                    charge INTEGER,
                    response_id TEXT
                )"""
            )


def status(path: Path = LEDGER) -> Dict[str, Any]:
    rows = []
    if path.exists():
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            rows = db.execute(
                """SELECT study, COUNT(*), SUM(COALESCE(charge,0)),
                          SUM(CASE WHEN charge IS NULL THEN reservation ELSE 0 END)
                   FROM spend GROUP BY study ORDER BY study"""
            ).fetchall()
    known = sum(r[2] for r in rows)
    held = sum(r[3] for r in rows)
    return {
        "cap_usd": money(ALLOWANCE),
        "charged_usd": money(known),
        "open_reservations_usd": money(held),
        "remaining_usd": money(ALLOWANCE - known - held),
        "studies": {
            name: {"attempts": n, "charged_usd": money(charge), "held_usd": money(hold)}
            for name, n, charge, hold in rows
        },
    }


@dataclass(frozen=True)
class Task:
    key: str
    body: Dict[str, Any]


class OpenAIResponsesClient:
    """Thread-safe rate-limited OpenAI Responses API client."""

    def __init__(self, min_gap_s: float = 0.04, timeout_s: int = 120):
        self.min_gap_s = min_gap_s
        self.timeout_s = timeout_s
        self._lock = threading.Lock()
        self._next_t = 0.0

    def send(self, body: Dict[str, Any]) -> Dict[str, Any]:
        key = os.environ.get("OPENAI_API_KEY", "")
        if not key or not key.isascii() or any(ord(c) <= 32 for c in key):
            raise RuntimeError("OPENAI_API_KEY is missing or malformed")
        with self._lock:
            now = time.monotonic()
            start = max(now, self._next_t)
            self._next_t = start + self.min_gap_s
        if start > now:
            time.sleep(start - now)
        req = urllib.request.Request(
            OPENAI_RESPONSES_URL,
            data=json.dumps(body).encode("utf-8"),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            method="POST",
        )
        ctx = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE") or None)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_s, context=ctx) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500].replace(key, "[REDACTED]")
            raise RuntimeError(f"HTTP {exc.code} from provider: {detail}") from None


class StudyRunner:
    """Atomic per-study collector with shared wave ledger and exact offline replay."""

    ALLOWED_KEYS = {
        "model",
        "input",
        "store",
        "service_tier",
        "temperature",
        "top_p",
        "max_output_tokens",
        "reasoning",
        "text",
    }

    def __init__(
        self,
        study_id: str,
        raw_db_path: Path,
        study_cap_usd: float,
        manifest: Dict[str, Any],
        ledger_path: Path = LEDGER,
        allowance_nano: int = ALLOWANCE,
        client: Optional[Any] = None,
    ):
        self.study_id = study_id
        self.raw_db_path = Path(raw_db_path)
        self.study_cap_nano = int((Decimal(str(study_cap_usd)) * NANO).to_integral_value(rounding=ROUND_CEILING))
        self.manifest = manifest
        self.ledger_path = Path(ledger_path)
        self.allowance_nano = allowance_nano
        self.client = client

    def _connect(self, readonly: bool = False) -> sqlite3.Connection:
        if not readonly:
            init_ledger(self.ledger_path)
            self.raw_db_path.parent.mkdir(parents=True, exist_ok=True)
            db = sqlite3.connect(self.raw_db_path.resolve().as_uri() + "?mode=rwc", uri=True, timeout=60)
            db.execute("ATTACH DATABASE ? AS budget", (self.ledger_path.resolve().as_uri() + "?mode=rw",))
            for name in ("main", "budget"):
                db.execute(f"PRAGMA {name}.journal_mode=DELETE")
                db.execute(f"PRAGMA {name}.synchronous=FULL")
            db.execute("CREATE TABLE IF NOT EXISTS design (id INTEGER PRIMARY KEY, manifest BLOB NOT NULL)")
            db.execute(
                """CREATE TABLE IF NOT EXISTS attempts (
                    key TEXT NOT NULL,
                    attempt INTEGER NOT NULL,
                    wave TEXT NOT NULL,
                    ticket INTEGER NOT NULL UNIQUE,
                    state TEXT NOT NULL,
                    digest TEXT NOT NULL,
                    request BLOB NOT NULL,
                    response BLOB,
                    error TEXT,
                    PRIMARY KEY (key, attempt)
                )"""
            )
            db.execute("CREATE INDEX IF NOT EXISTS idx_attempts_wave ON attempts(wave)")
            with db:
                db.execute("INSERT OR IGNORE INTO design VALUES (1, ?)", (pack(self.manifest),))
        else:
            db = sqlite3.connect(self.raw_db_path.resolve().as_uri() + "?mode=ro", uri=True, timeout=30)
            db.execute("ATTACH DATABASE ? AS budget", (self.ledger_path.resolve().as_uri() + "?mode=ro",))
        saved = unpack(db.execute("SELECT manifest FROM design WHERE id=1").fetchone()[0])
        if sha256_json(saved) != sha256_json(self.manifest):
            db.close()
            raise ValueError(f"Manifest mismatch in {self.raw_db_path}")
        return db

    def _validate_body(self, body: Dict[str, Any]) -> None:
        extra = set(body) - self.ALLOWED_KEYS
        if extra:
            raise ValueError(f"Disallowed request keys: {sorted(extra)}")
        if body.get("store") is not False:
            raise ValueError("Requests must set store=False")
        if body.get("service_tier") != "default":
            raise ValueError("Requests must set service_tier='default'")
        if body.get("model") not in MODEL_PRICES:
            raise ValueError(f"Unregistered model: {body.get('model')}")

    def run_wave(self, wave: str, tasks: Sequence[Task], live: bool = False, workers: int = 12) -> Dict[str, Dict[str, Any]]:
        """Execute (if live) and load all latest responses for a wave."""
        if live:
            if self.client is None:
                load_openai_key()
                self.client = OpenAIResponsesClient()
            with closing(self._connect(readonly=False)) as db:
                for round_idx in range(4):
                    ready: List[Tuple[Task, int]] = []
                    with db:
                        db.execute("BEGIN IMMEDIATE")
                        total, own = db.execute(
                            """SELECT COALESCE(SUM(COALESCE(charge, reservation)), 0),
                                      COALESCE(SUM(CASE WHEN study=? THEN COALESCE(charge, reservation) ELSE 0 END), 0)
                               FROM budget.spend""",
                            (self.study_id,),
                        ).fetchone()
                        for t in tasks:
                            self._validate_body(t.body)
                            h = sha256_json(t.body)
                            prev = db.execute(
                                "SELECT attempt, state, digest FROM attempts WHERE key=? ORDER BY attempt DESC LIMIT 1",
                                (t.key,),
                            ).fetchone()
                            if prev and prev[2] != h:
                                raise ValueError(f"Request digest changed on resume for {t.key}")
                            if prev and (prev[1] != "rate_limit" or prev[0] >= 4):
                                continue
                            upper = upper_cost_nano(t.body)
                            if total + upper > self.allowance_nano:
                                raise RuntimeError(
                                    f"Wave allowance ${money(self.allowance_nano)} would be exceeded at {t.key}"
                                )
                            if own + upper > self.study_cap_nano:
                                raise RuntimeError(
                                    f"Study cap ${money(self.study_cap_nano)} would be exceeded at {t.key}"
                                )
                            total += upper
                            own += upper
                            ticket = db.execute(
                                "INSERT INTO budget.spend(study, model, request_hash, reservation) VALUES (?,?,?,?)",
                                (self.study_id, t.body["model"], h, upper),
                            ).lastrowid
                            attempt = 1 if not prev else prev[0] + 1
                            db.execute(
                                "INSERT INTO attempts VALUES (?,?,?,?,'pending',?,?,NULL,NULL)",
                                (t.key, attempt, wave, ticket, h, pack(t.body)),
                            )
                            ready.append((t, ticket))
                    if not ready:
                        break
                    results: List[Tuple[Task, int, str, Optional[Dict[str, Any]], Optional[str], Optional[int]]] = []
                    with ThreadPoolExecutor(max_workers=workers) as pool:
                        fut_map = {pool.submit(self.client.send, t.body): (t, ticket) for t, ticket in ready}
                        for fut in as_completed(fut_map):
                            t, ticket = fut_map[fut]
                            try:
                                resp = fut.result()
                                u = resp.get("usage") or {}
                                in_tok = u.get("input_tokens")
                                out_tok = u.get("output_tokens")
                                cached = (u.get("input_tokens_details") or {}).get("cached_tokens", 0)
                                if not all(type(x) is int for x in (in_tok, out_tok, cached)):
                                    raise RuntimeError("Missing integer usage counts in provider response")
                                chg = cost_nano(t.body["model"], in_tok, out_tok, cached)
                                results.append((t, ticket, "returned", resp, None, chg))
                            except Exception as exc:
                                err = str(exc)[:600]
                                if err.startswith("HTTP 429 ") and "insufficient_quota" not in err:
                                    results.append((t, ticket, "rate_limit", None, err, 0))
                                elif err.startswith(("HTTP 400 ", "HTTP 401 ", "HTTP 403 ", "HTTP 404 ", "HTTP 429 ")):
                                    results.append((t, ticket, "error", None, err, 0))
                                else:
                                    # Keep full reservation for ambiguous transport/5xx errors
                                    results.append((t, ticket, "error", None, err, None))
                    with db:
                        db.execute("BEGIN IMMEDIATE")
                        for t, ticket, state, resp, err, chg in results:
                            rid = resp.get("id") if resp and chg is not None else None
                            if chg is not None:
                                db.execute(
                                    "UPDATE budget.spend SET charge=?, response_id=? WHERE id=? AND study=?",
                                    (chg, rid, ticket, self.study_id),
                                )
                            db.execute(
                                "UPDATE attempts SET state=?, response=?, error=? WHERE ticket=?",
                                (state, pack(resp) if resp is not None else None, err, ticket),
                            )
                    n_rl = sum(1 for r in results if r[2] == "rate_limit")
                    if n_rl == 0:
                        break
                    time.sleep(min(2.0 * (2 ** round_idx), 15.0))
        return self.load_wave(wave, tasks)

    def load_wave(self, wave: str, tasks: Sequence[Task]) -> Dict[str, Dict[str, Any]]:
        by_key = {t.key: t for t in tasks}
        out: Dict[str, Dict[str, Any]] = {}
        with closing(self._connect(readonly=True)) as db:
            rows = db.execute(
                """SELECT a.key, a.attempt, a.state, a.digest, a.response, a.error,
                          b.charge, b.reservation, b.response_id
                   FROM attempts a JOIN budget.spend b ON b.id = a.ticket
                   WHERE a.wave=? ORDER BY a.key, a.attempt""",
                (wave,),
            ).fetchall()
        for key, attempt, state, digest, resp_blob, err, chg, res, rid in rows:
            if key not in by_key:
                continue
            if digest != sha256_json(by_key[key].body):
                raise ValueError(f"Stored digest mismatch for {key}")
            resp = unpack(resp_blob) if resp_blob is not None else None
            out[key] = {
                "attempt": attempt,
                "state": state,
                "response": resp,
                "text": extract_output_text(resp) if resp is not None else "",
                "status": resp.get("status") if resp is not None else None,
                "error": err,
                "charge_nano": chg,
                "reservation_nano": res,
                "response_id": rid,
            }
        missing = set(by_key) - set(out)
        if missing:
            raise ValueError(f"Wave {wave!r} incomplete: {len(missing)} missing keys")
        return out

    def study_spend(self) -> Dict[str, Any]:
        with closing(sqlite3.connect(self.ledger_path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            n, chg, held = db.execute(
                """SELECT COUNT(*), COALESCE(SUM(COALESCE(charge,0)),0),
                          COALESCE(SUM(CASE WHEN charge IS NULL THEN reservation ELSE 0 END),0)
                   FROM spend WHERE study=?""",
                (self.study_id,),
            ).fetchone()
        return {"attempts": n, "charged_usd": money(chg), "held_usd": money(held)}


# ---- Statistical helpers ----

def paired_bootstrap_ci(
    diffs: Sequence[float],
    n_boot: int = 10_000,
    seed: int = 20261128,
    alpha: float = 0.05,
) -> Tuple[float, float, float]:
    """Return (mean, lo, hi) percentile bootstrap CI over paired unit differences."""
    arr = [float(x) for x in diffs]
    n = len(arr)
    if n == 0:
        return (0.0, 0.0, 0.0)
    mean = sum(arr) / n
    rng = random.Random(seed)
    samples = sorted(sum(arr[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
    lo = samples[int(math.floor((alpha / 2.0) * n_boot))]
    hi = samples[min(n_boot - 1, int(math.ceil((1.0 - alpha / 2.0) * n_boot)) - 1)]
    return (mean, lo, hi)


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float, float]:
    """Return (p, lo, hi) Wilson score interval."""
    if n <= 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return (p, max(0.0, center - half), min(1.0, center + half))


def mcnemar_exact_p(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value from discordant pair counts (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


if __name__ == "__main__":
    print(json.dumps(status(), indent=2))
