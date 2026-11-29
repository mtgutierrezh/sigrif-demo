"""Prueba de carga sostenida contra el endpoint público de estado de SIGRIF.

Ejecuta etapas de concurrencia 1, 5, 10 y 20 durante 45 segundos cada una, con
pausa entre etapas. Calcula percentiles solo sobre respuestas 200 y reporta los
429 de Nginx como protección de tasa funcionando. Opcionalmente lanza un
muestreo remoto de CPU/RAM por AWS SSM antes de la prueba y lo recupera al
final.

Uso:
    uv run python scripts/load_test.py
    uv run python scripts/load_test.py --ssm-instance i-03b99e09039f981c3

No modifica datos: solo consulta GET /api/v1/status.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import statistics
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

DEFAULT_BASE_URL = os.getenv("SIGRIF_BASE_URL", "https://sigrif-valparaiso.duckdns.org")
DEFAULT_OUT = Path("docs/evidencias/pruebas/performance")
PATH = "/api/v1/status"
STAGES = (1, 5, 10, 20)
STAGE_SECONDS = 45
PAUSE_SECONDS = 12


def _percentile(values: list[float], fraction: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(len(ordered) * fraction) - 1))
    return round(ordered[index], 2)


def _worker(
    base_url: str,
    stage: int,
    deadline: float,
    records: list[dict[str, Any]],
    lock: threading.Lock,
) -> None:
    with httpx.Client(base_url=base_url, timeout=15.0, follow_redirects=False) as client:
        while time.monotonic() < deadline:
            started_at = datetime.now(UTC).isoformat()
            started = time.perf_counter()
            status = 0
            error = ""
            body_bytes = 0
            try:
                response = client.get(PATH)
                status = response.status_code
                body_bytes = len(response.content)
            except Exception as exc:
                error = f"{type(exc).__name__}: {exc}"[:200]
            latency_ms = round((time.perf_counter() - started) * 1000, 2)
            with lock:
                records.append(
                    {
                        "stage": stage,
                        "started_at": started_at,
                        "latency_ms": latency_ms,
                        "status": status,
                        "bytes": body_bytes,
                        "error": error,
                    }
                )


def _summarize(
    records: list[dict[str, Any]],
    stage: int | None,
    seconds: float,
) -> dict[str, Any]:
    subset = [record for record in records if stage is None or record["stage"] == stage]
    success = [record for record in subset if record["status"] == 200]
    latencies = [float(record["latency_ms"]) for record in success]
    statuses: dict[str, int] = {}
    for record in subset:
        key = str(record["status"]) if record["status"] else "error"
        statuses[key] = statuses.get(key, 0) + 1
    return {
        "concurrency": stage,
        "duration_seconds": round(seconds, 2),
        "requests": len(subset),
        "status_counts": statuses,
        "success_200": len(success),
        "rate_limited_429": statuses.get("429", 0),
        "errors": statuses.get("error", 0),
        "throughput_rps": round(len(subset) / seconds, 3),
        "success_throughput_rps": round(len(success) / seconds, 3),
        "latency_200_ms": {
            "count": len(latencies),
            "min": round(min(latencies), 2) if latencies else None,
            "mean": round(statistics.fmean(latencies), 2) if latencies else None,
            "p50": _percentile(latencies, 0.50),
            "p95": _percentile(latencies, 0.95),
            "p99": _percentile(latencies, 0.99),
            "max": round(max(latencies), 2) if latencies else None,
        },
    }


class PrometheusSampler(threading.Thread):
    def __init__(self, base_url: str, user: str, password: str, interval: float = 5.0) -> None:
        super().__init__(daemon=True)
        self.base_url = base_url.rstrip("/")
        self.user = user
        self.password = password
        self.interval = interval
        self.stop_event = threading.Event()
        self.samples: list[dict[str, Any]] = []
        self.error = ""

    def _query(self, client: httpx.Client, query: str) -> float | None:
        response = client.get(
            f"{self.base_url}/grafana/api/datasources/proxy/1/api/v1/query",
            params={"query": query},
        )
        response.raise_for_status()
        payload = response.json()
        results = payload.get("data", {}).get("result", [])
        if not results:
            return None
        return round(float(results[0]["value"][1]), 2)

    def run(self) -> None:
        cpu_query = (
            '100 - (avg by(instance) '
            '(rate(node_cpu_seconds_total{mode="idle"}[1m])) * 100)'
        )
        memory_query = (
            "100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)"
        )
        try:
            with httpx.Client(
                auth=(self.user, self.password),
                timeout=10.0,
            ) as client:
                while not self.stop_event.is_set():
                    timestamp = datetime.now(UTC).isoformat()
                    try:
                        cpu = self._query(client, cpu_query)
                        memory = self._query(client, memory_query)
                        self.samples.append(
                            {"timestamp": timestamp, "cpu_percent": cpu, "memory_percent": memory}
                        )
                    except Exception as exc:
                        self.error = f"{type(exc).__name__}: {exc}"[:300]
                    self.stop_event.wait(self.interval)
        except Exception as exc:
            self.error = f"{type(exc).__name__}: {exc}"[:300]

    def stop(self) -> None:
        self.stop_event.set()
        self.join(timeout=15)

    def summary(self) -> dict[str, Any]:
        cpus = [item["cpu_percent"] for item in self.samples if item["cpu_percent"] is not None]
        memories = [
            item["memory_percent"] for item in self.samples if item["memory_percent"] is not None
        ]
        return {
            "available": bool(self.samples),
            "samples": self.samples,
            "cpu_max_percent": max(cpus) if cpus else None,
            "cpu_mean_percent": round(statistics.fmean(cpus), 2) if cpus else None,
            "memory_max_percent": max(memories) if memories else None,
            "memory_mean_percent": round(statistics.fmean(memories), 2) if memories else None,
            "over_80_percent": bool(cpus and max(cpus) > 80),
            "error": self.error,
        }


def _ssm_command(instance: str, region: str, loops: int) -> str:
    return (
        "set -u; "
        f"for i in $(seq 1 {loops}); do "
        'echo "=== $(date -u +%Y-%m-%dT%H:%M:%SZ)"; '
        "top -bn1 | head -5; "
        "free -m | head -3; "
        "docker stats --no-stream --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}}' 2>/dev/null || true; "
        "sleep 5; "
        "done"
    )


def _start_ssm_sampler(instance: str, region: str, seconds: int) -> dict[str, Any]:
    loops = max(1, seconds // 5)
    try:
        result = subprocess.run(
            [
                "aws",
                "ssm",
                "send-command",
                "--document-name",
                "AWS-RunShellScript",
                "--instance-ids",
                instance,
                "--region",
                region,
                "--parameters",
                json.dumps({"commands": [_ssm_command(instance, region, loops)]}),
                "--query",
                "Command.CommandId",
                "--output",
                "text",
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except Exception as exc:
        return {"available": False, "error": f"{type(exc).__name__}: {exc}"}
    command_id = result.stdout.strip()
    if result.returncode != 0 or not command_id:
        return {
            "available": False,
            "error": (result.stderr or result.stdout).strip()[:500],
        }
    return {"available": True, "command_id": command_id, "instance": instance, "region": region}


def _collect_ssm_sampler(handle: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    if not handle.get("available"):
        return handle
    command_id = str(handle["command_id"])
    instance = str(handle["instance"])
    region = str(handle["region"])
    deadline = time.monotonic() + 180
    last: dict[str, Any] = {}
    while time.monotonic() < deadline:
        result = subprocess.run(
            [
                "aws",
                "ssm",
                "get-command-invocation",
                "--command-id",
                command_id,
                "--instance-id",
                instance,
                "--region",
                region,
                "--output",
                "json",
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        if result.returncode == 0:
            last = json.loads(result.stdout)
            if last.get("Status") in {"Success", "Failed", "Cancelled", "TimedOut"}:
                break
        time.sleep(5)
    output = str(last.get("StandardOutputContent", ""))
    target = out_dir / "ssm_cpu_ram.txt"
    target.write_text(output, encoding="utf-8")
    cpu_samples: list[float] = []
    memory_samples: list[float] = []
    for line in output.splitlines():
        stripped = line.strip()
        if stripped.startswith("%Cpu(s)") or "Cpu(s)" in stripped[:20]:
            parts = stripped.replace(",", ".").split()
            for part in parts:
                if part.endswith("id") and part[:-2].replace(".", "", 1).isdigit():
                    cpu_samples.append(round(100.0 - float(part[:-2]), 2))
        if "Mem:" in stripped or "Mem:" in line:
            pieces = stripped.split()
            numbers = [piece for piece in pieces if piece.isdigit()]
            if len(numbers) >= 3:
                total = float(numbers[0])
                used = float(numbers[1])
                if total > 0:
                    memory_samples.append(round(used / total * 100, 2))
    return {
        "available": True,
        "command_id": command_id,
        "status": last.get("Status"),
        "stdout_file": str(target),
        "cpu_samples": cpu_samples,
        "memory_samples": memory_samples,
        "cpu_max_percent": max(cpu_samples) if cpu_samples else None,
        "memory_max_percent": max(memory_samples) if memory_samples else None,
        "over_80_percent": bool(cpu_samples and max(cpu_samples) > 80),
    }


def run(
    base_url: str,
    out_dir: Path,
    stage_seconds: int,
    concurrency_stages: tuple[int, ...],
    ssm_instance: str,
    aws_region: str,
    grafana_user: str,
    grafana_password: str,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    total_seconds = len(concurrency_stages) * (stage_seconds + PAUSE_SECONDS)
    sampler: dict[str, Any] = {"available": False, "error": "no solicitado"}
    if ssm_instance:
        sampler = _start_ssm_sampler(ssm_instance, aws_region, total_seconds)
    prometheus: PrometheusSampler | None = None
    if grafana_user and grafana_password:
        prometheus = PrometheusSampler(base_url, grafana_user, grafana_password)
        prometheus.start()
    records: list[dict[str, Any]] = []
    lock = threading.Lock()
    stages: list[dict[str, Any]] = []
    aborted = False
    summary: dict[str, Any] = {
        "generated_at": datetime.now(UTC).isoformat(),
        "base_url": base_url,
        "path": PATH,
        "stage_seconds": stage_seconds,
        "pause_seconds": PAUSE_SECONDS,
        "nginx_limit": "limit_req zone=api rate=10r/s burst=20 nodelay",
        "stages": stages,
    }
    try:
        with httpx.Client(base_url=base_url, timeout=15.0) as warmup:
            for _ in range(3):
                warmup.get(PATH)
        for stage in concurrency_stages:
            print(f"etapa concurrencia={stage} durante {stage_seconds}s", flush=True)
            stage_started = time.monotonic()
            deadline = stage_started + stage_seconds
            with ThreadPoolExecutor(max_workers=stage) as pool:
                for _ in range(stage):
                    pool.submit(_worker, base_url, stage, deadline, records, lock)
            elapsed = time.monotonic() - stage_started
            stages.append(_summarize(records, stage, elapsed))
            print(json.dumps(stages[-1], ensure_ascii=False), flush=True)
            if prometheus is not None and prometheus.summary().get("over_80_percent"):
                aborted = True
                print("CPU sobre 80 %: se detiene la prueba", flush=True)
                break
            if stage != concurrency_stages[-1]:
                time.sleep(PAUSE_SECONDS)
    finally:
        if prometheus is not None:
            prometheus.stop()
        sampler = _collect_ssm_sampler(sampler, out_dir)
    prometheus_summary = prometheus.summary() if prometheus is not None else {
        "available": False,
        "error": "sin credenciales de Grafana/Prometheus",
    }
    if prometheus is not None and prometheus_summary["samples"]:
        samples_path = out_dir / "cpu_ram.csv"
        with samples_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=["timestamp", "cpu_percent", "memory_percent"],
            )
            writer.writeheader()
            writer.writerows(prometheus_summary["samples"])
        prometheus_summary["csv"] = str(samples_path)
    summary["prometheus"] = prometheus_summary
    summary["aborted_by_cpu"] = aborted
    summary["sampler"] = sampler
    total_measured = sum(float(stage["duration_seconds"]) for stage in stages)
    summary["overall"] = _summarize(records, None, total_measured)
    summary["overall"]["note"] = "agregado de todas las etapas; latencias solo de respuestas 200"
    summary["records"] = len(records)

    csv_path = out_dir / "carga_registros.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["stage", "started_at", "latency_ms", "status", "bytes", "error"],
        )
        writer.writeheader()
        writer.writerows(records)
    summary["csv"] = str(csv_path)
    summary_path = out_dir / "resumen_carga.json"
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    summary["json"] = str(summary_path)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Carga sostenida SIGRIF")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--seconds", type=int, default=STAGE_SECONDS)
    parser.add_argument("--concurrency", default="1,5,10,20")
    parser.add_argument("--ssm-instance", default=os.getenv("SIGRIF_SSM_INSTANCE", ""))
    parser.add_argument("--aws-region", default=os.getenv("AWS_REGION", "us-east-2"))
    parser.add_argument("--grafana-user", default=os.getenv("SIGRIF_GRAFANA_USER", ""))
    parser.add_argument("--grafana-password", default=os.getenv("SIGRIF_GRAFANA_PASSWORD", ""))
    args = parser.parse_args()
    stages = tuple(int(item) for item in args.concurrency.split(",") if item.strip())
    summary = run(
        args.base_url.rstrip("/"),
        Path(args.out).resolve(),
        args.seconds,
        stages,
        args.ssm_instance,
        args.aws_region,
        args.grafana_user,
        args.grafana_password,
    )
    print(
        json.dumps(
            {
                "stages": summary["stages"],
                "prometheus": {
                    key: value
                    for key, value in summary["prometheus"].items()
                    if key != "samples"
                },
                "sampler": summary["sampler"],
                "aborted_by_cpu": summary["aborted_by_cpu"],
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
