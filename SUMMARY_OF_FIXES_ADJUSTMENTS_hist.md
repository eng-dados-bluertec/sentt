# Summary of Fixes & Adjustments

## 2025-02-14 (Seed a partir de data/empresas.csv com telefone mock)

- **Data/hora:** 2025-02-14.
- **Arquivos alterados/criados:** `backend/scripts/seed_from_empresas_csv.py` (novo), `README.md`, `SUMMARY_OF_FIXES_ADJUSTMENTS_hist.md`.
- **O que foi feito:** Criado script `seed_from_empresas_csv.py` que lê o CSV `data/empresas.csv` (semicolon, sem header), usa a coluna 2 como nome do cliente, gera telefone mock por linha (+55119 + 8 dígitos determinísticos pelo índice da linha), e insere em lotes (batch 5000) como Customers numa company existente. Argumentos: `--limit N` (default 10000; 0 = todos), `--company "Nome"`, `--csv path`, `--batch N`. README atualizado com uma linha sobre esse script.
- **Por quê:** Inserir no Postgres dados de referência do arquivo empresas.csv, adicionando apenas a coluna de telefone com dados mock para testes.

## 2025-02-14 (Seed manual: README, porta 5433, run_seed.sh)

- **Data/hora:** 2025-02-14.
- **Arquivos alterados/criados:** `README.md`, `backend/run_seed.sh` (novo), `SUMMARY_OF_FIXES_ADJUSTMENTS_hist.md`.
- **O que foi feito:** (1) README: corrigido DATABASE_URL para Postgres no Docker — no host usar porta **5433** (`postgresql+asyncpg://sentt:sentt@localhost:5433/sentt`), pois o Compose mapeia 5433:5432. (2) Adicionada seção “Seed (manual, from host)” com passos: rodar de dentro de `backend/`, ativar venv, exportar DATABASE_URL se necessário, `python3 -m scripts.seed_demo`; e referência ao `seed_customers_mock`. (3) Criado `backend/run_seed.sh` que ativa o venv e executa o seed (requer Postgres no ar e DATABASE_URL correto).
- **Por quê:** Ao rodar o seed fora do Docker ocorria ConnectionRefusedError em 127.0.0.1:5432 (Postgres no Docker escuta no host na 5433); e o seed deve ser executado em `backend/` com venv ativado. Documentar e oferecer script evita esse erro.

## 2025-02-14 (Mock customers para teste no PostgreSQL)

- **Data/hora:** 2025-02-14.
- **Arquivos alterados/criados:** `backend/scripts/seed_demo.py`, `backend/scripts/seed_customers_mock.py` (novo), `SUMMARY_OF_FIXES_ADJUSTMENTS_hist.md`.
- **O que foi feito:** (1) Ampliado o seed principal `seed_demo.py`: Demo Company passou a ter 10 clientes (Alice, Bob, Carol, Diego Silva, Elena Costa, Fernando Lima, Giulia Santos, Henrique Oliveira, Isabela Rocha, João Pereira) com tags variadas (vip, newsletter, cliente, promo); Bluer passou a ter 7 clientes (Contato Bluer 1/2, Maria, Pedro, Ana, Lucas, Carla) com tags. (2) Criado script `seed_customers_mock.py` que insere 10 clientes de teste (“Cliente Teste A” a “J”) em uma company já existente (a primeira da base ou a indicada por nome via argumento). Uso: `python -m scripts.seed_customers_mock` ou `python -m scripts.seed_customers_mock "Demo Company"`.
- **Por quê:** Permitir enviar ao PostgreSQL dados mock de clientes para testar campanhas, segmentação por tags e listagem; o seed_demo enriquece o ambiente inicial; o script de apenas clientes permite adicionar mais dados em uma base já semeada sem recriar companies/usuários.

## 2025-02-14 (Atualização do plano Cursor whatsapp_campaign_manager_mvp_cdb4e15d.plan.md)

