"""Multi-provider budget guard and raw-traffic archiver for Anthropic & OpenRouter.

Mirrors the atomic SQLite reservation/reconciliation architecture of kill_test_budget.py
while keeping kill_test_budget.py and its OpenAI `spend` table completely untouched.
"""

from __future__ import annotations

import concurrent.futures
import dataclasses
import hashlib
import json
import os
import random
import sqlite3
import threading
import time
import urllib.error
import urllib.request
import zlib
from contextlib import closing
from decimal import Decimal
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent
SPEND_DB = ROOT / "kill_test_spend.sqlite3"
NANO = Decimal("1000000000")

PROVIDER_CAPS_USD: Dict[str, Decimal] = {
    "anthropic": Decimal("4.74"),
    "openrouter": Decimal("5.10"),
}

# Exact per-1M token pricing (input, output) in USD (checked live 2026-11-28).
ANTHROPIC_PRICES: Dict[str, Tuple[Decimal, Decimal]] = {
    "claude-haiku-4-5-20251001": (Decimal("1.00"), Decimal("5.00")),
    "claude-haiku-5-5": (Decimal("0.10"), Decimal("0.50")),
    "claude-sonnet-4-6": (Decimal("3.00"), Decimal("15.00")),
    "claude-sonnet-5-5": (Decimal("2.00"), Decimal("10.00")),
    "claude-opus-5-5": (Decimal("4.00"), Decimal("20.00")),
}

OPENROUTER_PRICES: Dict[str, Tuple[Decimal, Decimal]] = {
    "google/gemini-2.5-flash-lite": (Decimal("0.10"), Decimal("0.40")),
    "google/gemini-2.5-flash": (Decimal("0.30"), Decimal("2.50")),
    "google/gemini-3.8-flash": (Decimal("0.75"), Decimal("3.75")),
    "google/gemini-4-hydrogen": (Decimal("1.50"), Decimal("7.50")),
    "google/gemini-4-neon": (Decimal("3.00"), Decimal("15.00")),
    "deepseek/deepseek-v3.2": (Decimal("0.26"), Decimal("0.38")),
    "deepseek/deepseek-r1-0528": (Decimal("0.50"), Decimal("2.18")),
    "qwen/qwen3.5-9b": (Decimal("0.085"), Decimal("0.125")),
    "qwen/qwen3-32b": (Decimal("0.08"), Decimal("0.28")),
    "qwen/qwen3-235b-a22b-2507": (Decimal("0.14"), Decimal("0.80")),
    "qwen/qwen4-max": (Decimal("1.425"), Decimal("4.275")),
    "meta-llama/llama-4-scout": (Decimal("0.10"), Decimal("0.30")),
    "meta-llama/llama-4-maverick": (Decimal("0.35"), Decimal("1.00")),
    "meta-llama/llama-3.3-70b-instruct": (Decimal("0.59"), Decimal("0.79")),
    "mistralai/mistral-small-3.2-24b-instruct": (Decimal("0.075"), Decimal("0.20")),
    "mistralai/mistral-large-4-0": (Decimal("0.70"), Decimal("2.10")),
    "x-ai/grok-4.7": (Decimal("2.00"), Decimal("6.00")),
}


class BudgetExceeded(RuntimeError):
    pass


