"""Simulacro de respaldo y restauración de PostGIS por AWS SSM.

Ejecuta en la instancia un `pg_dump` de la base `sigrif`, crea la base temporal
`sigrif_restore_check`, restaura el dump, compara conteos de zonas,
evaluaciones, alertas y notificaciones, mide tiempos y elimina solo la base
temporal. No modifica la base `sigrif`.

Uso:
    uv run python scripts/recovery_drill.py
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DEFAULT_INSTANCE = "i-03b99e09039f981c3"
DEFAULT_REGION = "us-east-2"
DEFAULT_OUT = Path("docs/evidencias/pruebas/recovery")

DRILL = r"""
set -eu
DB_CONTAINER=sigrif-db-1
TMP_DB=sigrif_restore_check
DUMP=/tmp/sigrif_recovery_check.dump
echo "inicio_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "contenedor=$DB_CONTAINER"
docker exec "$DB_CONTAINER" sh -c 'echo "postgres_user=$POSTGRES_USER"; echo "postgres_db=$POSTGRES_DB"'
START_DUMP=$(date +%s%3N)
docker exec "$DB_CONTAINER" sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc -f /tmp/sigrif_recovery_check.dump'
END_DUMP=$(date +%s%3N)
SIZE=$(docker exec "$DB_CONTAINER" sh -c 'stat -c %s /tmp/sigrif_recovery_check.dump')
echo "dump_ms=$((END_DUMP-START_DUMP))"
echo "dump_bytes=$SIZE"
START_RESTORE=$(date +%s%3N)
docker exec "$DB_CONTAINER" sh -c 'dropdb -U "$POSTGRES_USER" --if-exists sigrif_restore_check'
docker exec "$DB_CONTAINER" sh -c 'createdb -U "$POSTGRES_USER" sigrif_restore_check'
docker exec "$DB_CONTAINER" sh -c 'pg_restore -U "$POSTGRES_USER" -d sigrif_restore_check --no-owner --no-privileges /tmp/sigrif_recovery_check.dump'
END_RESTORE=$(date +%s%3N)
echo "restore_ms=$((END_RESTORE-START_RESTORE))"
for TABLE in zones evaluations alerts notifications readings; do
  ORIG=$(docker exec "$DB_CONTAINER" sh -c "psql -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" -tAc 'SELECT count(*) FROM $TABLE'")
  REST=$(docker exec "$DB_CONTAINER" sh -c "psql -U \"\$POSTGRES_USER\" -d sigrif_restore_check -tAc 'SELECT count(*) FROM $TABLE'")
  echo "table_$TABLE origen=$ORIG restaurado=$REST"
done
START_DROP=$(date +%s%3N)
docker exec "$DB_CONTAINER" sh -c 'dropdb -U "$POSTGRES_USER" sigrif_restore_check'
END_DROP=$(date +%s%3N)
echo "drop_temp_ms=$((END_DROP-START_DROP))"
echo "respaldo_politica:"
(crontab -l 2>/dev/null || echo "sin crontab para root")
ls -1 /etc/cron.d 2>/dev/null || true
find /opt/sigrif -maxdepth 3 -iname "*backup*" -o -iname "*respaldo*" 2>/dev/null || true
docker ps --format '{{.Names}} {{.Image}}' | sort
echo "fin_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
"""


def _aws(args: list[str], timeout: int = 60) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["aws", *args],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def run(instance: str, region: str, out_dir: Path) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    result: dict[str, Any] = {
        "generated_at": datetime.now(UTC).isoformat(),
        "instance": instance,
        "region": region,
        "executed": False,
        "command_id": None,
        "status": None,
        "stdout": "",
        "stderr": "",
        "error": None,
    }
    sent = _aws(
        [
            "ssm",
            "send-command",
            "--document-name",
            "AWS-RunShellScript",
            "--instance-ids",
            instance,
            "--region",
            region,
            "--parameters",
            json.dumps({"commands": [DRILL]}),
            "--query",
            "Command.CommandId",
            "--output",
            "text",
        ]
    )
    if sent.returncode != 0:
        result["error"] = (sent.stderr or sent.stdout).strip()
        (out_dir / "estado_ejecucion.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return result
    command_id = sent.stdout.strip()
    result["command_id"] = command_id
    deadline = time.monotonic() + 600
    last: dict[str, Any] = {}
    while time.monotonic() < deadline:
        polled = _aws(
            [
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
            ]
        )
        if polled.returncode == 0:
            last = json.loads(polled.stdout)
            if last.get("Status") in {"Success", "Failed", "Cancelled", "TimedOut"}:
                break
        time.sleep(5)
    result["status"] = last.get("Status")
    result["stdout"] = str(last.get("StandardOutputContent", ""))
    result["stderr"] = str(last.get("StandardErrorContent", ""))
    result["executed"] = result["status"] == "Success"
    result["response_code"] = last.get("ResponseCode")
    (out_dir / "salida_ssm.txt").write_text(
        result["stdout"] + "\n--- STDERR ---\n" + result["stderr"] + "\n",
        encoding="utf-8",
    )
    (out_dir / "estado_ejecucion.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulacro de recuperación SIGRIF")
    parser.add_argument("--instance", default=DEFAULT_INSTANCE)
    parser.add_argument("--region", default=DEFAULT_REGION)
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()
    result = run(args.instance, args.region, Path(args.out).resolve())
    print(
        json.dumps(
            {
                "executed": result["executed"],
                "status": result["status"],
                "error": result["error"],
            },
            ensure_ascii=False,
        )
    )
    return 0 if result["executed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