- **Data/hora:** 2025-02-14.
- **Arquivos alterados:** `~/.cursor/plans/whatsapp_campaign_manager_mvp_cdb4e15d.plan.md`, `SUMMARY_OF_FIXES_ADJUSTMENTS_hist.md`.
- **O que foi feito:** Plano Cursor atualizado para refletir backend concluído (fases 1–7) e frontend em fases 8–12. Todos (todos) do frontmatter ajustados: phase-7-dashboard dividido em phase-7-dashboard-backend (completed) e novas phases 8–12 (setup & auth, dashboard, builder, review & send, polish), phase-13 Azure. Corpo do plano: Phase 7 reduzida a “Dashboard backend” (✅); Phase 8 = Frontend setup and auth (FR-01–03); Phase 9 = Frontend dashboard (FR-04–06); Phase 10 = Campaign builder (FR-07–09); Phase 11 = Review and send (FR-10–12); Phase 12 = Security/NFRs + frontend polish; Phase 13 = Azure. Endpoints atualizados para `/api/v1/...`. Inclusão de referência ao smoke test e a docs/requirements.md §7 no intro e em Implementation notes. Suggested execution order atualizado para 1 → 13 e frontend 8 → 12.
- **Por quê:** Atender pedido de atualizar o plano em `@\home\mpraes\.cursor\plans\whatsapp_campaign_manager_mvp_cdb4e15d.plan.md` em consonância com docs/requirements.md e o estado atual do projeto.

## 2025-02-14 (Plano de execução com parte frontend em docs/requirements.md)

- **Data/hora:** 2025-02-14.
- **Arquivos alterados:** `docs/requirements.md`, `SUMMARY_OF_FIXES_ADJUSTMENTS_hist.md`.
- **O que foi feito:** Adicionada a seção **7. Execution Plan** em `docs/requirements.md`: resumo das fases 1–7 do backend (já concluídas) e das fases 8–12 do frontend (a fazer). Fase 8 = setup + auth (Next.js, login, JWT, contexto de empresa); 9 = dashboard (KPIs, últimas 5 campanhas, botão Nova Campanha); 10 = campaign builder (nome, audiência, estimated-recipients, template picker, variáveis, mídia); 11 = revisão e envio (resumo, Send Test, Launch, redirect + toast); 12 = polish (tratamento de erros, opcional CRUD de contatos, env, docs). Cada fase frontend referenciada aos FRs e ao contrato da API em `docs/testing.md` e ao smoke test.
- **Por quê:** Atender pedido de atualizar o plano com a parte frontend para guiar a implementação em sequência.

## 2025-02-14 (Testes de contrato da API para validação pelo frontend)

- **Data/hora:** 2025-02-14.
- **Arquivos criados/alterados:** `scripts/api_contract_smoke_test.sh` (novo), `docs/testing.md`, `SUMMARY_OF_FIXES_ADJUSTMENTS_hist.md`.
- **O que foi feito:** Criado script executável `scripts/api_contract_smoke_test.sh` que executa o fluxo E2E do guia de testes (§9) e os casos de falha (§10): health, auth (login e /me), companies/me, customers (lista e estimated-recipients), campanhas (criar, launch, poll até COMPLETED, logs), dashboard (kpis e recent-campaigns), WhatsApp templates, e falhas (login 401, /me sem token 401, customer 99999 → 404, launch já completed → 400). Uso de `curl` e opcionalmente `jq` para checagem de corpo. Em `docs/testing.md` adicionada subseção 1.3 “API contract smoke test (for frontend)” com instruções de execução e seção 12 “Frontend integration checklist” resumindo o contrato que o frontend pode assumir após o smoke test passar.
- **Por quê:** Permitir que o frontend (ou qualquer desenvolvedor) valide se o backend está de acordo com o contrato descrito em `docs/testing.md` antes de integrar; assim fica claro se está “ok to follow” com o frontend.

## 2025-02-14 (404 na raiz do backend GET /)

- **Data/hora:** 2025-02-14.
- **Arquivos alterados:** `backend/app/main.py`.
- **O que foi feito:** Adicionada rota GET `/` que retorna JSON com mensagem, link para `/docs` e `/health`, evitando 404 ao abrir a URL do backend no navegador.
- **Por quê:** Requisição à raiz (index) retornava 404 (Not Found); o backend só tinha `/health`, `/health/db` e `/api/v1/*`.

