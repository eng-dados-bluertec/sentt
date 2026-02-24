# Requirements Specification - B2B WhatsApp Campaign Manager (MVP)

## 1. Overview
A multi-tenant B2B Web Application designed to manage and broadcast marketing campaigns via the official **WhatsApp Cloud API**.
The system enables companies to segment their customer base, select message templates, validate content, and execute bulk messaging asynchronously.

## 2. Technology Stack
* **Frontend:** Next.js 14+ (App Router), Tailwind CSS, Shadcn/ui.
* **Backend:** Python (FastAPI), Pydantic v2, SQLAlchemy (Async).
* **Database:** PostgreSQL (Azure Database for PostgreSQL Flexible Server).
* **Infrastructure:** Azure (App Service for FastAPI + Azure Database for PostgreSQL).
* **Asynchronous Processing:** FastAPI `BackgroundTasks` (Redis is explicitly excluded for the MVP phase to reduce complexity).

## 3. Core Business Rules
1.  **Strict Multi-tenancy:**
    * Every data entry (Campaigns, Customers, Logs) must be associated with a `company_id`.
    * Users can only access data belonging to their assigned company.
2.  **WhatsApp Compliance:**
    * Outbound marketing messages must use **pre-approved WhatsApp Templates**. Free-form text is only allowed within the variables of a template.
3.  **File Handling:**
    * Azure App Service uses ephemeral local storage; uploaded files (PDFs/Images for campaigns) should be stored in **Azure Blob Storage** or passed as public URLs. *For the strict MVP, temporary handling in memory or strictly external URLs is acceptable.*

## 4. Data Architecture (Proposed Schema)
* **Company:** `id`, `name`, `whatsapp_business_id`, `api_token`, `phone_number_id`.
* **User:** `id`, `company_id`, `email`, `password_hash`, `role` (Admin/Editor).
* **Customer:** `id`, `company_id`, `name`, `phone_number`, `tags` (Array/JSON for segmentation).
* **Campaign:** `id`, `company_id`, `name`, `status` (Draft, Scheduled, Processing, Completed), `template_name`, `media_url`.
* **CampaignLog:** `id`, `campaign_id`, `customer_id`, `message_id` (from Meta), `status` (Sent, Delivered, Read, Failed), `error_message`.

## 5. Functional Requirements (User Flow)

### Screen 1: Authentication & Context
* **FR-01:** User logs in with Email and Password.
* **FR-02:** System authenticates via JWT.
* **FR-03:** System automatically resolves the User's Company context.
    * *Constraint:* No public "Select Company" dropdown to prevent data leakage.

### Screen 2: Dashboard (Home)
* **FR-04:** Display high-level KPIs:
    * Total Campaigns Sent.
    * Global Delivery Rate (%).
    * Total Contacts in Database.
* **FR-05:** List the 5 most recent campaigns with status badges (e.g., "Processing", "Completed").
* **FR-06:** "New Campaign" button to initiate the flow.

### Screen 3: Campaign Creation (The Builder)
* **FR-07:** Input Campaign Name.
* **FR-08 - Segmentation:**
    * Select Target Audience: "All Contacts" OR filter by "Tags".
    * Display a real-time count of "Estimated Recipients".
* **FR-09 - Content:**
    * Select a WhatsApp Template from a dropdown (fetched from Meta API or stored locally).
    * Fill in Template Variables (e.g., `{{1}}` maps to `Customer Name`).
    * (Optional) Attach media via URL or Upload.

### Screen 4: Validation & Execution
* **FR-10 - Review:** Show a summary of the campaign (Audience Size, Template Preview, Media).
* **FR-11 - Test:** "Send Test Message" button. Triggers a single message to the logged-in user's phone number.
* **FR-12 - Execution:** "Launch Campaign" button.
    * **Action:** System changes campaign status to "Processing".
    * **Action:** Trigger FastAPI `BackgroundTasks` to iterate through the audience and call the WhatsApp API.
    * **Action:** Redirect user to Dashboard with a success toast notification.

