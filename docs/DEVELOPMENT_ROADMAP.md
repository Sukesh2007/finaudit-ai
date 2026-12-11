# FinAudit AI - Development Roadmap

## Document Status

- **Status:** Active implementation reference
- **Development strategy:** Feature-by-feature vertical slices
- **Current implementation:** Phase 1 foundation IN PROGRESS; Phase 2 Authentication and Authorization COMPLETED; Phases 3-11 NOT STARTED
- **Dependencies:** Installed for the current frontend and backend foundation
- **PENDING decisions:** Must be resolved only when required by the affected phase

## 1. Development Strategy

FinAudit AI will be developed feature by feature rather than by completing all frontend screens before starting the backend. For every feature:

1. Review the relevant sections of `PROJECT_AUDIT.md`.
2. Finalize only decisions required for that feature.
3. Implement the frontend UI.
4. Implement the corresponding FastAPI backend.
5. Connect the frontend and backend.
6. Test the complete feature.
7. Update `PROJECT_AUDIT.md` and this roadmap.
8. Move to the next phase.

No source code or dependencies will be added as part of this planning document update.

### Confirmed MVP Decisions

- Frontend: React, TypeScript, Vite, and CSS
- Backend: Python, FastAPI, SQL Server, SQLAlchemy 2.x, Alembic, and Pydantic
- Architecture: modular monolith
- Authentication: email/password with Argon2id
- Session strategy: opaque server-side sessions with secure HttpOnly cookies and CSRF protection
- Roles: Employee, Finance Auditor, and Administrator
- Google OAuth: optional and deferred
- Detailed authentication-event monitoring: deferred
- System Audit Logs UI: deferred
- ML baseline: Isolation Forest
- Policy, duplicate, and ML findings: separate detection mechanisms
- Gemini: evidence-grounded copilot only; no independent decisions or mutations
- No unnecessary infrastructure or microservices

### PENDING Decisions

The following remain PENDING and must be resolved during the affected phase:

- SQL Server hosting, version, license, and deployment connection
- production receipt file storage
- policy authority and effective-date semantics
- receipt upload limits
- data retention periods
- Gemini PII and data-processing approval
- vector database selection
- ML review capacity and threshold
- duplicate-match tolerance
- deployment target and secret management

## 2. Prerequisite Dependency Graph

```mermaid
flowchart TD
    P1["Phase 1: Project Foundation"]
    P2["Phase 2: Authentication and Authorization"]
    P3["Phase 3: Employee Expense Management"]
    P4["Phase 4: Policy Validation"]
    P5["Phase 5: ML Anomaly Detection"]
    P6["Phase 6: Duplicate Detection"]
    P7["Phase 7: Auditor Investigation Workflow"]
    P8["Phase 8: Policy Document Management and RAG"]
    P9["Phase 9: Gemini Investigation Copilot"]
    P10["Phase 10: Analytics and Reporting"]
    P11["Phase 11: Final Integration, Testing and Deployment"]

    P1 --> P2
    P1 --> P3
    P2 --> P3
    P3 --> P4
    P3 --> P6
    P3 --> P5
    P3 --> P7
    P4 --> P7
    P5 --> P7
    P6 --> P7
    P4 --> P8
    P8 --> P9
    P7 --> P9
    P3 --> P10
    P4 --> P10
    P5 --> P10
    P6 --> P10
    P7 --> P10
    P9 --> P10
    P7 --> P11
    P8 --> P11
    P9 --> P11
    P10 --> P11

    classDef critical fill:#ffd8d8,stroke:#b30000,color:#000
    classDef optional fill:#fff1bd,stroke:#b58900,color:#000
    classDef parallel fill:#d9ead3,stroke:#274e13,color:#000

    class P1,P2,P3,P7,P11 critical
    class P8,P9 optional
    class P4,P5,P6,P10 parallel
```

### Dependency Interpretation

#### Mandatory dependencies