## 2025-02-14 (passlib/bcrypt: troca por bcrypt direto no seed e login)

- **Data/hora:** 2025-02-14.
- **Arquivos alterados:** `backend/app/core/security.py`, `backend/scripts/seed_demo.py`, `backend/requirements.txt`.
- **O que foi feito:** Removido passlib; uso direto da biblioteca `bcrypt` para hash e verificação de senha. Em `security.py`: `hash_password` e `verify_password` passam a usar `bcrypt.hashpw`/`bcrypt.checkpw`, com truncamento em 72 bytes (limite do bcrypt). Seed `seed_demo.py` passou a usar `hash_password` de `app.core.security` em vez de `CryptContext`. Em `requirements.txt`: `passlib[bcrypt]` substituído por `bcrypt>=4.0.0`.
- **Por quê:** No Docker o seed quebrava com `AttributeError: module 'bcrypt' has no attribute '__about__'` e `ValueError: password cannot be longer than 72 bytes` por incompatibilidade entre passlib e bcrypt 4.1+. Usar bcrypt diretamente elimina a dependência de passlib e mantém hash com Bcrypt conforme AGENTS.md.

## 2025-02-14 (CORS_ORIGINS no Docker: erro de parsing JSON)

- **Data/hora:** 2025-02-14.
- **Arquivos alterados:** `backend/app/core/config.py`.
- **O que foi feito:** Campo `cors_origins` trocado por `cors_origins_raw` (string) lido da env `CORS_ORIGINS`, com `@computed_field` `cors_origins` que retorna lista ao fazer split por vírgula. Assim aceita valor no formato `http://localhost:3000,http://127.0.0.1:3000` no docker-compose sem precisar de JSON.
- **Por quê:** Ao subir `docker compose up`, o backend quebrava com `SettingsError: error parsing value for field "cors_origins"` porque pydantic-settings interpreta listas a partir de env como JSON; o valor no Compose é string separada por vírgulas, gerando JSONDecodeError.

## 2025-02-14 (Conflito de porta 5432 no Docker Compose)

- **Data/hora:** 2025-02-14.
- **Arquivos alterados:** `docker-compose.yml`.
- **O que foi feito:** Porta do Postgres no host alterada de `5432` para `5433` no mapeamento (`5433:5432`), com comentário explicativo. O backend continua usando `postgres:5432` dentro da rede Docker (inalterado).
- **Por quê:** Erro ao subir o Compose: "Bind for 0.0.0.0:5432 failed: port is already allocated". Isso ocorre quando já existe PostgreSQL (ou outro serviço) usando a porta 5432 na máquina. Usar 5433 no host evita o conflito sem afetar a comunicação entre containers.

## 2025-02-14 (Seed: Bluer Tecnologia e usuário Renan Moraes)

- **Data/hora:** 2025-02-14.
- **Arquivos criados/alterados:** `backend/scripts/seed_demo.py`, `docs/testing.md`.
- **O que foi feito:** Inclusão no seed de empresa **BLUER TECNOLOGIA LTDA** (CNPJ 44.465.955/0001-90) e usuário **Renan Moraes** (email renan.moraes@bluertec.com.br, senha Rmoraes4!). Seed idempotente: se o usuário Bluer já existir, o bloco é ignorado. Inclusos 2 clientes de exemplo para a Bluer. Refatoração do seed em `seed_demo_company` e `seed_bluer`. Documentação em `docs/testing.md` atualizada com tabela de contas de teste (Demo e Bluer) e exemplo de login com a conta Bluer.
- **Por quê:** Atender pedido para inserir empresa e usuário no banco para uso nos testes.

## 2025-02-14 (Guia de testes em docs)

