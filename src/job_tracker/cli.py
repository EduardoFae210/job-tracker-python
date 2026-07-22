from __future__ import annotations

import argparse
from pathlib import Path

from .database import default_database_path, initialize
from .models import Application, VALID_STATUSES
from .services import (
    add_application,
    add_demo_data,
    delete_application,
    export_csv,
    list_applications,
    statistics,
    update_application,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jobtracker",
        description="Gerencie candidaturas de emprego usando Python e SQLite.",
    )
    parser.add_argument("--db", type=Path, help="Caminho alternativo para o banco SQLite.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init", help="Cria o banco de dados.")
    subparsers.add_parser("demo", help="Insere registros de demonstração.")

    add = subparsers.add_parser("add", help="Adiciona uma candidatura.")
    add.add_argument("--empresa", required=True)
    add.add_argument("--cargo", required=True)
    add.add_argument("--cidade", default="")
    add.add_argument("--modalidade", default="")
    add.add_argument("--link", default="")
    add.add_argument("--status", choices=VALID_STATUSES, default="encontrada")
    add.add_argument("--observacoes", default="")

    listing = subparsers.add_parser("list", help="Lista candidaturas.")
    listing.add_argument("--status", choices=VALID_STATUSES)
    listing.add_argument("--buscar", help="Busca por empresa, cargo ou cidade.")

    update = subparsers.add_parser("update", help="Atualiza uma candidatura.")
    update.add_argument("id", type=int)
    update.add_argument("--status", choices=VALID_STATUSES)
    update.add_argument("--observacoes")

    remove = subparsers.add_parser("delete", help="Exclui uma candidatura.")
    remove.add_argument("id", type=int)

    subparsers.add_parser("stats", help="Exibe estatísticas por status.")

    export = subparsers.add_parser("export", help="Exporta os registros em CSV.")
    export.add_argument("--arquivo", type=Path, default=Path("candidaturas.csv"))
    return parser


def print_table(rows: list[dict]) -> None:
    if not rows:
        print("Nenhuma candidatura encontrada.")
        return

    headers = ("ID", "Empresa", "Cargo", "Cidade", "Modalidade", "Status")
    data = [
        (
            str(row["id"]), row["empresa"], row["cargo"], row["cidade"],
            row["modalidade"], row["status"]
        )
        for row in rows
    ]
    widths = [len(header) for header in headers]
    for row in data:
        for index, value in enumerate(row):
            widths[index] = min(max(widths[index], len(value)), 34)

    def format_row(row: tuple[str, ...]) -> str:
        cells = []
        for index, value in enumerate(row):
            shortened = value if len(value) <= widths[index] else value[: widths[index] - 1] + "…"
            cells.append(shortened.ljust(widths[index]))
        return " | ".join(cells)

    print(format_row(headers))
    print("-+-".join("-" * width for width in widths))
    for row in data:
        print(format_row(row))


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    db_path = args.db

    try:
        if args.command == "init":
            path = initialize(db_path)
            print(f"Banco criado em: {path}")

        elif args.command == "demo":
            ids = add_demo_data(db_path)
            print(f"{len(ids)} registros de demonstração adicionados.")

        elif args.command == "add":
            application = Application(
                empresa=args.empresa,
                cargo=args.cargo,
                cidade=args.cidade,
                modalidade=args.modalidade,
                link=args.link,
                status=args.status,
                observacoes=args.observacoes,
            )
            application_id = add_application(application, db_path)
            print(f"Candidatura adicionada com ID {application_id}.")

        elif args.command == "list":
            rows = list_applications(db_path, status=args.status, search=args.buscar)
            print_table(rows)

        elif args.command == "update":
            changed = update_application(
                args.id, db_path, status=args.status, observacoes=args.observacoes
            )
            print("Candidatura atualizada." if changed else "ID não encontrado.")

        elif args.command == "delete":
            removed = delete_application(args.id, db_path)
            print("Candidatura excluída." if removed else "ID não encontrado.")

        elif args.command == "stats":
            values = statistics(db_path)
            print(f"Total: {values['total']}")
            for status in VALID_STATUSES:
                print(f"- {status}: {values[status]}")

        elif args.command == "export":
            total = export_csv(args.arquivo, db_path)
            print(f"{total} registros exportados para {args.arquivo.resolve()}.")

    except (ValueError, OSError) as error:
        parser.exit(2, f"Erro: {error}\n")
