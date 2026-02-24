# B2B WhatsApp Campaign Manager (MVP)

Aplicação web B2B multi-tenant para gerenciamento e disparo de campanhas de marketing via **WhatsApp Cloud API**.

## Início Rápido (Local + Mocks)

A maneira mais rápida de rodar o projeto é utilizando o Docker, que já configura o banco de dados e a API com dados iniciais de teste.

```bash
# Na raiz do repositório
docker compose up --build
```

- **API Backend:** http://localhost:8000
- **Documentação (Swagger):** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

Na primeira execução, o sistema aplica as migrações automaticamente e insere dados de demonstração (Seed).

### Contas de Teste
- **Empresa Demo:** `demo@example.com` / `demo123` (10 clientes)
- **Empresa Bluer:** `renan.moraes@bluertec.com.br` / `Rmoraes4!` (7 clientes)

## Stack Tecnológica

- **Frontend:** Next.js 14+ (App Router), Tailwind CSS, Shadcn/ui
- **Backend:** Python (FastAPI), Pydantic v2, SQLAlchemy (Async)
- **Database:** PostgreSQL (Azure Database for PostgreSQL Flexible Server)
- **Async Work:** FastAPI BackgroundTasks (sem Redis no MVP)

## Estrutura do Repositório

- `backend/` – Aplicação FastAPI e lógica de negócio.
- `frontend/` – Aplicação Next.js (Interface do usuário).
- `docs/` – Requisitos, arquitetura e guias de teste.
- `scripts/` – Utilitários e testes de contrato.

## Desenvolvimento com Docker

O ambiente Docker está configurado para facilitar o desenvolvimento:
- **Volumes:** O código do backend está mapeado para o container. Alterações nos arquivos são refletidas em tempo real.
- **Hot-Reload:** A API reinicia automaticamente ao detectar mudanças no código.
- **Mocks:** Por padrão, a integração com WhatsApp está em modo simulado (`MOCK_WHATSAPP=true`).

## Backend (Execução Local sem Docker)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # ou .venv\Scripts\activate no Windows
pip install -r requirements.txt
```

### Configuração
Crie um arquivo `backend/.env` baseado no `.env.example`:
- `DATABASE_URL`: URL de conexão com o PostgreSQL (ex: `postgresql+asyncpg://sentt:sentt@localhost:5433/sentt`)
- `MOCK_WHATSAPP=true`: Mantém o WhatsApp em modo simulado.

### Comandos Úteis
```bash
# Rodar migrações
alembic upgrade head

# Rodar servidor
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Rodar Seed de dados (idempotente)
python3 -m scripts.seed_demo
```

## Documentação Adicional

- [**Guia de Testes (Português)**](docs/testing.md) – Exemplos de `curl`, fluxo E2E e detalhes da API.
- [Requirements](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [Agent guidelines](AGENTS.md)