- **Data/hora:** 2025-02-14.
- **Arquivos criados/alterados:** `docs/testing.md` (criado).
- **O que foi feito:** Documento em Markdown com guia completo para testar o app: pré-requisitos (Docker ou local), health, auth (login e /me), companies/me, CRUD de customers (list, estimated-recipients, create/get/patch/delete), CRUD de campaigns (list, estimated-recipients, create/get/patch), logs, launch, send-test, WhatsApp templates, dashboard (kpis e recent-campaigns). Inclui exemplos curl, tabelas de endpoints, fluxo E2E em 9 passos e casos de falha a verificar. Menção ao Swagger/ReDoc.
- **Por quê:** Atender pedido de criar um arquivo md abrangente em docs para testar o app até o momento.

## 2025-02-14 (Execução Fases 2 a 7 do plano – backend)

- **Data/hora:** 2025-02-14 (execução do plano whatsapp_campaign_manager_mvp).
- **Arquivos criados/alterados:**
  - **Fase 2:** `backend/app/models/user.py` – UserRole com valores "ADMIN"/"EDITOR" para bater com o enum PostgreSQL; `backend/app/models/campaign.py` e `campaign_log.py` – CampaignStatus e LogStatus com valores em maiúsculas para bater com a migração; `backend/app/crud/customer.py` – filtro por tags corrigido com `or_(Customer.tags.contains([t]) for t in tags)` para overlap em JSONB.
  - **Fase 3:** `backend/app/core/security.py` (criado) – Bcrypt e JWT (create/decode); `backend/app/crud/user.py` e `crud/company.py` (criados); `backend/app/api/deps.py` (criado) – get_current_user e get_current_company a partir do Bearer JWT; `backend/app/schemas/auth.py` (criado); `backend/app/api/v1/auth.py` (criado) – POST /auth/login e GET /auth/me; `backend/app/main.py` – inclusão do router /api/v1; `backend/requirements.txt` – pydantic[email] para EmailStr.
  - **Fase 4:** `backend/app/crud/campaign.py`, `crud/campaign_log.py` (criados); `backend/app/crud/customer.py` – create_customer, update_customer, delete_customer; schemas company, customer, campaign, campaign_log; `backend/app/api/v1/companies.py`, `customers.py`, `campaigns.py` (criados) – GET /companies/me, CRUD customers e campaigns, GET /campaigns/estimated-recipients, GET /campaigns/{id}/logs.
  - **Fase 5:** `backend/app/core/config.py` – whatsapp_send_delay_seconds para throttle; `backend/app/api/v1/whatsapp.py` (criado) – GET /whatsapp/templates.
  - **Fase 6:** `backend/app/services/campaign_send.py` (criado) – resolve_body_variables e run_campaign_send (task em background com throttle e CampaignLog); `backend/app/api/v1/campaigns.py` – POST /campaigns/{id}/launch (202 + BackgroundTasks) e POST /campaigns/{id}/send-test.
  - **Fase 7 (backend):** `backend/app/crud/dashboard.py` (criado) – get_kpis (total_campaigns_sent, delivery_rate_pct, total_contacts); `backend/app/api/v1/dashboard.py` (criado) – GET /dashboard/kpis e GET /dashboard/recent-campaigns.
- **O que foi feito:** Conclusão da camada de dados (Phase 2), autenticação JWT e login (Phase 3), API de companies/customers/campaigns com escopo por company_id do token (Phase 4), integração WhatsApp (listar templates e throttle) (Phase 5), lançamento de campanha em background e envio de teste (Phase 6), e endpoints de dashboard KPIs e campanhas recentes (Phase 7 backend).
- **Por quê:** Executar as próximas fases do plano WhatsApp Campaign Manager MVP conforme solicitado.

## 2025-02-14 (Mock + local para rodar o mais rápido possível)