- Phase 1 is the prerequisite for every implementation phase.
- Phase 2 depends on the database and backend foundation from Phase 1.
- Phase 3 depends on Authentication and Authorization and the claim database schema.
- Policy validation depends on claims, expense categories, and applicable policy definitions.
- Duplicate detection depends on expense claims and receipt data.
- Auditor investigations require claims and detection findings.
- RAG requires policy documents and policy-version management.
- Gemini Copilot requires RAG and investigation context.
- Analytics requires the relevant domain data and APIs.
- Final deployment requires integration, testing, and security/privacy work.

#### Optional or parallel development

- ML synthetic dataset, EDA, feature engineering, training, and evaluation can begin after the expense feature schema and synthetic-data assumptions are established.
- ML training is independent of API wiring, but production inference integration depends on the backend claim workflow.
- Policy validation and duplicate matching can be developed in parallel once claims and categories exist.
- ML model work and policy engine work can progress in parallel.
- Analytics dashboard work can begin after stable domain APIs and data contracts exist.
- Infrastructure and deployment preparation can run alongside feature completion.

#### Critical path to the working MVP

```text
Project Foundation
  -> Authentication and Authorization
  -> Employee Expense Management
  -> Policy Validation
  -> Auditor Investigation Workflow
  -> Final Integration and Deployment
```

ML and duplicate detection are important MVP detectors but can run as later vertical slices before or alongside the investigation workflow when data contracts are stable.

## Phase 1 - Project Foundation

**Status:** IN PROGRESS

The React/Vite/TypeScript and FastAPI foundations, SQL Server connection, SQLAlchemy, Alembic, environment configuration, and basic health endpoint are operational. General configuration-status reporting, the complete future-feature folder skeleton, and request-ID/structured logging remain outstanding; these did not block the authentication vertical slice, but Phase 1 must be completed before Phase 3 starts.

### Objectives

- establish a reproducible React/Vite/TypeScript and FastAPI development environment
- establish SQL Server connectivity and schema migration tooling
- create a modular monolith folder structure
- add basic environment and health-check behavior

### Prerequisites

- approved React, CSS, TypeScript, Vite, FastAPI, SQL Server, SQLAlchemy, and Alembic decisions
- SQL Server availability or an environment decision
- repository structure and development workflow approval

### Implementation Tasks

- [x] create React/Vite/TypeScript project structure
- [x] configure frontend CSS entry and basic application shell
- [x] create FastAPI application structure
- [x] configure Pydantic settings and environment variables
- [x] configure SQL Server connection settings
- [x] configure SQLAlchemy 2.x engine and session lifecycle
- [x] configure Alembic migrations
- [ ] create initial modular folders for auth, claims, policies, investigations, ML, and RAG
- [x] add backend health endpoint
- [ ] add a safe configuration-status endpoint
- [x] add frontend development scripts and environment configuration
- [x] document local setup and development commands
- [ ] configure basic request ID and structured logging support

### Deliverables

- runnable React/Vite/TypeScript shell
- runnable FastAPI application
- SQL Server connection configuration
- SQLAlchemy session setup
- Alembic initial configuration
- environment configuration template
- health-check endpoints
- initial development instructions

### Testing Requirements

- frontend build and startup smoke test
- FastAPI startup and health-check test
- SQL Server connection test
- settings validation tests
- Alembic configuration test
- clean-environment setup validation

### Definition of Done

- [x] frontend and backend start independently with documented commands
- [x] environment secrets are not committed
- [x] SQL Server can be reached by the approved configuration
- [x] SQLAlchemy 2.x and Alembic are operational
- [ ] initial folder structure supports vertical feature slices
- [x] basic health checks pass

## Phase 2 - Authentication and Authorization

**Status:** COMPLETED

**Verified:** The `0001_authentication` Alembic migration is applied to SQL Server database `FinAuditAI`. A live database-backed flow verified Pending Employee registration, denial of pending login, controlled account activation, Argon2id login, opaque HttpOnly cookie issuance, hash-only session persistence, `/auth/me`, role-change session revocation, re-login with updated permissions, and logout. Backend tests: 17 passed. Frontend tests: 9 passed; TypeScript production build and Oxlint passed. The host ODBC Driver 18 setup and configured CSRF signing key were also verified.

