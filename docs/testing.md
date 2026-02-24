# Guia de Testes – B2B WhatsApp Campaign Manager (MVP)

Este documento descreve como testar a API do backend e as funcionalidades do sistema. Todos os endpoints (exceto os de saúde e login) exigem um JWT válido no cabeçalho `Authorization: Bearer <token>`. O escopo da empresa (**multi-tenancy**) é derivado exclusivamente do token; nunca do corpo da requisição ou dos parâmetros da URL.

---

## 1. Pré-requisitos

### 1.1 Executar o Backend

**Opção A – Docker (Recomendado)**

Esta opção sobe toda a stack local (PostgreSQL e API) de forma isolada.

```bash
# Na raiz do repositório
docker compose up --build
```

- **URL Base da API:** `http://localhost:8000`
- **Fluxo Inicial:** Na primeira execução, as migrações são aplicadas, os dados iniciais (seed) são inseridos (duas empresas com usuários e clientes) e o servidor Uvicorn é iniciado.

**Contas de Teste (Seed):**

| Empresa               | Email                         | Senha      | Observações                               |
|-----------------------|-------------------------------|------------|-------------------------------------------|
| Demo Company          | demo@example.com              | demo123    | 10 clientes com segmentação             |
| BLUER TECNOLOGIA LTDA | renan.moraes@bluertec.com.br | Rmoraes4!  | 7 clientes; CNPJ 44.465.955/0001-90      |

**Opção B – Python Local + PostgreSQL**

Se preferir rodar fora do Docker, certifique-se de ter um PostgreSQL rodando (padrão porta 5433 se estiver usando o Docker para o DB, ou 5432 se for local).

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Crie o arquivo `backend/.env` (ou copie de `.env.example` na raiz):
- `DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5433/sentt`
- `MOCK_WHATSAPP=true` (Para testar sem chaves reais da Meta)