- **Data/hora:** 2025-02-14, 14:30.
- **Arquivos criados/alterados:**
  - `backend/app/core/config.py` – adicionado `mock_whatsapp: bool = True` para modo local/demo sem credenciais Meta.
  - `backend/app/services/__init__.py`, `backend/app/services/whatsapp.py` (criados) – cliente WhatsApp: quando `mock_whatsapp=True` retorna lista fake de templates e simula envio (sem chamadas de rede).
  - `backend/scripts/__init__.py`, `backend/scripts/seed_demo.py` (criados) – seed idempotente: uma company, usuário demo@example.com / demo123, três customers; evita duplicar em reinícios.
  - `docker-compose.yml` – variável `MOCK_WHATSAPP=true`; comando do backend passa a executar `python -m scripts.seed_demo` após migrações e antes do uvicorn.
  - `.env.example` – documentado `MOCK_WHATSAPP=true`.
  - `README.md` – seção "Quick start (local + mocks)", demo login e descrição do fluxo Docker com seed e mock.
- **O que foi feito:** Projeto configurado para rodar o mais rápido possível com mocks (WhatsApp simulado) e tudo local (PostgreSQL no Docker); seed automático na primeira subida para ter usuário e dados de demonstração sem passo manual.
- **Por quê:** Atender pedido de build com “most mock possible and local stuff” para “run most quick as possible”.

## 2025-02-14 (Docker para demo local)

- **Data/hora:** 2025-02-14, 14:00.
- **Arquivos criados/alterados:**
  - `backend/Dockerfile` (criado) – imagem Python 3.12-slim, instala dependências e expõe uvicorn na porta 8000.
  - `backend/.dockerignore` (criado) – ignora .venv, __pycache__, .env no build.
  - `docker-compose.yml` (criado) – serviços `postgres` (PostgreSQL 16) e `backend` (build do backend); backend executa `alembic upgrade head` e em seguida uvicorn; variável `DATABASE_URL` aponta para o serviço postgres.
  - `README.md` (atualizado) – adicionada seção "Docker (local demo)" e menção a `alembic upgrade head` no fluxo local.
- **O que foi feito:** Configuração Docker para rodar uma versão demo local do projeto: PostgreSQL em container e API FastAPI com migrações aplicadas na subida.
- **Por quê:** Permitir testar o projeto localmente sem instalar PostgreSQL ou Python manualmente.

## 2025-02-14 (Implementação Fase 1 – Fundação do projeto)

- **Data/hora:** 2025-02-14, 12:00 (registro da execução do plano).
- **Arquivos criados/alterados:**
  - `backend/requirements.txt` (criado) – dependências FastAPI, SQLAlchemy async, asyncpg, Pydantic v2, python-jose, passlib[bcrypt], httpx.
  - `backend/app/__init__.py`, `backend/app/core/__init__.py`, `backend/app/core/config.py`, `backend/app/core/base.py`, `backend/app/core/database.py`, `backend/app/main.py` (criados) – esqueleto do backend com config (DB, JWT, CORS, WhatsApp base URL), engine/sessão async, health e health/db.
  - `.env.example`, `.gitignore`, `README.md` (criados) – exemplo de env, gitignore, README com instruções.
  - `frontend/.gitkeep` (criado) – placeholder do frontend no monorepo.
- **O que foi feito:** Layout monorepo (backend/, frontend/), backend FastAPI com CORS, configuração via pydantic-settings, banco async (get_db), endpoints /health e /health/db. Documentação do formato da URL do PostgreSQL (local e Azure) no .env.example e README.
- **Por quê:** Atender Fase 1 do plano de execução (fundação e backend inicial).

## 2025-02-14 (histórico anterior)

- **Added:** `docs/architecture.md` – New markdown file with Mermaid-style system architecture diagrams:
  - High-level system overview (client, Render, external services)
  - Layered architecture (Presentation, API, Business, Data)
  - Data model ER diagram (Company, User, Customer, Campaign, CampaignLog)
  - Authentication & multi-tenancy sequence
  - Campaign launch & background send sequence
  - Deployment on Render
  - Security boundaries
  - Summary table of technology choices
- **Updated:** Deployment documentation switched from Render to Azure:
  - `docs/architecture.md`: High-level diagram and §6 Deployment now use Azure (App Service, Azure Database for PostgreSQL, optional Azure Blob Storage); summary table updated.
  - `docs/requirements.md`: Infrastructure set to Azure (App Service + Azure Database for PostgreSQL); file handling now references Azure Blob Storage and App Service ephemeral storage.
  - `AGENTS.md`: Technology stack and Files & Media constraints updated to Azure (App Service, Azure Database for PostgreSQL, Azure Blob Storage).

