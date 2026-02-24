# B2B WhatsApp Campaign Manager – System Architecture

High-level and component-level architecture of the MVP, with Mermaid diagrams.

---

## 1. High-Level System Overview

```mermaid
flowchart TB
    subgraph Client["Client"]
        Browser["Browser"]
        NextApp["Next.js 14+ App\n(Tailwind, Shadcn/ui)"]
        Browser --> NextApp
    end

    subgraph Azure["Azure Infrastructure"]
        API["FastAPI Backend\n(Python, Async)\nApp Service"]
        DB[(Azure Database\nfor PostgreSQL)]
        API --> DB
    end

    subgraph External["External Services"]
        WhatsApp["WhatsApp Cloud API\n(Meta)"]
        Storage["Azure Blob Storage\nor Public URLs\nOptional for media"]
    end

    NextApp -->|"HTTPS / REST\nBearer JWT"| API
    API -->|"Templates, Send Messages\nRate-limited"| WhatsApp
    API -.->|"Media URLs"| Storage
```

---

## 2. Layered Architecture

```mermaid
flowchart LR
    subgraph Presentation["Presentation Layer"]
        UI["Next.js App Router\nDashboard, Campaign Builder\nAuth, Review & Send"]
    end

    subgraph API_Layer["API Layer"]
        REST["REST API\nJWT Auth\nCompany-scoped"]
    end

    subgraph Business["Business Layer"]
        Auth["Auth & JWT\nCompany resolution"]
        Campaign["Campaign logic\nAudience, Template mapping"]
        Background["BackgroundTasks\nBulk send, throttling"]
    end

    subgraph Data["Data Layer"]
        ORM["SQLAlchemy Async"]
        PG[(PostgreSQL)]
        ORM --> PG
    end

    UI --> REST
    REST --> Auth
    REST --> Campaign
    Campaign --> Background
    Auth --> ORM
    Campaign --> ORM
    Background --> ORM
```

---

## 3. Data Model (Entity Relationship)

```mermaid
erDiagram
    Company ||--o{ User : "has"
    Company ||--o{ Customer : "owns"
    Company ||--o{ Campaign : "owns"
    Company {
        int id PK
        string name
        string whatsapp_business_id
        string api_token
        string phone_number_id
    }

    User ||--o{ Campaign : "creates"
    User {
        int id PK
        int company_id FK
        string email
        string password_hash
        enum role "Admin, Editor"
    }

    Customer {
        int id PK
        int company_id FK
        string name
        string phone_number
        json tags
    }

    Campaign ||--o{ CampaignLog : "produces"
    Campaign {
        int id PK
        int company_id FK
        string name
        enum status "Draft, Scheduled, Processing, Completed"
        string template_name
        string media_url
    }

    CampaignLog {
        int id PK
        int campaign_id FK
        int customer_id FK
        string message_id
        enum status "Sent, Delivered, Read, Failed"
        string error_message
    }

    Customer ||--o{ CampaignLog : "receives"
```

---

## 4. Authentication & Multi-Tenancy Flow

```mermaid
sequenceDiagram
    participant U as User
    participant Next as Next.js
    participant API as FastAPI
    participant DB as PostgreSQL

    U->>Next: Email + Password
    Next->>API: POST /auth/login
    API->>DB: Find user by email
    DB-->>API: User + company_id
    API->>API: Bcrypt verify, build JWT (user_id, company_id)
    API-->>Next: JWT token
    Next->>Next: Store token, set company context
    Note over Next,API: All subsequent requests: Authorization: Bearer <JWT>
    Next->>API: Request (e.g. list campaigns)
    API->>API: Decode JWT → company_id
    API->>DB: Query scoped by company_id
    DB-->>API: Company data only
    API-->>Next: Response
```

---

## 5. Campaign Launch & Background Send

```mermaid
sequenceDiagram
    participant U as User
    participant Next as Next.js
    participant API as FastAPI
    participant BG as BackgroundTasks
    participant DB as PostgreSQL
    participant WA as WhatsApp Cloud API

    U->>Next: Launch Campaign
    Next->>API: POST /campaigns/{id}/launch
    API->>DB: Update campaign status → Processing
    API->>BG: Enqueue bulk send task
    API-->>Next: 202 Accepted
    Next-->>U: Redirect to Dashboard, toast

    par Background execution
        BG->>DB: Load campaign + audience (company-scoped)
        loop For each recipient
            BG->>WA: Send template message (throttled)
            WA-->>BG: message_id / error
            BG->>DB: Insert CampaignLog (Sent/Failed)
        end
        BG->>DB: Update campaign status → Completed
    end
```

---

## 6. Deployment (Azure)

```mermaid
flowchart TB
    subgraph Internet["Internet"]
        Users["End Users"]
    end

    subgraph Azure_Platform["Azure"]
        Web["App Service\n(FastAPI)\nEphemeral local storage"]
        ManagedDB["Azure Database for PostgreSQL\n(Flexible Server)"]
        Web --> ManagedDB
    end

    subgraph Meta["Meta"]
        WhatsAppAPI["WhatsApp Cloud API"]
    end

    subgraph Optional["Optional (MVP)"]
        Blob["Azure Blob Storage\nCampaign media"]
    end

    Users -->|HTTPS| Web
    Web -->|REST| WhatsAppAPI
    Web -.->|Public URLs / SAS| Blob
```

---

## 7. Security Boundaries

```mermaid
flowchart LR
    subgraph Untrusted["Untrusted"]
        Client["Client\n(Next.js)"]
    end

    subgraph Trusted["Trusted Zone"]
        API["FastAPI\nJWT validation\nCompany from token"]
        DB[(PostgreSQL\ncompany_id on all queries)]
    end

    Client -->|"Bearer JWT only\nNo client company_id"| API
    API --> DB
    Note1["Passwords: Bcrypt\nInputs: Pydantic validation"]
```

---

## Summary

| Aspect | Choice |
|--------|--------|
| **Frontend** | Next.js 14+ (App Router), Tailwind, Shadcn/ui |
| **Backend** | FastAPI, async SQLAlchemy, Pydantic v2 |
| **Database** | Azure Database for PostgreSQL (Flexible Server) |
| **Async work** | FastAPI BackgroundTasks (no Redis) |
| **Messaging** | WhatsApp Cloud API, template-only |
| **Media** | Public URLs or Azure Blob Storage; no reliance on App Service local disk |
| **Multi-tenancy** | All data scoped by `company_id`; company from JWT |