### Objectives

- implement email/password account registration and login
- establish opaque server-side sessions
- enforce Employee, Finance Auditor, and Administrator permissions
- protect frontend routes and all FastAPI endpoints

### Prerequisites

- authentication-required foundation tasks from Phase 1 are operational; complete the remaining Phase 1 checklist before Phase 3
- SQL Server and SQLAlchemy are available
- Organization and single-company MVP schema decisions
- role matrix and employee registration status rules

### Implementation Tasks

- [x] implement login and employee registration UI
- [x] implement `User`, `Role`, `UserRole`, and `UserSession` persistence
- [x] implement registration with Pending employee status
- [x] implement Argon2id password hashing
- [x] implement `/auth/register`
- [x] implement `/auth/login`
- [x] implement `/auth/logout`
- [x] implement `/auth/me`
- [x] create random opaque session identifiers
- [x] store only hashed session tokens
- [x] use secure, HttpOnly, appropriately scoped cookies
- [x] add signed double-submit CSRF protection for state-changing operations
- [x] implement session expiration and revocation
- [x] invalidate or revalidate sessions after role changes
- [x] implement backend role dependencies
- [x] implement protected React routes
- [x] keep Google OAuth optional and deferred
- [x] defer detailed authentication event logging and the System Audit Logs UI
- [x] add a generated `CSRF_SIGNING_SECRET` to the local `.env`
- [x] verify connectivity to SQL Server and apply the Alembic migration

### Deliverables

- registration and login UI
- session and role database records
- complete authentication API vertical slice
- password security implementation
- CSRF and cookie configuration
- backend authorization dependencies
- role-protected frontend routes

### Testing Requirements

- registration and pending-status tests
- Argon2id verification tests
- login/logout tests
- expired, invalid, revoked, and missing-session tests
- hashed-token storage verification
- Secure/HttpOnly/SameSite cookie tests
- CSRF protection tests
- role escalation and cross-user tests
- role-change session invalidation tests

### Definition of Done

- [x] employees can register and log in end to end after controlled account activation
- [x] FastAPI creates and validates opaque server-side sessions
- [x] raw session tokens are never stored
- [x] available protected API operations use backend authentication and role dependencies; domain resource-scope checks are required as domain endpoints are added
- [x] frontend route protection does not replace backend authorization
- [x] logout and role changes revoke or revalidate sessions
- [x] `/auth/refresh` and JWT refresh-token behavior are absent
- [x] Google OAuth and detailed audit monitoring are not implemented
- [x] migration applied successfully to the approved SQL Server database
- [x] end-to-end authentication flow verified against SQL Server

## Phase 3 - Employee Expense Management

**Status:** NOT STARTED

### Objectives

- deliver the employee dashboard and expense submission workflow
- support claims, line items, status history, and receipt uploads
- persist claim and receipt metadata in SQL Server
- keep actual receipt files in external file storage

### Prerequisites

- completed Authentication and Authorization
- completed remaining Phase 1 foundation checklist
- organization, department, category, claim, and receipt data decisions
- receipt file storage location and upload limits; storage remains PENDING until resolved
- claim status and status-history rules

### Implementation Tasks

- [ ] implement Employee Dashboard UI
- [ ] implement Submit Expense UI
- [ ] implement My Claims UI
- [ ] implement Claim Details UI
- [ ] implement Profile and Settings UI if required for the employee feature slice
- [ ] implement organization, department, category, claim, line-item, receipt, and status-history models
- [ ] create claim and line-item Pydantic schemas
- [ ] implement claim creation and listing APIs
- [ ] implement claim detail and ownership checks
- [ ] implement receipt upload validation
- [ ] store receipt metadata and SHA-256 hash
- [ ] integrate approved external file storage
- [ ] implement claim status transitions
- [ ] implement append-only `ExpenseClaimStatusHistory`
- [ ] integrate employee frontend and backend APIs
- [ ] add loading, empty, error, and unauthorized states

### Deliverables