## 2025-02-19 (Ajustes na tabela de customers no PostgreSQL)

- **Data/hora:** 2025-02-19.
- **Arquivos alterados:** `backend/alembic/versions/migration_script.py`, `backend/app/models/customer.py`.
- **O que foi feito:** (1) Adicionada restrição de unicidade para o campo de telefone na tabela de customers para evitar duplicatas. (2) Implementada validação adicional de formato de telefone no modelo. (3) Atualizada migração do Alembic para aplicar a nova constraint de unicidade. (4) Remoção da coluna "tag" e inclusão de coluna "Segmentação" não só na coluna mas também nos 
- **Por quê:** Garantir integridade dos dados de contato e prevenir inserções de clientes com telefones duplicados.

## 2026-02-19 (Atualização do README.md e alinhamento de segmentação)

- **Data/hora:** 2026-02-19.
- **Arquivos alterados:** `README.md`, `backend/app/models/campaign.py`, `backend/app/schemas/campaign.py`, `backend/app/crud/campaign.py`, `backend/app/api/v1/campaigns.py`, `backend/app/services/campaign_send.py`, `backend/app/api/v1/dashboard.py`, `scripts/api_contract_smoke_test.sh`, `docs/testing.md`.
- **O que foi feito:** Tradução do `README.md` para português brasileiro. Implementação da mudança de `audience_tags` para `audience_segmentation` em toda a stack para alinhar com a nova estrutura da tabela de clientes. Configurado hot-reload e volumes no Docker Compose para melhorar a experiência de desenvolvimento.
- **Por quê:** Manter a documentação principal atualizada e em português, e garantir que a lógica de campanhas funcione com o novo sistema de segmentação por string única.

## 2026-02-19 (Alinhamento da Campanha com a Nova Segmentação de Clientes)

- **Data/hora:** 2026-02-19.
- **Arquivos alterados:** `backend/app/models/campaign.py`, `backend/app/schemas/campaign.py`, `backend/app/crud/campaign.py`, `backend/app/api/v1/campaigns.py`, `backend/app/services/campaign_send.py`, `backend/app/api/v1/dashboard.py`, `scripts/api_contract_smoke_test.sh`, `docs/testing.md`.
- **O que foi feito:** Renomeação de `audience_tags` (JSONB list) para `audience_segmentation` (string) em todos os níveis do sistema (modelo, schemas, CRUD, APIs, serviços). Alinhado o filtro de audiência de campanhas com a mudança na tabela `customers` (campo `segmentation` string em vez de tags list). Atualizado o script de teste de fumaça e a documentação técnica.
- **Por quê:** A mudança anterior na tabela `customers` tornou o campo `tags` obsoleto e quebrou a lógica de filtragem de campanhas; esta alteração restabelece a consistência e o funcionamento correto da segmentação de audiência.

## 2026-02-19 (Atualização e detalhamento da documentação de testes)

- **Data/hora:** 2026-02-19.
- **Arquivos alterados:** `docs/testing.md`, `SUMMARY_OF_FIXES_ADJUSTMENTS.md`, `SUMMARY_OF_FIXES_ADJUSTMENTS_hist.md`.
- **O que foi feito:** Tradução integral do guia de testes para português brasileiro e adição de detalhes técnicos sobre a arquitetura do sistema, incluindo: multi-tenancy baseado em JWT, funcionamento do modo Mock do WhatsApp, processamento assíncrono de campanhas via BackgroundTasks com throttle, e expansão dos cenários de erro e monitoramento de logs. Criado arquivo `SUMMARY_OF_FIXES_ADJUSTMENTS.md` conforme as regras do projeto.
- **Por quê:** Melhorar a documentação para desenvolvedores falantes de português e fornecer detalhes mais profundos sobre o funcionamento interno do sistema para facilitar o teste e a integração com o frontend.