def sha256_json(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def load_env_key(var_name: str, env_path: Optional[Path] = None) -> str:
    val = os.environ.get(var_name, "").strip()
    if val:
        return val
    p = env_path or (ROOT / ".env")
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            if k.strip() == var_name:
                v = v.strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in ("'", '"'):
                    v = v[1:-1]
                if v:
                    return v
    raise RuntimeError(f"Missing {var_name} in environment or {p}")


def _to_nanodollars(usd: Decimal) -> int:
    return int((usd * NANO).to_integral_value())


def _from_nanodollars(n: int) -> str:
    return format((Decimal(n) / NANO).normalize(), "f")


def _price_pair(provider: str, model: str) -> Tuple[Decimal, Decimal]:
    if provider == "anthropic":
        if model not in ANTHROPIC_PRICES:
            raise KeyError(f"Unpriced Anthropic model: {model}")
        return ANTHROPIC_PRICES[model]
    if provider == "openrouter":
        if model not in OPENROUTER_PRICES:
            raise KeyError(f"Unpriced OpenRouter model: {model}")
        return OPENROUTER_PRICES[model]
    raise ValueError(f"Unknown provider: {provider}")


def estimate_reservation_nano(provider: str, body: Dict[str, Any]) -> int:
    model = str(body["model"])
    pin, pout = _price_pair(provider, model)
    # Conservative input estimate: chars / 3 + 256 overhead (+1300 for Grok hidden prompt)
    raw_len = len(json.dumps(body))
    est_in = max(raw_len // 3 + 256, 512)
    if model.startswith("x-ai/"):
        est_in += 1400
    est_out = int(body.get("max_tokens", 512))
    usd = (Decimal(est_in) * pin + Decimal(est_out) * pout) / Decimal(1_000_000)
    return max(_to_nanodollars(usd), 1)


def compute_charge_nano(provider: str, model: str, resp: Dict[str, Any]) -> int:
    usage = resp.get("usage") or {}
    if provider == "openrouter":
        or_cost = usage.get("cost")
        if isinstance(or_cost, (int, float)) and or_cost >= 0:
            return _to_nanodollars(Decimal(str(or_cost)))
        pin, pout = _price_pair(provider, model)
        in_tok = int(usage.get("prompt_tokens", 0) or 0)
        out_tok = int(usage.get("completion_tokens", 0) or 0)
        usd = (Decimal(in_tok) * pin + Decimal(out_tok) * pout) / Decimal(1_000_000)
        return _to_nanodollars(usd)
    if provider == "anthropic":
        pin, pout = _price_pair(provider, model)
        in_tok = int(usage.get("input_tokens", 0) or 0)
        cache_create = int(usage.get("cache_creation_input_tokens", 0) or 0)
        cache_read = int(usage.get("cache_read_input_tokens", 0) or 0)
        out_tok = int(usage.get("output_tokens", 0) or 0)
        usd = (
            Decimal(in_tok) * pin
            + Decimal(cache_create) * pin * Decimal("1.25")
            + Decimal(cache_read) * pin * Decimal("0.10")
            + Decimal(out_tok) * pout
        ) / Decimal(1_000_000)
        return _to_nanodollars(usd)
    raise ValueError(f"Unknown provider: {provider}")


def extract_text(provider: str, resp: Dict[str, Any]) -> str:
    if provider == "anthropic":
        parts = []
        for blk in resp.get("content", []):
            if isinstance(blk, dict) and blk.get("type") == "text":
                parts.append(str(blk.get("text", "")))
        return "\n".join(parts).strip()
    if provider == "openrouter":
        choices = resp.get("choices") or []
        if not choices:
            return ""
        msg = choices[0].get("message") or {}
        content = msg.get("content")
        if isinstance(content, str):
            return content.strip()
        if isinstance(content, list):
            return "\n".join(
                str(p.get("text", "")) for p in content if isinstance(p, dict) and p.get("type") == "text"
            ).strip()
        return ""
    raise ValueError(f"Unknown provider: {provider}")


class ProviderLedger:
    def __init__(self, db_path: Path = SPEND_DB, provider_caps: Optional[Dict[str, Decimal]] = None):
        self.db_path = Path(db_path)
        self.caps = provider_caps or dict(PROVIDER_CAPS_USD)
        self._lock = threading.Lock()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(str(self.db_path), timeout=60, isolation_level=None)
        con.execute("PRAGMA journal_mode=WAL")
        return con

    def _init_db(self) -> None:
        with closing(self._connect()) as con:
            con.execute(
                """
                CREATE TABLE IF NOT EXISTS provider_spend (
                    id INTEGER PRIMARY KEY,
                    provider TEXT NOT NULL,
                    study TEXT NOT NULL,
                    model TEXT NOT NULL,
                    request_hash TEXT NOT NULL,
                    reservation INTEGER NOT NULL,
                    charge INTEGER,
                    response_id TEXT
                )
                """
            )

    def reserve(
        self,
        provider: str,
        study: str,
        model: str,
        request_hash: str,
        reservation_nano: int,
        study_provider_cap_usd: Decimal,
    ) -> int:
        prov_cap_nano = _to_nanodollars(self.caps[provider])
        study_cap_nano = _to_nanodollars(study_provider_cap_usd)
        with self._lock:
            with closing(self._connect()) as con:
                con.execute("BEGIN IMMEDIATE")
                try:
                    p_used = con.execute(
                        "SELECT COALESCE(SUM(CASE WHEN charge IS NULL THEN reservation ELSE charge END), 0) "
                        "FROM provider_spend WHERE provider=?",
                        (provider,),
                    ).fetchone()[0]
                    s_used = con.execute(
                        "SELECT COALESCE(SUM(CASE WHEN charge IS NULL THEN reservation ELSE charge END), 0) "
                        "FROM provider_spend WHERE provider=? AND study=?",
                        (provider, study),
                    ).fetchone()[0]
                    if p_used + reservation_nano > prov_cap_nano:
                        raise BudgetExceeded(
                            f"{provider} global cap ${_from_nanodollars(prov_cap_nano)} would be exceeded "
                            f"(used=${_from_nanodollars(p_used)}, req=${_from_nanodollars(reservation_nano)})"
                        )
                    if s_used + reservation_nano > study_cap_nano:
                        raise BudgetExceeded(
                            f"{provider} study cap ${_from_nanodollars(study_cap_nano)} would be exceeded "
                            f"(used=${_from_nanodollars(s_used)}, req=${_from_nanodollars(reservation_nano)})"
                        )
                    cur = con.execute(
                        "INSERT INTO provider_spend (provider, study, model, request_hash, reservation, charge, response_id) "
                        "VALUES (?, ?, ?, ?, ?, NULL, NULL)",
                        (provider, study, model, request_hash, reservation_nano),
                    )
                    tid = int(cur.lastrowid)
                    con.execute("COMMIT")
                    return tid
                except Exception:
                    con.execute("ROLLBACK")
                    raise

    def settle(self, ticket: int, charge_nano: int, response_id: Optional[str]) -> None:
        with self._lock:
            with closing(self._connect()) as con:
                con.execute("BEGIN IMMEDIATE")
                con.execute(
                    "UPDATE provider_spend SET charge=?, response_id=? WHERE id=?",
                    (charge_nano, response_id, ticket),
                )
                con.execute("COMMIT")

    def summary(self, study: Optional[str] = None) -> Dict[str, Any]:
        with closing(self._connect()) as con:
            where = "WHERE study=?" if study else ""
            params = (study,) if study else ()
            rows = con.execute(
                f"SELECT provider, study, COUNT(*), "
                f"COALESCE(SUM(CASE WHEN charge IS NOT NULL THEN charge ELSE 0 END), 0), "
                f"COALESCE(SUM(CASE WHEN charge IS NULL THEN reservation ELSE 0 END), 0) "
                f"FROM provider_spend {where} GROUP BY provider, study ORDER BY provider, study",
                params,
            ).fetchall()
        out: Dict[str, Any] = {}
        for prov, st, cnt, chg, held in rows:
            p = out.setdefault(prov, {"cap_usd": str(self.caps.get(prov, "0")), "charged_nano": 0, "held_nano": 0, "attempts": 0, "studies": {}})
            p["charged_nano"] += chg
            p["held_nano"] += held
            p["attempts"] += cnt
            p["studies"][st] = {"attempts": cnt, "charged_usd": _from_nanodollars(chg), "held_usd": _from_nanodollars(held)}
        for prov, p in out.items():
            p["charged_usd"] = _from_nanodollars(p.pop("charged_nano"))
            p["held_usd"] = _from_nanodollars(p.pop("held_nano"))
        return out


@dataclasses.dataclass(frozen=True)
class ProviderTask:
    key: str
    provider: str  # "anthropic" or "openrouter"
    body: Dict[str, Any]


def _http_call(provider: str, body: Dict[str, Any], api_key: str, timeout: int = 90) -> Dict[str, Any]:
    if provider == "anthropic":
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        }
    elif provider == "openrouter":
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://github.com/XGenic/goodman-grue-entrenchment",
            "X-Title": "goodman-grue-entrenchment",
        }
    else:
        raise ValueError(f"Unknown provider: {provider}")

    payload = json.dumps(body).encode("utf-8")
    retryable = {408, 429, 500, 502, 503, 504, 529}
    last_err: Optional[Exception] = None
    for attempt in range(6):
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8")
                data = json.loads(raw)
                # OpenRouter occasionally returns 200 with an embedded error object
                if provider == "openrouter" and "error" in data and "choices" not in data:
                    code = int((data["error"] or {}).get("code", 500) or 500)
                    msg = str(data["error"])[:300]
                    if code in retryable and attempt < 5:
                        time.sleep(min(2.0 ** attempt + random.uniform(0, 1.0), 25.0))
                        continue
                    raise RuntimeError(f"OpenRouter API error {code}: {msg}")
                return data
        except urllib.error.HTTPError as e:
            err_body = ""
            try:
                err_body = e.read().decode("utf-8", errors="replace")[:400]
            except Exception:
                pass
            last_err = RuntimeError(f"HTTP {e.code}: {err_body}")
            if e.code in retryable and attempt < 5:
                time.sleep(min(2.0 ** attempt + random.uniform(0, 1.0), 30.0))
                continue
            raise last_err
        except Exception as e:
            last_err = e
            if attempt < 5:
                time.sleep(min(1.5 * (attempt + 1) + random.uniform(0, 0.8), 20.0))
                continue
            raise
    raise last_err or RuntimeError("Unknown HTTP error")