- employee-facing vertical slice
- claim and line-item persistence
- receipt metadata and file-storage integration
- claim status history
- employee dashboard and claim APIs
- frontend/backend integration tests

### Testing Requirements

- employee claim submission tests
- claim ownership tests
- line-item validation tests
- status-transition tests
- append-only history tests
- receipt type, size, count, and hash tests
- file-storage success/failure tests
- employee dashboard and claim detail tests

### Definition of Done

- [ ] an Employee can submit and view only their own claims
- [ ] claims persist with normalized line items
- [ ] receipt files are kept outside SQL Server
- [ ] receipt metadata and SHA-256 hashes are stored
- [ ] status changes create immutable history
- [ ] the employee UI works through FastAPI APIs
- [ ] unauthorized claim access is rejected

## Phase 4 - Policy Validation

**Status:** NOT STARTED

### Objectives

- implement policy management basics
- validate claims against deterministic versioned policy rules
- expose explicit policy findings and explanations

### Prerequisites

- expense claims and categories exist
- policy effective-date and version semantics are resolved
- policy authority and assignment scope are resolved
- policy examples or limits are available

### Implementation Tasks

- [ ] implement basic policy and category management UI
- [ ] implement `Policy`, `PolicyVersion`, `PolicyClause`, and `PolicyAssignment` persistence
- [ ] implement organization, department, and category assignments
- [ ] implement policy effective-date resolution
- [ ] implement category limits and date restrictions
- [ ] implement deterministic hotel, meal, transport, receipt, and category checks
- [ ] implement policy-finding data models
- [ ] implement `PolicyFindingDetail` references to policy clauses
- [ ] add finding explanations and policy citations
- [ ] integrate policy findings with claim details
- [ ] connect policy management and claim UI to FastAPI APIs

### Deliverables

- basic policy management vertical slice
- versioned policy assignment
- deterministic policy-validation engine
- policy finding and clause-detail records
- policy findings in the frontend

### Testing Requirements

- category and limit boundary tests
- date restriction tests
- receipt requirement tests
- policy effective-date tests
- policy assignment scope tests
- policy finding/clause relationship tests
- policy UI and API integration tests

### Definition of Done

- [ ] policy assignments can select applicable policy versions
- [ ] policy findings are deterministic and reproducible
- [ ] policy findings cite the immutable policy version and clause
- [ ] ML and duplicate mechanisms remain separate
- [ ] policy management and claim detail UI work end to end

## Phase 5 - ML Anomaly Detection

**Status:** NOT STARTED

### Objectives

- create a reproducible synthetic dataset
- train a baseline Isolation Forest
- generate anomaly scores and ranks for claim workflows
- expose ML risk analysis separately from policy and duplicate findings

### Prerequisites

- expense schema and synthetic-data assumptions
- historical feature availability
- chronological split and threshold strategy
- backend foundation for inference integration

### Implementation Tasks

- [ ] generate approximately 10,000 synthetic starter transactions
- [ ] define raw and derived expense features
- [ ] perform EDA
- [ ] implement leakage-safe chronological splits
- [ ] implement preprocessing and feature manifest
- [ ] train Isolation Forest
- [ ] tune limited hyperparameters on validation data
- [ ] select threshold using review capacity and Precision@K
- [ ] evaluate precision, recall, F1, FPR, PR-AUC, and Precision@K
- [ ] package model artifact and metadata
- [ ] implement batch or claim-triggered inference
- [ ] store `MLModelArtifact` and `MLPrediction`
- [ ] implement ML risk analysis UI
- [ ] connect inference results to claim detail or investigation UI

### Deliverables

- synthetic dataset and metadata
- feature manifest
- preprocessing and model artifacts
- evaluation report
- FastAPI inference integration
- ML risk UI

### Testing Requirements

- chronological split and leakage tests
- feature manifest parity tests
- preprocessing edge-case tests
- model loading tests
- threshold and ranking tests
- test-set metric verification
- frontend/backend prediction tests

### Definition of Done

