from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .database import connect, initialize
from .models import Application, VALID_STATUSES


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def add_application(application: Application, db_path: Path | None = None) -> int:
    application.validate()
    initialize(db_path)
    timestamp = now_iso()
    with connect(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO applications
                (empresa, cargo, cidade, modalidade, link, status, observacoes, criada_em, atualizada_em)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                application.empresa.strip(),
                application.cargo.strip(),
                application.cidade.strip(),
                application.modalidade.strip(),
                application.link.strip(),
                application.status,
                application.observacoes.strip(),
                timestamp,
                timestamp,
            ),
        )
        return int(cursor.lastrowid)


def list_applications(
    db_path: Path | None = None,
    status: str | None = None,
    search: str | None = None,
) -> list[dict]:
    initialize(db_path)
    clauses: list[str] = []
    params: list[str] = []

    if status:
        if status not in VALID_STATUSES:
            raise ValueError("Status inválido.")
        clauses.append("status = ?")
        params.append(status)

    if search:
        clauses.append("(empresa LIKE ? OR cargo LIKE ? OR cidade LIKE ?)")
        term = f"%{search.strip()}%"
        params.extend([term, term, term])

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"SELECT * FROM applications {where} ORDER BY id DESC"
    with connect(db_path) as connection:
        rows = connection.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def get_application(application_id: int, db_path: Path | None = None) -> dict | None:
    initialize(db_path)
    with connect(db_path) as connection:
        row = connection.execute(
            "SELECT * FROM applications WHERE id = ?", (application_id,)
        ).fetchone()
    return dict(row) if row else None


def update_application(
    application_id: int,
    db_path: Path | None = None,
    *,
    status: str | None = None,
    observacoes: str | None = None,
) -> bool:
    if status is not None and status not in VALID_STATUSES:
        raise ValueError("Status inválido.")

    fields: list[str] = []
    params: list[str | int] = []
    if status is not None:
        fields.append("status = ?")
        params.append(status)
    if observacoes is not None:
        fields.append("observacoes = ?")
        params.append(observacoes.strip())
    if not fields:
        raise ValueError("Informe ao menos um campo para atualizar.")

    fields.append("atualizada_em = ?")
    params.append(now_iso())
    params.append(application_id)

    initialize(db_path)
    with connect(db_path) as connection:
        cursor = connection.execute(
            f"UPDATE applications SET {', '.join(fields)} WHERE id = ?", params
        )
    return cursor.rowcount > 0


def delete_application(application_id: int, db_path: Path | None = None) -> bool:
    initialize(db_path)
    with connect(db_path) as connection:
        cursor = connection.execute(
            "DELETE FROM applications WHERE id = ?", (application_id,)
        )
    return cursor.rowcount > 0


def statistics(db_path: Path | None = None) -> dict[str, int]:
    initialize(db_path)
    result = {status: 0 for status in VALID_STATUSES}
    with connect(db_path) as connection:
        rows = connection.execute(
            "SELECT status, COUNT(*) AS total FROM applications GROUP BY status"
        ).fetchall()
    for row in rows:
        result[row["status"]] = row["total"]
    result["total"] = sum(result.values())
    return result


def export_csv(output: Path, db_path: Path | None = None) -> int:
    rows = list_applications(db_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "id", "empresa", "cargo", "cidade", "modalidade", "link",
        "status", "observacoes", "criada_em", "atualizada_em"
    ]
    with output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def add_demo_data(db_path: Path | None = None) -> list[int]:
    samples: Iterable[Application] = (
        Application("Tech Passo Fundo", "Estágio em Desenvolvimento", "Passo Fundo", "Presencial", status="aplicada"),
        Application("Empresa Remota", "Estágio em QA", "Remoto", "Remoto", status="entrevista"),
        Application("Provedor Exemplo", "Suporte N1", "Passo Fundo", "Presencial", status="encontrada"),
    )
    return [add_application(item, db_path) for item in samples]