## 6. Non-Functional Requirements
* **Performance:** The bulk sending process must not block the main API thread.
* **Security:** Passwords must be hashed (Bcrypt). API endpoints must be protected by `Bearer` tokens.
* **Reliability:** The background task must handle WhatsApp API rate limits (basic throttle or delay between requests).
* **UX:** Use Shadcn/ui components for a polished, professional look with minimal custom CSS effort.

## 7. Execution Plan

The MVP is implemented in phases. The backend is covered by phases 1–7; the frontend by phases 8–12. The API contract is validated by the smoke test in `scripts/api_contract_smoke_test.sh` (see [docs/testing.md](testing.md) §1.3 and §12).

### Backend (Phases 1–7) — Done

| Phase | Scope |
|-------|--------|
| **1** | Foundation: repo layout, FastAPI app, config (DB, JWT, CORS), health endpoints, Docker Compose. |
| **2** | Data layer: SQLAlchemy models (Company, User, Customer, Campaign, CampaignLog), migrations, enums. |
| **3** | Auth: Bcrypt + JWT, login (`POST /api/v1/auth/login`), current user (`GET /api/v1/auth/me`), company from token. |
| **4** | Core API: `GET /api/v1/companies/me`, CRUD customers and campaigns, estimated-recipients, campaign logs. |
| **5** | WhatsApp: config throttle, `GET /api/v1/whatsapp/templates` (mock or Meta). |
| **6** | Campaign execution: `POST /api/v1/campaigns/{id}/launch` (202 + BackgroundTasks), `POST /api/v1/campaigns/{id}/send-test`. |
| **7** | Dashboard API: `GET /api/v1/dashboard/kpis`, `GET /api/v1/dashboard/recent-campaigns`. |

### Frontend (Phases 8–12) — To do

| Phase | Scope | FRs |
|-------|--------|-----|
| **8** | **Setup & auth** — Next.js 14+ (App Router), Tailwind, Shadcn/ui. Auth context and login screen. Call `POST /api/v1/auth/login`, store JWT, resolve company from token (no company picker). Protected layout: redirect unauthenticated to login. Optional: `GET /api/v1/auth/me` on load. | FR-01, FR-02, FR-03 |
| **9** | **Dashboard** — Home page with KPIs from `GET /api/v1/dashboard/kpis`, list of last 5 campaigns from `GET /api/v1/dashboard/recent-campaigns` (status badges), and "New Campaign" CTA. | FR-04, FR-05, FR-06 |
| **10** | **Campaign builder** — Multi-step or single form: campaign name; audience ("All Contacts" or by tags) with live count via `GET /api/v1/campaigns/estimated-recipients` or `GET /api/v1/customers/estimated-recipients`; template picker from `GET /api/v1/whatsapp/templates`; template variable mapping; optional media (URL or later Blob upload). Create/update draft via `POST/PATCH /api/v1/campaigns`. | FR-07, FR-08, FR-09 |
| **11** | **Review & send** — Summary (audience size, template preview, media). "Send Test Message" → `POST /api/v1/campaigns/{id}/send-test`. "Launch Campaign" → `POST /api/v1/campaigns/{id}/launch`; then redirect to dashboard with success feedback (toast). Handle 400 (e.g. user phone not set) and 401. | FR-10, FR-11, FR-12 |
| **12** | **Polish & ops** — Error handling (401 → login, 404/400 → user messages). Optional: contacts management (list/create/edit/delete customers) using `/api/v1/customers`. Env for API base URL (e.g. `NEXT_PUBLIC_API_URL`). Document run order (backend then frontend) and smoke test in README. | NFRs, docs |

Frontend implementation should rely on the API contract described in [docs/testing.md](testing.md) (endpoint tables, request/response shapes, §12 checklist). Run `./scripts/api_contract_smoke_test.sh` with the backend up before or during frontend integration to confirm compatibility.