- [ ] labels are excluded from training
- [ ] test data is not used for threshold tuning
- [ ] model results are scores/ranks, not fraud probabilities
- [ ] inference shares the training feature contract
- [ ] model and prediction versions are persisted
- [ ] ML risk UI receives backend data

## Phase 6 - Duplicate Detection

**Status:** NOT STARTED

### Objectives

- identify potentially repeated expense submissions
- provide explainable duplicate candidates
- integrate findings with claim review

### Prerequisites

- expense claim, receipt, employee, merchant, amount, and date data
- receipt file/text processing contract
- duplicate false-match tolerance

### Implementation Tasks

- [ ] implement normalized merchant and amount matching
- [ ] implement employee and date-window matching
- [ ] implement receipt text and perceptual similarity
- [ ] implement weighted explainable candidate scoring
- [ ] enforce canonical claim-pair storage
- [ ] implement `DuplicateCandidate` persistence
- [ ] store candidate signal breakdown
- [ ] implement candidate status and confirmation workflow
- [ ] integrate duplicate findings in frontend claim detail
- [ ] connect duplicate APIs to FastAPI

### Deliverables

- duplicate matching implementation
- candidate and signal records
- duplicate candidate API
- duplicate findings UI

### Testing Requirements

- exact and near-exact duplicate tests
- false-match tests
- merchant, amount, date, employee, and receipt variance tests
- claim-pair uniqueness and self-pair constraint tests
- candidate status tests
- frontend/backend integration tests

### Definition of Done

- [ ] duplicate matches reference two distinct claim records
- [ ] candidate pairs cannot be duplicated or reversed inconsistently
- [ ] candidate evidence is explainable
- [ ] duplicate confirmation remains an auditor action
- [ ] findings appear separately from ML and policy findings

## Phase 7 - Auditor Investigation Workflow

**Status:** NOT STARTED

### Objectives

- deliver auditor dashboard and investigation queue
- provide a complete claim investigation workspace
- preserve investigation evidence and append-only auditor decisions

### Prerequisites

- claims and receipt evidence exist
- policy findings are available
- ML and/or duplicate findings are available; either can be absent in degraded mode
- investigation scope and auditor authorization rules

### Implementation Tasks

- [ ] implement Auditor Dashboard UI
- [ ] implement Investigation Queue UI
- [ ] implement Expense Investigation Workspace UI
- [ ] implement Investigation History and Audit Trail UI
- [ ] implement investigation queue APIs
- [ ] enforce Auditor access and investigation scope
- [ ] implement expense and evidence review APIs
- [ ] implement investigation and evidence persistence
- [ ] preserve the applicable policy version
- [ ] implement append-only `AuditorDecision`
- [ ] integrate ML, policy, duplicate, receipt, and evidence panels
- [ ] connect investigation UI to FastAPI APIs

### Deliverables

- auditor vertical slice
- investigation queue and workspace
- evidence and decision persistence
- investigation history UI
- end-to-end investigation workflow

### Testing Requirements

- Auditor role and scope tests
- unauthorized claim/evidence access tests
- evidence attachment tests
- decision history tests
- policy-version preservation tests
- queue filtering and pagination tests
- frontend/backend investigation workflow tests

### Definition of Done

- [ ] Auditor can investigate only authorized claims and evidence
- [ ] the workspace contains receipt, ML, policy, duplicate, evidence, and decision areas
- [ ] previous auditor decisions are never overwritten
- [ ] investigation history remains available
- [ ] claim lifecycle updates create status history

## Phase 8 - Policy Document Management and RAG

**Status:** NOT STARTED

### Objectives

- support policy document upload and immutable versioning
- extract, chunk, embed, and retrieve policy context
- provide a policy clause explorer with page-level citations

### Prerequisites

- policy version model exists
- policy document authority and publication workflow
- vector database decision remains PENDING
- text extraction and file-size requirements

### Implementation Tasks