Execute os comandos:
```bash
alembic upgrade head
python -m scripts.seed_demo   # Insere os dados iniciais
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 1.2 Variáveis de Ambiente para Teste

Para facilitar os testes via terminal (curl), defina:

```bash
export BASE_URL="http://localhost:8000"
# Após o login (§2), defina:
export TOKEN="<cole_o_access_token_aqui>"
```

Todas as requisições autenticadas devem incluir: `-H "Authorization: Bearer $TOKEN"`

### 1.3 Teste de Fumaça do Contrato da API (Smoke Test)

Existe um script automatizado que valida se o backend está cumprindo o contrato esperado. Ele é ideal para rodar antes de iniciar o desenvolvimento do frontend.

```bash
# Com o backend rodando, execute na raiz:
./scripts/api_contract_smoke_test.sh
```

---

## 2. Multi-tenancy e Segurança

O sistema foi desenhado para ser estritamente multi-tenant. 

- **Isolamento de Dados:** Cada `User`, `Customer`, `Campaign` e `CampaignLog` possui um `company_id`.
- **Resolução de Escopo:** O backend decodifica o JWT, identifica o `user_id` e busca sua respectiva `company_id`. Todas as queries SQL injetam automaticamente este filtro (`WHERE company_id = ...`).
- **Segurança:** Nunca confie em um `company_id` enviado pelo frontend. O sistema ignora qualquer tentativa de acesso a dados de outras empresas.

---

## 3. Mock do WhatsApp Cloud API

Para permitir o desenvolvimento ágil, o sistema possui um modo Mock.

- **Ativação:** Configurado via `MOCK_WHATSAPP=true` no `.env`.
- **Comportamento:**
    - **Templates:** Retorna uma lista estática de templates (`hello_world`, `campaign_offer`, `welcome_customer`).
    - **Envio:** Não faz chamadas reais à API da Meta. Simula o sucesso retornando um `message_id` fictício (ex: `wamid.HBg...`).
    - **Logs:** Os logs de campanha são gerados normalmente como "Sent", permitindo testar o dashboard e KPIs.

---

## 4. Endpoints de Saúde (Sem Autenticação)

| Endpoint        | Método | Descrição                    |
|-----------------|--------|------------------------------|
| `/health`       | GET    | Verifica se a API está viva  |
| `/health/db`    | GET    | Verifica conexão com o Banco |

```bash
curl -s "$BASE_URL/health"
# Esperado: {"status":"ok"}
```

---

## 5. Autenticação

### 5.1 Login
Gera o token JWT necessário para as demais operações.

```bash
curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"demo123"}'
```

**Retorno (200):** JSON com `access_token`, `token_type` ("bearer") e dados básicos do usuário.

### 5.2 Usuário Atual
```bash
curl -s "$BASE_URL/api/v1/auth/me" -H "Authorization: Bearer $TOKEN"
```

---

## 6. Clientes (Customers)

O gerenciamento de contatos é o ponto de partida para as campanhas.

- **Segmentação:** Utilize o campo `segmentation` (string) para agrupar clientes (ex: `"vip"`, `"promo2024"`).
- **Estimativa:** O endpoint `/estimated-recipients` permite saber quantos clientes serão atingidos antes de disparar a campanha.

**Exemplo de Listagem Filtrada:**
```bash
curl -s "$BASE_URL/api/v1/customers?segmentation=vip" -H "Authorization: Bearer $TOKEN"
```

---

## 7. Campanhas e Envio Assíncrono

### 7.1 Fluxo de Criação
1. Crie uma campanha como **DRAFT** (Rascunho).
2. Defina o template e as variáveis (ex: `{{1}}` -> "nome do cliente").
3. Defina o campo `audience_segmentation` (ex: `"vip"` ou `null` para todos).
4. Opcionalmente, envie um **Teste** para o seu próprio número.
5. **Lance** a campanha.

### 7.2 Envio em Background (BackgroundTasks)
Ao lançar uma campanha (`POST /launch`):
1. O status da campanha muda para **PROCESSING**.
2. A API retorna imediatamente (Status 202).
3. Uma tarefa em background inicia o processamento:
    - Itera sobre os clientes filtrados.
    - Aplica o **Throttle** (atraso entre mensagens) configurado em `WHATSAPP_SEND_DELAY_SECONDS` para evitar bloqueios.
    - Registra um `CampaignLog` para cada mensagem.
4. Ao final, a campanha muda para **COMPLETED**.

**Monitoramento:**
Acompanhe o progresso através do endpoint de logs da campanha:
```bash
curl -s "$BASE_URL/api/v1/campaigns/{id}/logs" -H "Authorization: Bearer $TOKEN"
```

---

## 8. Dashboard e KPIs

O Dashboard consolida os dados da empresa:
- `total_campaigns_sent`: Quantidade total de mensagens enviadas.
- `delivery_rate_pct`: Porcentagem de sucesso nas entregas.
- `total_contacts`: Total de clientes na base da empresa.

```bash
curl -s "$BASE_URL/api/v1/dashboard/kpis" -H "Authorization: Bearer $TOKEN"
```

---

## 9. Casos de Erro Comuns (Para validação)

- **401 Unauthorized:** Token ausente, expirado ou inválido.
- **403 Forbidden:** Tentativa de acessar dados de outra empresa (embora o sistema geralmente retorne 404 para ocultar a existência do dado).
- **404 Not Found:** Recurso não existe ou pertence a outra empresa.
- **400 Bad Request:** 
    - Lançar campanha que não está em DRAFT.
    - Enviar teste sem ter telefone cadastrado no seu perfil de usuário.
    - Erro de validação nos campos (via Pydantic).

---

## 10. Documentação Interativa (OpenAPI/Swagger)

Com o backend rodando, acesse:
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

Use o botão "Authorize" no Swagger e insira `Bearer <seu_token>` para testar os endpoints diretamente pelo navegador.

---

## 11. Checklist de Integração Frontend

Após rodar o teste de fumaça (§1.3), o frontend pode assumir o seguinte contrato:

| Área | Contrato |
|------|----------|
| **Auth** | Login retorna `access_token` e dados do usuário; as demais rotas exigem `Authorization: Bearer <token>`. Empresa resolvida via token. |
| **Clientes** | Listagem (opcional `segmentation`, `skip`, `limit`), estimativa de destinatários, CRUD; tudo no escopo da empresa. |
| **Campanhas** | Listagem (opcional `status`), estimativa (`audience_segmentation`), criação (DRAFT), atualização (DRAFT apenas), logs, lançamento (202), envio de teste. |
| **Dashboard** | KPIs (`total_campaigns_sent`, `delivery_rate_pct`, `total_contacts`), campanhas recentes (últimas 5). |
| **WhatsApp** | `GET /api/v1/whatsapp/templates` retorna `{ "templates": [ ... ] }` para o seletor de templates. |

Use as tabelas e exemplos acima para ver o formato dos campos e códigos de status. Casos de erro devem ser tratados na UI (ex: 401 redirecionar para login).
