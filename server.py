#!/usr/bin/env python3
"""Local dashboard & realtime API proxy server (stdlib-only, binds 127.0.0.1).

Endpoints:
  GET /                       -> serves index.html
  GET /api/health             -> status & configured API providers (boolean only)
  GET /api/benchmarks         -> data/public_benchmarks.json
  GET /api/live-cocoa         -> LIVE Yahoo Finance CC=F + USDIDR=X (5m cache, snapshot fallback)
  GET /api/shopee-live?q=...  -> optional Apify/RapidAPI connector (requires env vars; never bypasses anti-bot)

Usage:
  python3 server.py --port 8765
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
SNAPSHOT_PATH = DATA_DIR / "live_cocoa_snapshot.json"
BENCHMARK_PATH = DATA_DIR / "public_benchmarks.json"
INDEX_PATH = ROOT / "index.html"

COCOA_CACHE_TTL_SEC = 300
_cache_lock = threading.Lock()
_cocoa_cache: dict[str, Any] = {"expires_at": 0.0, "payload": None}

ALLOWED_RAPIDAPI_HOST_RE = re.compile(r"^[a-z0-9-]+\.p\.rapidapi\.com$")
ALLOWED_ACTOR_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+~[A-Za-z0-9_.-]+$|^[A-Za-z0-9]{10,32}$")


def _http_get_json(url: str, headers: dict[str, str] | None = None, timeout: int = 12) -> Any:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; CocoaDashboard/1.0)", **(headers or {})},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_yf_series(symbol: str, range_str: str = "3y", interval: str = "1mo") -> dict[str, Any]:
    encoded = urllib.parse.quote(symbol, safe="")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded}?range={range_str}&interval={interval}"
    payload = _http_get_json(url, timeout=10)
    res = payload["chart"]["result"][0]
    meta = res["meta"]
    ts_list = res.get("timestamp", [])
    closes = res["indicators"]["quote"][0].get("close", [])
    series: list[dict[str, Any]] = []
    seen: set[str] = set()
    for ts, close in zip(ts_list, closes):
        if close is None:
            continue
        when = dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc)
        ym = when.strftime("%Y-%m")
        item = {"month": ym, "close": round(float(close), 2), "date": when.strftime("%Y-%m-%d")}
        if ym in seen:
            series[-1] = item
        else:
            seen.add(ym)
            series.append(item)
    mkt_price = meta.get("regularMarketPrice")
    mkt_time = meta.get("regularMarketTime")
    return {
        "regularMarketPrice": round(float(mkt_price), 2) if mkt_price is not None else None,
        "regularMarketTime": dt.datetime.fromtimestamp(mkt_time, tz=dt.timezone.utc).isoformat() if mkt_time else None,
        "series": series,
    }


def get_live_cocoa(force_refresh: bool = False) -> tuple[dict[str, Any], int]:
    now = time.monotonic()
    with _cache_lock:
        if not force_refresh and _cocoa_cache["payload"] and now < _cocoa_cache["expires_at"]:
            return {**_cocoa_cache["payload"], "cached": True}, 200

    try:
        cocoa = _fetch_yf_series("CC=F")
        fx = _fetch_yf_series("USDIDR=X")
        fx_series = sorted(fx["series"], key=lambda x: x["month"])
        latest_fx = fx["regularMarketPrice"] or (fx_series[-1]["close"] if fx_series else 16000.0)
        latest_usd = cocoa["regularMarketPrice"] or (cocoa["series"][-1]["close"] if cocoa["series"] else None)

        def _fx_for_month(ym: str) -> float:
            chosen = None
            for entry in fx_series:
                if entry["month"] <= ym:
                    chosen = entry["close"]
                else:
                    break
            return chosen if chosen is not None else (fx_series[0]["close"] if fx_series else latest_fx)

        combined = []
        for pt in cocoa["series"]:
            rate = _fx_for_month(pt["month"])
            combined.append({
                "month": pt["month"],
                "date": pt["date"],
                "usd_per_mt": pt["close"],
                "usdidr": round(rate, 2),
                "idr_per_kg": round((pt["close"] * rate) / 1000.0),
            })
        payload = {
            "mode": "live",
            "cached": False,
            "source": "Yahoo Finance Chart API (CC=F ICE Cocoa Futures + USDIDR=X)",
            "fetched_at_utc": dt.datetime.now(tz=dt.timezone.utc).isoformat(),
            "latest": {
                "usd_per_mt": latest_usd,
                "usdidr": latest_fx,
                "idr_per_kg": round((latest_usd * latest_fx) / 1000.0) if latest_usd is not None else None,
                "market_time_utc": cocoa["regularMarketTime"],
            },
            "monthly_series": combined,
        }
        with _cache_lock:
            _cocoa_cache["payload"] = payload
            _cocoa_cache["expires_at"] = now + COCOA_CACHE_TTL_SEC
        return payload, 200
    except Exception:
        if SNAPSHOT_PATH.is_file():
            snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
            snap["mode"] = "snapshot_fallback"
            snap["cached"] = True
            return snap, 200
        return {"error": "Gagal mengambil data Cocoa Futures live dan snapshot tidak tersedia."}, 502


def fetch_shopee_third_party(query: str, limit: int) -> tuple[dict[str, Any], int]:
    """Optional sanctioned connector using user-provided Apify or RapidAPI env credentials."""
    apify_token = os.environ.get("APIFY_TOKEN", "").strip()
    apify_actor = os.environ.get("APIFY_SHOPEE_ACTOR_ID", "").strip()
    if apify_token and apify_actor:
        if not ALLOWED_ACTOR_ID_RE.fullmatch(apify_actor):
            return {"error": "Format APIFY_SHOPEE_ACTOR_ID tidak valid."}, 400
        url = (
            f"https://api.apify.com/v2/acts/{urllib.parse.quote(apify_actor, safe='~_.-')}"
            f"/run-sync-get-dataset-items?timeout=45"
        )
        body = json.dumps({"keyword": query, "country": "id", "maxItems": limit}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {apify_token}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=50) as resp:
                items = json.loads(resp.read().decode("utf-8"))
            return {"provider": "apify", "query": query, "items": items if isinstance(items, list) else []}, 200
        except urllib.error.HTTPError as exc:
            return {"error": f"Apify mengembalikan HTTP {exc.code}."}, 502
        except Exception:
            return {"error": "Koneksi ke Apify gagal atau timeout."}, 502

    rapid_key = os.environ.get("RAPIDAPI_KEY", "").strip()
    rapid_host = os.environ.get("RAPIDAPI_SHOPEE_HOST", "").strip().lower()
    rapid_path = os.environ.get("RAPIDAPI_SHOPEE_PATH", "/search").strip()
    if rapid_key and rapid_host:
        if not ALLOWED_RAPIDAPI_HOST_RE.fullmatch(rapid_host) or not rapid_path.startswith("/"):
            return {"error": "RAPIDAPI_SHOPEE_HOST harus domain *.p.rapidapi.com dan path diawali '/'."}, 400
        params = urllib.parse.urlencode({"keyword": query, "country": "id", "limit": str(limit)})
        url = f"https://{rapid_host}{rapid_path}?{params}"
        try:
            payload = _http_get_json(
                url,
                headers={"X-RapidAPI-Key": rapid_key, "X-RapidAPI-Host": rapid_host},
                timeout=20,
            )
            return {"provider": "rapidapi", "query": query, "data": payload}, 200
        except urllib.error.HTTPError as exc:
            return {"error": f"RapidAPI mengembalikan HTTP {exc.code}."}, 502
        except Exception:
            return {"error": "Koneksi ke RapidAPI gagal atau timeout."}, 502

    return {
        "configured": False,
        "error": "API Shopee pihak ketiga belum dikonfigurasi.",
        "setup_hint": {
            "apify": ["APIFY_TOKEN", "APIFY_SHOPEE_ACTOR_ID"],
            "rapidapi": ["RAPIDAPI_KEY", "RAPIDAPI_SHOPEE_HOST", "RAPIDAPI_SHOPEE_PATH"],
            "note": "Shopee Open Platform resmi hanya membuka data toko milik sendiri. Untuk listing publik gunakan API berlisensi atau export CSV ke Tab Import.",
        },
    }, 501


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _send_html(self, path: Path) -> None:
        if not path.is_file():
            self._send_json({"error": "index.html tidak ditemukan."}, 404)
            return
        raw = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        route = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if route in {"/", "/index.html"}:
            self._send_html(INDEX_PATH)
            return
        if route == "/api/health":
            self._send_json({
                "ok": True,
                "live_cocoa_api": "Yahoo Finance Chart API (CC=F, USDIDR=X)",
                "apify_configured": bool(os.environ.get("APIFY_TOKEN") and os.environ.get("APIFY_SHOPEE_ACTOR_ID")),
                "rapidapi_configured": bool(os.environ.get("RAPIDAPI_KEY") and os.environ.get("RAPIDAPI_SHOPEE_HOST")),
            })
            return
        if route == "/api/benchmarks":
            if not BENCHMARK_PATH.is_file():
                self._send_json({"error": "Benchmark JSON tidak ditemukan."}, 404)
                return
            self._send_json(json.loads(BENCHMARK_PATH.read_text(encoding="utf-8")))
            return
        if route == "/api/live-cocoa":
            force = qs.get("refresh", ["0"])[0] == "1"
            payload, status = get_live_cocoa(force_refresh=force)
            self._send_json(payload, status)
            return
        if route == "/api/shopee-live":
            query = (qs.get("q", [""])[0]).strip()
            if not query or len(query) > 80:
                self._send_json({"error": "Parameter 'q' wajib diisi (1-80 karakter)."}, 400)
                return
            try:
                limit = max(1, min(50, int(qs.get("limit", ["20"])[0])))
            except ValueError:
                self._send_json({"error": "Parameter 'limit' harus berupa angka 1-50."}, 400)
                return
            payload, status = fetch_shopee_third_party(query, limit)
            self._send_json(payload, status)
            return

        self._send_json({"error": "Endpoint tidak ditemukan."}, 404)

    def log_message(self, fmt: str, *args: Any) -> None:
        return  # Keep terminal clean


def main() -> int:
    parser = argparse.ArgumentParser(description="Server lokal dashboard Coklat Instan vs Coklat Bubuk.")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Dashboard aktif di http://127.0.0.1:{args.port} (tekan Ctrl+C untuk berhenti)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