- [ ] implement policy document management UI
- [ ] implement Policy and Compliance Explorer UI
- [ ] implement policy version upload and publication APIs
- [ ] validate document type and size
- [ ] extract PDF text and page boundaries with PyMuPDF
- [ ] normalize and chunk text
- [ ] generate embeddings with the selected Sentence Transformers model
- [ ] select the lightweight vector retrieval option
- [ ] store chunk and policy-version metadata
- [ ] filter retrieval by policy and effective version
- [ ] implement policy clause and citation APIs
- [ ] test retrieval relevance and citation accuracy

### Deliverables

- policy document vertical slice
- policy version history
- text extraction and chunking service
- vector retrieval implementation
- policy clause explorer
- retrieval/citation evaluation fixtures

### Testing Requirements

- upload and extraction tests
- chunk/page boundary tests
- policy-version isolation tests
- retrieval relevance tests
- superseded-policy exclusion tests
- citation page accuracy tests
- document prompt-instruction tests

### Definition of Done

- [ ] policy versions are immutable after publication
- [ ] retrieval is filtered by the applicable policy version
- [ ] clauses and responses include page-level citations
- [ ] insufficient evidence is detectable
- [ ] vector-store selection is documented

## Phase 9 - Gemini Investigation Copilot

**Status:** NOT STARTED

### Objectives

- integrate Gemini only as an evidence-grounded copilot
- provide cited investigation assistance
- handle unavailable evidence and provider failures safely

### Prerequisites

- RAG and citation validation exist
- investigation context and findings exist
- Gemini PII/data-processing approval
- API key and usage constraints

### Implementation Tasks

- [ ] implement copilot UI panel in the Investigation Workspace
- [ ] implement evidence allowlisting
- [ ] construct context from claims, findings, receipts, and retrieved clauses
- [ ] integrate Gemini API server-side
- [ ] define structured grounded prompts
- [ ] validate response citations against retrieved chunks
- [ ] return insufficient-evidence responses
- [ ] implement timeout, retry, usage, and fallback behavior
- [ ] redact or restrict prompt and response logs
- [ ] persist copilot sessions and messages according to approved retention

### Deliverables

- Gemini service
- grounded context builder
- citation validator
- copilot API vertical slice
- copilot frontend panel
- privacy and fallback behavior

### Testing Requirements

- citation verification tests
- unsupported policy claim tests
- insufficient-evidence tests
- PII allowlist tests
- Gemini timeout/failure tests
- prompt-injection and document-instruction tests
- copilot session/message tests

### Definition of Done

- [ ] Gemini cannot approve or reject a claim
- [ ] Gemini receives only approved evidence context
- [ ] policy explanations require valid citations or are marked unsupported
- [ ] provider failures produce a clear degraded state
- [ ] privacy and retention controls are effective

## Phase 10 - Analytics and Reporting

**Status:** NOT STARTED

### Objectives

- provide relevant employee and auditor analytics
- add Administrator dashboard and management reporting
- implement only reports supported by the delivered domain data

### Prerequisites

- claim, status, finding, investigation, and policy domain APIs exist
- report metrics and export formats are resolved
- role-specific analytics scope

### Implementation Tasks

- [ ] implement Employee Dashboard analytics
- [ ] implement Auditor Dashboard metrics
- [ ] implement Analytics and Reports UI
- [ ] implement Administrator Dashboard UI
- [ ] implement User and Role Management UI
- [ ] implement Policy Version History UI
- [ ] implement category and system configuration UI
- [ ] implement role-authorized analytics APIs
- [ ] implement report data and approved export format
- [ ] add pagination and date/status filtering

### Deliverables

- employee, auditor, and administrator analytics screens
- role-authorized reporting APIs
- relevant charts and report tables
- administrator management vertical slice

### Testing Requirements

- role-based analytics scope tests
- metric calculation tests
- date/status filter tests
- report export tests if enabled
- administrator role-change tests
- frontend/backend integration tests

### Definition of Done

- [ ] reports use only authorized domain data
- [ ] employee, auditor, and administrator views are role-specific
- [ ] metric calculations match stored domain values
- [ ] no separate Finance Manager role is introduced
- [ ] the deferred System Audit Logs UI is not implemented