class MultiProviderRunner:
    def __init__(
        self,
        study: str,
        raw_db_path: Path,
        study_caps_usd: Dict[str, float],
        manifest: Dict[str, Any],
        ledger: Optional[ProviderLedger] = None,
        call_fn: Optional[Callable[[str, Dict[str, Any], str], Dict[str, Any]]] = None,
    ):
        self.study = study
        self.raw_db_path = Path(raw_db_path)
        self.study_caps = {k: Decimal(str(v)) for k, v in study_caps_usd.items()}
        self.manifest = manifest
        self.ledger = ledger or ProviderLedger()
        self.call_fn = call_fn or _http_call
        self._db_lock = threading.Lock()
        self._keys: Dict[str, str] = {}

    def _connect_raw(self, readonly: bool = False) -> sqlite3.Connection:
        if readonly:
            return sqlite3.connect(self.raw_db_path.resolve().as_uri() + "?mode=ro", uri=True, timeout=60)
        self.raw_db_path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(str(self.raw_db_path), timeout=60, isolation_level=None)
        con.execute("PRAGMA journal_mode=WAL")
        return con

    def _init_raw(self) -> None:
        with closing(self._connect_raw(readonly=False)) as con:
            con.execute(
                "CREATE TABLE IF NOT EXISTS design (id INTEGER PRIMARY KEY, manifest BLOB NOT NULL)"
            )
            con.execute(
                """
                CREATE TABLE IF NOT EXISTS attempts (
                    key TEXT NOT NULL,
                    attempt INTEGER NOT NULL,
                    wave TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    ticket INTEGER NOT NULL UNIQUE,
                    state TEXT NOT NULL,
                    digest TEXT NOT NULL,
                    request BLOB NOT NULL,
                    response BLOB,
                    error TEXT,
                    PRIMARY KEY (key, attempt)
                )
                """
            )
            row = con.execute("SELECT manifest FROM design WHERE id=1").fetchone()
            blob = zlib.compress(json.dumps(self.manifest, sort_keys=True).encode("utf-8"))
            if row is None:
                con.execute("INSERT INTO design (id, manifest) VALUES (1, ?)", (blob,))
            else:
                saved = json.loads(zlib.decompress(row[0]).decode("utf-8"))
                if sha256_json(saved) != sha256_json(self.manifest):
                    raise RuntimeError("Manifest mismatch against existing raw DB!")

    def _get_key(self, provider: str) -> str:
        if provider not in self._keys:
            var = "ANTHROPIC_API_KEY" if provider == "anthropic" else "OPENROUTER_API_KEY"
            self._keys[provider] = load_env_key(var)
        return self._keys[provider]

    def load_wave(self, wave: str, tasks: Iterable[ProviderTask]) -> Dict[str, Dict[str, Any]]:
        out: Dict[str, Dict[str, Any]] = {}
        with closing(self._connect_raw(readonly=True)) as con:
            for t in tasks:
                digest = sha256_json({"provider": t.provider, "body": t.body})
                row = con.execute(
                    "SELECT state, provider, digest, response, error FROM attempts "
                    "WHERE key=? ORDER BY attempt DESC LIMIT 1",
                    (t.key,),
                ).fetchone()
                if row is None:
                    raise RuntimeError(f"Missing raw record for key {t.key} in wave {wave}")
                state, prov, d_saved, resp_b, err = row
                if d_saved != digest:
                    raise RuntimeError(f"Request digest mismatch for key {t.key}")
                resp = json.loads(zlib.decompress(resp_b).decode("utf-8")) if resp_b else None
                out[t.key] = {
                    "state": state,
                    "provider": prov,
                    "text": extract_text(prov, resp) if (state == "returned" and resp) else "",
                    "response": resp,
                    "error": err,
                }
        return out

    def run_wave(self, wave: str, tasks: List[ProviderTask], live: bool, workers: int = 10) -> Dict[str, Dict[str, Any]]:
        if not live:
            return self.load_wave(wave, tasks)
        self._init_raw()

        # Check which tasks are already completed in raw DB
        pending: List[ProviderTask] = []
        with closing(self._connect_raw(readonly=False)) as con:
            for t in tasks:
                digest = sha256_json({"provider": t.provider, "body": t.body})
                row = con.execute(
                    "SELECT state, digest FROM attempts WHERE key=? ORDER BY attempt DESC LIMIT 1",
                    (t.key,),
                ).fetchone()
                if row is not None and row[0] == "returned":
                    if row[1] != digest:
                        raise RuntimeError(f"Cached request digest mismatch for {t.key}")
                    continue
                pending.append(t)

        if pending:
            # Pre-load API keys on main thread
            for p in {t.provider for t in pending}:
                self._get_key(p)

            def _exec_one(t: ProviderTask) -> None:
                digest = sha256_json({"provider": t.provider, "body": t.body})
                res_nano = estimate_reservation_nano(t.provider, t.body)
                model = str(t.body["model"])
                cap = self.study_caps[t.provider]
                ticket = self.ledger.reserve(t.provider, self.study, model, digest, res_nano, cap)
                req_blob = zlib.compress(json.dumps(t.body).encode("utf-8"))

                with self._db_lock:
                    with closing(self._connect_raw(readonly=False)) as con:
                        prev = con.execute("SELECT COALESCE(MAX(attempt), 0) FROM attempts WHERE key=?", (t.key,)).fetchone()[0]
                        attempt_no = int(prev) + 1
                        con.execute(
                            "INSERT INTO attempts (key, attempt, wave, provider, ticket, state, digest, request, response, error) "
                            "VALUES (?, ?, ?, ?, ?, 'pending', ?, ?, NULL, NULL)",
                            (t.key, attempt_no, wave, t.provider, ticket, digest, req_blob),
                        )

                try:
                    resp = self.call_fn(t.provider, t.body, self._get_key(t.provider))
                    chg_nano = compute_charge_nano(t.provider, model, resp)
                    resp_id = str(resp.get("id", "")) or None
                    resp_blob = zlib.compress(json.dumps(resp).encode("utf-8"))
                    self.ledger.settle(ticket, chg_nano, resp_id)
                    with self._db_lock:
                        with closing(self._connect_raw(readonly=False)) as con:
                            con.execute(
                                "UPDATE attempts SET state='returned', response=? WHERE key=? AND attempt=?",
                                (resp_blob, t.key, attempt_no),
                            )
                except Exception as e:
                    self.ledger.settle(ticket, 0, None)
                    with self._db_lock:
                        with closing(self._connect_raw(readonly=False)) as con:
                            con.execute(
                                "UPDATE attempts SET state='error', error=? WHERE key=? AND attempt=?",
                                (str(e)[:500], t.key, attempt_no),
                            )

            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
                futs = [ex.submit(_exec_one, t) for t in pending]
                for f in concurrent.futures.as_completed(futs):
                    f.result()

        return self.load_wave(wave, tasks)

    def study_spend(self) -> Dict[str, Any]:
        return self.ledger.summary(study=self.study)


if __name__ == "__main__":
    print(json.dumps(ProviderLedger().summary(), indent=2))
