# Job Tracker Python

Aplicação de linha de comando para organizar candidaturas de emprego. O projeto foi criado para demonstrar conhecimentos em Python, SQL, SQLite, organização de código, operações CRUD, exportação CSV e testes automatizados.

## Funcionalidades

- criar banco de dados SQLite;
- cadastrar candidaturas;
- listar e pesquisar registros;
- filtrar por status;
- atualizar status e observações;
- excluir registros;
- visualizar estatísticas;
- exportar dados para CSV;
- executar testes automatizados.

## Status disponíveis

- encontrada
- aplicada
- entrevista
- teste
- proposta
- recusada
- arquivada

## Instalação

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

No Windows PowerShell, a ativação é:

```powershell
.venv\Scripts\Activate.ps1
```

## Exemplos de uso

```bash
jobtracker init
jobtracker demo
jobtracker list
jobtracker stats
```

Adicionar uma candidatura:

```bash
jobtracker add \
  --empresa "Empresa Exemplo" \
  --cargo "Estágio em TI" \
  --cidade "Passo Fundo" \
  --modalidade "Presencial" \
  --link "https://exemplo.com/vaga"
```

Filtrar:

```bash
jobtracker list --status aplicada
jobtracker list --buscar Python
```

Atualizar:

```bash
jobtracker update 1 --status entrevista --observacoes "Entrevista agendada"
```

Exportar:

```bash
jobtracker export --arquivo candidaturas.csv
```

## Testes

```bash
python -m unittest discover -s tests -v
```

## Estrutura

```text
job-tracker-python/
├── src/job_tracker/
│   ├── cli.py
│   ├── database.py
│   ├── models.py
│   └── services.py
├── tests/
├── pyproject.toml
└── README.md
```

## Decisões técnicas

- **SQLite:** não exige servidor e é suficiente para um projeto local.
- **argparse:** biblioteca padrão para construir a interface de terminal.
- **camada de serviços:** separa regras de negócio da interface de linha de comando.
- **unittest:** demonstra testes sem dependências externas.

## Próximas melhorias

- campo de salário;
- histórico de alterações;
- dashboard web;
- importação de vagas por CSV;
- lembretes de follow-up;
- integração permitida com fontes de vagas.

## Autor

Eduardo Faé Zanchet

- GitHub: https://github.com/EduardoFae210
- LinkedIn: https://www.linkedin.com/in/eduardofaezanchet/