## Phase 11 - Final Integration, Testing and Deployment

**Status:** NOT STARTED

### Objectives

- complete end-to-end verification
- perform security, privacy, performance, and release checks
- package the application for deployment

### Prerequisites

- all required vertical slices are integrated
- deployment target and SQL Server environment are available
- secret, retention, and data-processing decisions are resolved or formally accepted
- Docker and environment configuration requirements are approved

### Implementation Tasks

- [ ] run complete unit and integration suites
- [ ] run end-to-end role workflows
- [ ] run authorization matrix and escalation tests
- [ ] run upload and document security tests
- [ ] run migration upgrade/rollback tests
- [ ] run SQL query and API performance review
- [ ] run ML threshold and test-set review
- [ ] run RAG retrieval and citation evaluation
- [ ] run Gemini privacy and fallback review
- [ ] add health checks and structured operational logs
- [ ] configure environment-specific settings
- [ ] build Docker images
- [ ] document backup and restore
- [ ] create deployment and rollback runbook
- [ ] complete release documentation

### Deliverables

- integrated MVP
- test and quality reports
- Docker deployment assets
- environment configuration template
- backup, deployment, and rollback documentation
- release checklist

### Testing Requirements

- unit and integration suites
- browser and API end-to-end tests
- role escalation and ownership tests
- upload security tests
- migration and restore tests
- load and latency tests
- ML evaluation
- RAG quality evaluation
- Gemini outage and privacy tests
- container startup and health tests

### Definition of Done

- [ ] Critical and High security/privacy findings are resolved or formally accepted
- [ ] database migration and rollback are verified
- [ ] Docker deployment is reproducible
- [ ] all three roles pass end-to-end workflows
- [ ] secrets are absent from source and logs
- [ ] health, deployment, backup, and rollback procedures are documented
- [ ] release notes and updated architecture documentation are complete

## 3. Cross-Phase Quality Gates

### Security Gate

- [ ] server-side authentication and RBAC exist for every protected endpoint
- [ ] object ownership and access scope are enforced
- [ ] secrets are environment-managed or secret-store managed
- [ ] uploads are validated and protected
- [ ] role changes invalidate or revalidate sessions
- [ ] CSRF protection covers state-changing cookie-authenticated requests

### Privacy Gate

- [ ] retention schedules are approved
- [ ] Gemini context is allowlisted
- [ ] prompt and response logging is redacted
- [ ] employee access is scoped to authorized claims
- [ ] receipt file deletion is coordinated with SQL Server metadata

### Data Gate

- [ ] ML features use cut-off timestamps
- [ ] synthetic labels are excluded from training
- [ ] policy findings preserve policy versions
- [ ] duplicate candidates reference two distinct claims
- [ ] money fields use DECIMAL
- [ ] timestamps use UTC

### Documentation Gate

After completing each vertical slice:

- [ ] update `PROJECT_AUDIT.md` only for finalized implementation decisions
- [ ] update this roadmap with completed tasks and remaining PENDING decisions
- [ ] do not mark a phase COMPLETED until its Definition of Done passes
- [ ] do not introduce conflicts with confirmed MVP decisions

## 4. Progress Checklist

### Foundation

- [ ] React/Vite/TypeScript setup
- [ ] CSS setup
- [ ] FastAPI setup
- [ ] SQL Server connection
- [ ] SQLAlchemy and Alembic setup
- [ ] health checks

### Authentication

- [ ] registration UI/API
- [ ] login UI/API
- [ ] logout UI/API
- [ ] Argon2id
- [ ] opaque sessions
- [ ] HttpOnly cookies
- [ ] CSRF
- [ ] RBAC

### Domain Features

- [ ] employee expense management
- [ ] policy validation
- [ ] ML anomaly detection
- [ ] duplicate detection
- [ ] auditor investigations
- [ ] policy RAG
- [ ] Gemini copilot
- [ ] analytics and reporting

### Release

- [ ] integration tests
- [ ] security review
- [ ] privacy review
- [ ] performance review
- [ ] Docker deployment
- [ ] documentation release
