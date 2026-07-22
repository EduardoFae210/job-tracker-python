from __future__ import annotations

from dataclasses import dataclass

VALID_STATUSES = (
    "encontrada",
    "aplicada",
    "entrevista",
    "teste",
    "proposta",
    "recusada",
    "arquivada",
)


@dataclass(slots=True)
class Application:
    empresa: str
    cargo: str
    cidade: str = ""
    modalidade: str = ""
    link: str = ""
    status: str = "encontrada"
    observacoes: str = ""

    def validate(self) -> None:
        if not self.empresa.strip():
            raise ValueError("A empresa é obrigatória.")
        if not self.cargo.strip():
            raise ValueError("O cargo é obrigatório.")
        if self.status not in VALID_STATUSES:
            options = ", ".join(VALID_STATUSES)
            raise ValueError(f"Status inválido. Use: {options}.")
