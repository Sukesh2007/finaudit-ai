# FinAudit AI - Project Audit

## Document Status

- **Status:** Architecture reference with implementation notes
- **Implementation state:** Phase 1 foundation in progress; Phase 2 Authentication and Authorization implemented and verified; later feature phases not started
- **Requirement state:** Requirements marked **PENDING** must be resolved before the affected implementation phase
- **Review rule:** This document is the architecture reference until the team approves superseding decisions

## 1. Executive Summary

FinAudit AI is an enterprise-style corporate expense auditing platform built around three independent concerns:

1. **Behavioral anomaly detection** with Isolation Forest
2. **Deterministic policy and duplicate detection** implemented in Python
3. **Evidence-grounded policy assistance** using RAG and Gemini

The platform has exactly three primary roles: **Employee**, **Finance Auditor**, and **Administrator**. No Finance Manager role is part of the MVP. The recommended architecture is a React/Vite/TypeScript frontend, a modular FastAPI backend, SQL Server with SQLAlchemy/Alembic, separate ML pipeline code, and a small retrieval layer for policy documents.

The most important MVP principle is separation of evidence and decisions:

- ML produces an anomaly rank or score; it does not prove fraud.
- Policy rules produce explicit violations with rule identifiers and evidence.
- Duplicate heuristics produce candidate matches and similarity evidence.
- An auditor, not the AI, approves or rejects a claim.
- Gemini explains available evidence and retrieves applicable policy clauses; it does not independently decide compliance or guilt.

Implementation follows the approved feature-by-feature vertical-slice roadmap: each phase completes its relevant UI, FastAPI backend, integration, and tests before moving on. ML, RAG, and Gemini remain later feature slices.

## 2. Your Understanding of FinAudit AI

### Product Purpose

FinAudit AI supports employees submitting expenses and finance auditors investigating potentially unusual or non-compliant claims. It also provides administrators with user management and policy administration.

### Core Workflow

1. Employee submits an expense claim and supporting documents.
2. Backend validates the claim, stores evidence, and records the submission audit event.
3. A reproducible detection pipeline calculates:
   - Isolation Forest anomaly result
   - deterministic policy findings
   - duplicate candidates
4. Auditor reviews the normalized evidence in an investigation workspace.
5. Policy RAG supplies cited, versioned context to the AI Investigation Copilot.
6. Auditor records a decision and evidence in an immutable investigation trail.
7. Administration manages users, categories, system settings, and versioned policy documents.

### MVP Scope

| In scope | Not required for MVP |
|---|---|
| Three role layouts | Separate Finance Manager role |
| Employee claims and document upload | Enterprise-wide workflow orchestration |
| Auditor investigation workspace | Real-time fraud prevention |
| Isolation Forest anomaly screening | Fully automated claim approval |
| Rule-based policy validation | Guaranteed legal or compliance judgment |
| Heuristic duplicate detection | Advanced biometric or identity verification |
| Versioned policy RAG | Autonomous LLM actions or tool execution |
| Gemini copilot with citations | Multiple LLM providers |
| Audit events and reports | Full data warehouse or BI platform |

## 3. Technology Stack Review

### Finalized Technology Decisions

| Area | Proposed technology | Decision | Rationale |
|---|---|---|---|
| Frontend | React.js, TypeScript, Vite | **Adopt** | Suitable for a modular SPA and typed API contracts |
| UI styling | CSS | **Adopt** | No component framework is required for the MVP |
| Routing | React Router | **Adopt** | Standard React route protection and layouts |
| HTTP | Axios | **Adopt** | Centralized interceptors and error handling |
| Charts | Recharts | **Adopt** | Appropriate for modest analytics and dashboard needs |
| Backend | Python, FastAPI | **Adopt** | Fits Pydantic, ML integration, and async I/O |
| Database | Microsoft SQL Server | **Adopt only if hosted/available** | The brief requires SQL Server; licensing and hosting remain PENDING |
| ORM | SQLAlchemy | **Adopt** | Type-safe data access and migration-friendly models |
| Migrations | Alembic | **Adopt** | Required for controlled schema evolution |
| Validation | Pydantic | **Adopt** | API schemas and settings validation |
| ML | Pandas, NumPy, Scikit-learn | **Adopt** | Small synthetic dataset and standard Isolation Forest pipeline |
| Anomaly model | Isolation Forest | **Adopt for MVP** | Interpretable baseline for unsupervised anomaly detection |
| Model persistence | Joblib | **Adopt** | Sufficient for a small initial model artifact |
| Document extraction | PyMuPDF | **Adopt** | Primary PDF text extraction |
| OCR | Add only if required | **Conditional** | Use only for image-only or scanned documents after baseline |
| Embeddings | Sentence Transformers | **Prototype choice** | Self-hosted embeddings avoid an external embedding API |
| Vector search | PENDING | **Prototype locally if feasible** | SQLite or a small in-process index may suffice; avoid an enterprise vector platform until load requires it |
| LLM | Gemini API | **Adopt for copilot only** | One provider for concise MVP integration |
| Deployment | Docker, Linux | **Adopt** | Reproducible local and deployment environments |
| Secrets | Environment variables | **Adopt initially** | Move to a secret store if deployment requires managed secrets |

### Technologies Not to Add Yet

- Microservices or separate ML servers
- Kubernetes
- Kafka or event streaming
- A separate BI platform
- Multiple LLM providers or embedding providers
- Enterprise service mesh
- Managed vector databases with no measured retrieval need
- A generic workflow engine

These options can be reconsidered only after concrete load or operational requirements exist.

### Frontend State Choice

Use React context or a small store for authenticated session state and shared domain state. Use server-state caching for API responses rather than duplicating server data in a global store. Keep the MVP client modest: local page state and a shared application store are preferable to a large Redux setup until evidence shows it is necessary.

## 4. System Architecture

### Logical Architecture

```text
React/Vite/TypeScript SPA
  | HTTP/JSON
FastAPI API
  |-- Authentication and RBAC
  |-- Claims and document services
  |-- Deterministic policy and duplicate services
  |-- ML artifact loading and scoring
  |-- Policy ingestion and retrieval
  |-- Gemini copilot orchestration
  |-- Audit event service
  |
SQL Server

Offline/worker boundary
  |-- Synthetic/public dataset preparation
  |-- Training and threshold selection
  |-- Model artifact and feature manifest
  |-- Policy document preprocessing/index building
```

### Responsibility Boundaries

| Component | Responsibilities | Must not own |
|---|---|---|
| React frontend | Presentation, typed mock/API state, route guards | Authorization decisions or sensitive server enforcement |
| FastAPI | API validation, RBAC, orchestration, audit records | Training the model on every request |
| SQL Server | Durable application, evidence, and audit state | Vector embeddings or model training data if avoidable |
| ML pipeline | Batch preprocessing, training, evaluation, artifact packaging | Claim decisions or policy interpretation |
| Detection services | Deterministic policy and duplicate findings | LLM-generated approval/rejection |
| RAG service | Chunk filtering, retrieval, context assembly | Independent policy conclusions |
| Gemini | Evidence-grounded natural-language response | Approving/rejecting claims or bypassing retrieved evidence |

### ML Separation

Keep `backend/app/ml/` limited to inference helpers. Put experiment scripts and training code in a separate `ml/` area or package boundary once implementation begins. Training should produce:

- versioned model artifact
- feature manifest
- preprocessing configuration
- threshold and rank configuration
- evaluation report
- training data metadata
- model checksum

FastAPI loads an immutable model version and feature manifest only. It must validate feature shapes and data types before inference.

### Deployment MVP

For the MVP, run one FastAPI process and one frontend build. A separate worker is not required until batch jobs, long uploads, or indexing block API responsiveness. When implemented, Celery or a similar queue is optional and should follow actual processing latency requirements rather than being an upfront default.

## 5. User Roles and Screen Architecture

### Role and Permission Matrix

| Capability | Employee | Finance Auditor | Administrator |
|---|---:|---:|---:|
| Register/login | Own account | If authorized | User provisioning |
| Submit and upload expense | Own claims | View only assigned/investigation scope | PENDING scope |
| View own claims/status | Yes | No | PENDING scope |
| View investigation queue | No | Yes | PENDING read-only |
| Open investigation workspace | No | Yes | PENDING read-only |
| Record auditor decision | No | Yes | PENDING |
| Use Investigation Copilot | No | Yes | PENDING |
| Explorer for policy clauses | No | Yes | Yes |
| Manage users and roles | No | No | Yes |
| Manage categories and limits | No | No | Yes |
| Upload policy documents | No | No | Yes |
| View policy version history | No | Yes | Yes |
| View system audit logs | No | PENDING read-only | Yes |
| View analytics/reports | Own claims only | Allowed scope | Allowed administrative scope |

Backend authorization must enforce object ownership and role permissions; frontend route protection is only UX.

### Employee Screens

1. Employee Dashboard
2. Submit Expense
3. My Claims
4. Claim Details
5. Profile and Settings

### Finance Auditor Screens

1. Auditor Dashboard
2. Investigation Queue
3. Expense Investigation Workspace
4. Policy and Compliance Explorer
5. Investigation History and Audit Trail
6. Analytics and Reports

The Investigation Workspace must contain:

- Expense details
- Receipt and evidence
- ML risk analysis
- Policy violations
- Duplicate detection
- AI Investigation Copilot dedicated panel/tab
- Auditor decision form

### Administrator Screens

1. Administrator Dashboard
2. User and Role Management
3. Policy Management
4. Policy Version History
5. System Audit Logs

### Navigation and Layout

- Use a role-specific shell: employee navigation, auditor navigation, and administrator navigation.
- Share cross-role components such as data tables, status badges, page headers, dialogs, toast notifications, and loading/error states.
- Keep route definitions centralized and define route metadata for allowed roles.
- Protect backend resources by role and object ownership, not only URL path.

### Frontend Component Model

Recommended split:

- `src/app/`: app bootstrap and providers
- `src/router/`: route tree and protected route wrapper
- `src/layouts/`: employee, auditor, and administrator shells
- `src/pages/<role>/<screen>/`: page-level components
- `src/components/common/`: reusable UI and feedback components
- `src/features/<domain>/`: claims, investigations, policies, users, analytics
- `src/services/`: API modules
- `src/mocks/`: typed mock data and mock API adapters
- `src/types/`: domain and API contracts
- `src/hooks/`: shared data or interaction hooks

Page components should compose feature components and avoid embedding long API logic.

### TypeScript Interface Guidelines

Define shared interfaces for:

- `User`, `Role`, `Department`
- `ExpenseClaim`, `ExpenseLineItem`, `Receipt`
- `MLPrediction`, `AnomalyFinding`
- `PolicyFinding`, `DuplicateFinding`
- `Investigation`, `Decision`, `Evidence`, `AuditEvent`
- `PolicyVersion`, `PolicyClause`
- `CopilotSession`, `CopilotMessage`, `Citation`

Use discriminated unions for finding types and claim statuses. Keep dates as ISO strings at API boundaries and convert to `Date` only for presentation if needed.

### Mock Data Architecture

Use typed mock repositories behind the same interfaces used by later API services. Recommended mock behavior:

- role-specific data
- predictable pagination and filtering
- loading/error states
- claim detail and investigation consistency
- policy and ML findings
- claim status transitions
- no direct coupling from pages to a mock implementation

The API service should expose the same methods in mock and HTTP modes.

## 6. Machine Learning Strategy

### Objective

Isolation Forest should identify transactions that differ from learned normal spending behavior. It is a screening mechanism, not a fraud probability or a compliance verdict.

### ML Pipeline

1. Generate or ingest raw transactions.
2. Preserve immutable transaction timestamps and source identifiers.
3. Run exploratory analysis.
4. Build a leakage-safe feature table.
5. Create chronological training, validation, and test partitions.
6. Fit preprocessing and Isolation Forest on training data only.
7. Select a threshold using validation data and explicit operational goals.
8. Evaluate once on test data.
9. Package model, feature manifest, preprocessing steps, threshold, and metadata.
10. Batch or on-demand score eligible claims.
11. Store immutable prediction metadata and retrain based on a documented trigger.

### Training Data

Isolation Forest should primarily learn from legitimate or predominantly normal transactions. Synthetic anomalies are labels for evaluation and must not become training targets. Exclude the label and all post-outcome fields from features.

### Feature Families

**Raw transaction features**

- amount
- transaction date and time
- expense category
- merchant
- location/country/city
- payment method
- employee identifier
- department
- submitted date
- receipt presence
- line item count
- policy category limit reference

**Derived features**

- amount log transform
- amount Z-score within employee/category history
- rolling 30/90-day employee spend
- employee frequency per merchant/category
- category median and median absolute deviation
- merchant frequency
- transaction count in rolling windows
- weekend or outside-hours indicator
- distance or location deviation if location data is available
- submission delay from transaction date
- receipt and merchant consistency features
- duplicate similarity signals maintained as separate detections, not copied into fraud decisions

### Preprocessing

- validate required fields and ranges
- handle missing values through explicit learned or domain-safe imputers
- winsorize or log-transform amount if supported by validation
- encode low-cardinality categories and location/merchant patterns
- use time-safe grouping statistics
- standardize numeric features
- avoid target-derived and future-derived columns

The exact preprocessing must be serialized and shared with inference.

### Hyperparameter Tuning

Tune a limited set:

- number of estimators
- contamination range
- maximum samples
- maximum features
- random seed

Use a validation set or chronological cross-validation to avoid tuning with test labels. Start with a small reproducible baseline and expand only if metrics improve.

### Threshold Selection

Isolation Forest produces an anomaly score and rank. The system must not represent it as a probability. Select a threshold based on:

- Precision@K
- operational review capacity
- false-positive cost
- recall for evaluation anomalies
- a documented score band

A practical MVP threshold can select the top K percentage or a fixed percentile of the validation distribution, but the selected value must be reviewed and stored with the model.

### Metrics

- **Precision:** fraction of selected anomalies that are known anomalous in evaluation data
- **Recall:** fraction of known anomalies detected
- **F1:** balance of precision and recall
- **False Positive Rate:** fraction of normal transactions incorrectly selected
- **Precision@K:** fraction anomalous among the highest-K ranked transactions
- **PR-AUC:** useful for imbalanced evaluation
- **Score distribution:** compare normal and anomaly groups without overclaiming

Precision@K is especially useful because auditors can only review a limited queue.

### Reproducibility

Record:

- source dataset and data hash
- random seed
- split boundaries
- feature manifest version
- package versions
- model hyperparameters
- threshold
- evaluation report
- artifact checksum

## 7. Data Generation and Dataset Strategy

### Initial Dataset

Begin with approximately **10,000 synthetic transactions**. The sample size is a starting target, not a final scientific requirement. It should cover:

- several departments
- several employee profiles
- representative categories
- ordinary and unusual amounts
- multiple merchants and locations
- normal and suspicious submission patterns

Synthetic data realism can improve with established distributions rather than generated random values.

### Recommended Dataset Schema

| Field | Type | Purpose |
|---|---|---|
| `transaction_id` | string | stable synthetic identifier |
| `employee_id` | string | employee group |
| `department_id` | string | department benchmark |
| `transaction_date` | date/datetime | chronological and seasonality features |
| `submitted_at` | datetime | submission delay |
| `category` | string | policy and category comparison |
| `merchant` | string | merchant frequency and duplicate checks |
| `amount` | decimal | amount and employee/category comparison |
| `currency` | string | normalized transaction value |
| `location` | string | location deviation |
| `payment_method` | string | optional spending behavior |
| `line_item_count` | integer | claim complexity |
| `receipt_available` | boolean | evidence completeness |
| `synthetic_label` | integer | evaluation only |
| `anomaly_type` | string, optional | evaluation taxonomy |

Keep synthetic labels out of model feature tables and application training data unless explicitly isolated for evaluation.

### Generation Plan

1. Generate employee profiles and department distributions.
2. Generate baseline legitimate transactions by category and season.
3. Add employee-specific habits for merchant, amount, location, and frequency.
4. Inject a small set of controlled anomaly patterns:
   - unusually high amount
   - unusual merchant or location
   - high frequency
   - category deviation
   - unusual submission timing
5. Retain labels and anomaly reasons only in an evaluation table or metadata layer.
6. Introduce realistic missing receipt fields and OCR-like text noise only as a separate robustness test.

Do not generate anomalies so obvious that they leak perfectly into the model.

### Chronological Splitting

Use time boundaries rather than random rows:

| Partition | Purpose |
|---|---|
| Training | Learn normal behavior; no evaluation labels used |
| Validation | Tune hyperparameters, threshold, and review capacity |
| Test | One-time final evaluation after threshold is fixed |

A rolling or gap-aware split is preferred if employee histories are evaluated. The final test window must contain later data than validation, and all employee features must use records available by the prediction time.

### Leakage Prevention

Prohibit:

- future transaction aggregates
- labels or anomaly reasons
- claim decision fields
- investigation outcomes
- post-investigation evidence
- global statistics computed with validation/test records

Feature builders must enforce a cut-off timestamp and use only a historical window.

## 8. Rule-Based and Duplicate Detection Strategy

### A. ML Anomaly Detection

ML detects statistical deviation across employee, category, merchant, frequency, amount, and other behavioral features. It produces:

- model/version identifier
- anomaly score
- rank or band
- feature explanations if available
- evaluation-oriented risk label only for UI prioritization

### B. Deterministic Policy Validation

Policy validation must use versioned, explicitly typed rules. Example rules:

- hotel expense limit
- meal expense limit
- transportation expense limit
- category-specific restriction
- event or date restriction
- receipt requirement
- currency or reimbursement restriction

Each finding must include:

- rule identifier
- policy and policy-version identifier
- policy clause citation
- observed value
- rule threshold or condition
- severity
- finding status

Policy findings must remain deterministic and reproducible. Gemini must not calculate policy limits or invent rule conclusions.

### C. Duplicate Detection

The MVP duplicate candidate should combine:

- receipt perceptual/text similarity
- amount difference
- merchant match or normalization
- date proximity
- employee match
- optional currency and category

Use weighted deterministic and explainable signals rather than a single opaque score. Start with exact and near-exact checks:

- normalized merchant and amount
- same employee and date window
- receipt image perceptual hash
- extracted receipt text similarity
- invoice or transaction identifier match

Each candidate must include both parties, signal breakdown, confidence band, and review status.

### Detection Separation

| Type | Question answered | Evidence | Human decision |
|---|---|---|---|
| ML anomaly | Is behavior statistically unusual? | Score, rank, feature context | Auditor investigates |
| Policy validation | Does the claim violate a known rule? | Rule output and clause citation | Auditor validates evidence |
| Duplicate detection | Could this evidence have been submitted before? | Matching signals and candidate records | Auditor confirms/rejects match |

These mechanisms may reinforce or contradict each other. The UI must never collapse them into a single probability.

## 9. RAG and LLM Architecture

### RAG Workflow

1. Administrator uploads a policy document.
2. Backend validates file type, size, malware risk if tooling is available, and document metadata.
3. PyMuPDF extracts text and page boundaries.
4. Extraction output is normalized and quality-checked.
5. Text is chunked by section and page, with overlap.
6. Each chunk is embedded with the selected Sentence Transformers model.
7. Chunk embeddings and metadata are stored with:
   - policy identifier
   - policy version
   - department/category applicability
   - document status
   - page number
   - section heading
   - text
   - ingestion checksum
8. Retrieval performs metadata filtering and similarity search.
9. The backend combines evidence sources:
   - expense fields
   - receipt extraction
   - ML prediction summary
   - policy findings
   - duplicate findings
10. The context builder excludes unrelated or superseded policy versions.
11. Gemini receives a grounded prompt containing retrieved evidence and required response structure.
12. The backend validates citations and evidence references.
13. The response is displayed with page-level citations and a warning if evidence is insufficient.

### Policy Versioning

Policy versions must be immutable after publication. Retrieval must use the effective policy version for the claim date or the explicitly selected review version. The API should return:

- policy ID
- version number
- effective start/end dates
- publication status
- document source
- citation page and section

Superseding a policy must not rewrite historical findings.

### Gemini Integration

Gemini may:

- explain a deterministic finding
- summarize the auditor evidence
- compare claim evidence to retrieved policy clauses
- draft suggested checks for an auditor
- produce a concise cited response

Gemini must not:

- approve or reject a claim
- alter policy rules
- decide that a transaction is fraudulent
- invent supporting evidence
- execute database mutations
- treat a lack of evidence as proof of compliance

Use a server-side prompt and allow no arbitrary system prompt changes from frontend state.

### Hallucination Controls

- retrieve before generating
- require context and citation fields
- set low response temperature
- request structured output
- constrain response to the supplied evidence
- verify cited chunk IDs against retrieved records
- reject unsupported policy clauses
- return insufficient-evidence text when context is weak
- keep logs of prompt and response metadata as permitted

### Insufficient Evidence

The copilot should return a transparent response such as:

- the exact evidence missing
- which policy version could not be retrieved
- which document or receipt fields need review
- the fact that no conclusion was made

It must not fill gaps with general policy assumptions.

### Confidentiality and Privacy

- send only the minimum claim fields needed for the selected question
- redact secrets and authentication data
- consider field allowlisting for Gemini context
- avoid sending unnecessary employee PII
- document Gemini data-processing terms before production use
- redact or restrict LLM logs
- retain conversations only for approved review periods
- never log raw secrets or full document bytes
- provide a PENDING legal/data protection decision before production processing

## 10. Database Design

### Core Entities

| Entity | Purpose |
|---|---|
| `Organization` | Tenant boundary and owner for organization-owned data; the MVP uses one organization |
| `Role` | Employee, Finance Auditor, Administrator |
| `Department` | Organizational grouping owned by an organization |
| `User` | Login identity and profile |
| `UserRole` | Many-to-many role assignment |
| `UserSession` | Opaque server-side session record with hashed session token, expiry, activity, and revocation state |
| `ExpenseCategory` | Expense category owned by an organization |
| `ExpenseClaim` | Claim header and lifecycle, owned by an organization |
| `ExpenseLineItem` | Individual expense item |
| `ExpenseClaimStatusHistory` | Immutable claim status transitions, including previous status, new status, actor, UTC timestamp, and reason |
| `Receipt` | Receipt metadata and processing state; actual receipt files remain in external file storage |
| `Policy` | Logical policy |
| `PolicyVersion` | Immutable policy document/version |
| `PolicyClause` | Searchable policy clause |
| `PolicyAssignment` | Associates policy versions with an organization, department, expense category, or combination of applicable scopes |
| `MLModelArtifact` | Model version metadata |
| `MLPrediction` | Claim-scoring result |
| `DetectionFinding` | Policy, duplicate, or ML finding |
| `PolicyFindingDetail` | Links a policy `DetectionFinding` to supporting `PolicyClause` records |
| `DuplicateCandidate` | Candidate pair between two claims and its explainable signal breakdown |
| `Investigation` | Investigation record for a claim, preserving the policy version applicable at investigation |
| `AuditorDecision` | Append-only auditor decision history and rationale; previous decisions are never overwritten |
| `InvestigationEvidence` | Evidence attached to an investigation |
| `AuditEvent` | Immutable administrative and financial audit events |
| `AIInvestigationSession` | Copilot session |
| `AIMessage` | Copilot prompts/responses/citations |

### Relationship Summary

- `Organization` 1-to-many `Department`, `User`, `ExpenseCategory`, `ExpenseClaim`, `Policy`, `PolicyAssignment`, and `AuditEvent`
- `Department` 1-to-many `User` within the same organization
- `User` many-to-many `Role` through `UserRole`
- `User` 1-to-many `UserSession`
- `User` 1-to-many submitted `ExpenseClaim`; users and claims share the same organization
- `ExpenseClaim` 1-to-many `ExpenseLineItem`
- `ExpenseClaim` 1-to-many `Receipt`
- `ExpenseClaim` 1-to-many `ExpenseClaimStatusHistory`
- `ExpenseCategory` 1-to-many `ExpenseLineItem`
- `Policy` 1-to-many `PolicyVersion`
- `PolicyVersion` 1-to-many `PolicyClause`
- `Organization` 1-to-many `PolicyAssignment`
- `PolicyVersion` 1-to-many `PolicyAssignment`
- `Department` 0-to-many `PolicyAssignment`
- `ExpenseCategory` 0-to-many `PolicyAssignment`
- `ExpenseClaim` 1-to-many `MLPrediction`
- `ExpenseClaim` 1-to-many `DetectionFinding`
- `DetectionFinding` 1-to-many `PolicyFindingDetail` only for policy findings
- `PolicyFindingDetail` many-to-one `PolicyClause`; ML and duplicate findings do not require this relationship
- `ExpenseClaim` 1-to-many `DuplicateCandidate` as `claim_id`
- `ExpenseClaim` 1-to-many `DuplicateCandidate` as `candidate_claim_id`
- `ExpenseClaim` 1-to-one or 1-to-many `Investigation`, depending on reopened investigations
- `Investigation` many-to-one `PolicyVersion` for the version preserved as applicable when the claim is investigated
- `Investigation` 1-to-many `AuditorDecision`
- `Investigation` 1-to-many `InvestigationEvidence`
- `Investigation` 1-to-many `AuditEvent`
- `Investigation` 1-to-many `AIInvestigationSession`
- `AIInvestigationSession` 1-to-many `AIMessage`

### Keys and Constraints

- use UUID/BIGINT primary keys consistently; document the selected key type before implementation
- introduce `Organization` as the organization boundary and store `organization_id` on organization-owned records
- use a database constraint or application seed to maintain one organization for the MVP while leaving future organization expansion possible
- keep `Role` globally defined unless organization-specific role names are later approved
- enforce organization consistency across organization-owned foreign-key relationships, such as user/claim/department/category/policy assignments
- use database constraints for status enums and meaningful ranges
- use foreign keys for all ownership and version relationships
- use unique constraints on role names, department codes, category codes, and immutable policy-version numbers
- store only a cryptographic hash of the opaque session token in `UserSession`; never store the raw token
- include session ID, user ID, hashed session token, created timestamp, expiry timestamp, revocation status, and last-activity timestamp in `UserSession`
- revoke `UserSession` rows on logout and when role or permission changes require existing sessions to be invalidated or revalidated
- use UTC timestamps and enforce expiry/revocation checks during every protected session validation
- use a unique constraint on `(claim_id, candidate_claim_id)` and `CHECK (claim_id <> candidate_claim_id)` on `DuplicateCandidate`
- require `DuplicateCandidate.claim_id` and `DuplicateCandidate.candidate_claim_id` to reference two distinct `ExpenseClaim` records
- use an ordered-pair convention or canonical pair constraint so `A/B` and `B/A` cannot be stored as separate candidates
- make `ExpenseClaimStatusHistory` append-only and require previous status, new status, actor, UTC timestamp, and an optional reason
- make `AuditorDecision` append-only; permit one or more decisions per investigation but never update or delete a previous decision
- require `PolicyAssignment` to identify its organization and optionally target a department and/or expense category
- preserve the policy version selected for an investigation on `Investigation`; do not rely only on the current assignment or mutable policy data
- use effective start/end timestamps on `PolicyAssignment` and resolve the applicable version deterministically for the claim date or investigation date as approved
- require `PolicyFindingDetail` only for policy findings and store no direct `PolicyClause` foreign key on `DetectionFinding`
- use decimal types for money, never floating-point fields
- store claim currency and normalize or preserve original values explicitly
- use UTC timestamps and record submission timezone or local date separately if policy requires
- soft-delete only low-risk configuration records; preserve claims and audit events
- keep actual receipt files outside SQL Server; store receipt metadata, storage path/key, MIME type, file size, processing status, extraction status/error, and SHA-256 hash in `Receipt`
- mark the production receipt file storage technology PENDING

### Indexes

Recommended indexes:

- organization-owned record index on `organization_id` for organization-scoped entities
- user session user and expiry
- user session hashed session token
- user session revocation status and expiry
- claim organization, employee, status, and submitted timestamp
- claim status history claim and timestamp
- claim status history actor and timestamp
- line item claim and category
- receipt claim and SHA-256 hash
- receipt organization, processing status, and timestamp
- finding organization, claim, type, and status
- policy finding detail finding and clause
- prediction organization, claim, and model version
- duplicate candidate ordered claim pair and status
- duplicate candidate first and second claim indexes for query efficiency
- investigation organization, claim, auditor, status, and policy version
- auditor decision investigation and timestamp
- audit event organization, actor, entity, and timestamp
- policy version policy, status, and effective dates
- policy assignment organization, policy version, department, category, and effective dates
- AI session investigation and timestamps
- AI message session and timestamp

### Normalization

Use third normal form for application records. Keep derived model results, policy findings, duplicate candidates, investigations, evidence, and audit records separate. Keep actual receipt files in external file storage and their metadata in SQL Server.

Do not store embeddings as primary application transaction state unless SQL Server vector support is approved; **vector database selection remains PENDING**.
**SQL Server hosting remains PENDING** until the supported instance, licensing, and deployment environment are confirmed.

### Retention

Retention periods are PENDING. Separate retention policy categories should include:

- submitted claims and decisions
- receipt metadata and original receipt files
- model predictions
- duplicate candidates
- investigation evidence
- AI prompts and responses
- system audit events

No deletion should silently remove immutable claim, status-history, or auditor-decision history. Receipt file deletion must be coordinated with SQL Server metadata and documented legal holds. Use documented legal holds and deletion workflows.

### Migration Strategy

- use SQLAlchemy 2.x with SQL Server as the relational application data store
- Alembic revision for every schema change
- forward migrations tested with seed data
- upgrade and downgrade scripts reviewed
- no manual production schema edits
- migration in staged environments before production

## 11. Authentication and Authorization

### Authentication Strategy

The MVP will use email/password authentication:

- passwords will be hashed with **Argon2id**
- password verification and password changes will use the Argon2id parameters approved for the deployment environment
- password reset and account recovery behavior will follow later security hardening
- registration and account provisioning will enforce the administrator-approved role assignment process

Authentication sessions will use **opaque server-side session identifiers**, rather than JWT access and refresh tokens:

- the session token will be random, stored only as a server-side session identifier, and treated as a credential
- FastAPI will store a `UserSession` record containing a session ID, user ID, cryptographic hash of the session token, created and expiry timestamps, revocation status, and last activity timestamp
- session validation will compare the cookie token against the stored hash and require an unexpired, non-revoked session
- logout will revoke the current `UserSession` record
- role or permission changes will revoke existing user sessions or force server-side permission revalidation before the next protected request
- the browser will receive the opaque identifier through a secure, HttpOnly, appropriately scoped cookie
- production cookies will use `Secure` and an appropriate `SameSite` setting
- FastAPI will validate the server-side session on every protected request
- logout and role/permission changes will invalidate the server-side session promptly
- session expiration and rotation will be enforced by the backend

Because the browser sends a credential cookie, state-changing endpoints will use signed double-submit CSRF protection. `GET /auth/csrf` issues a signed token in a JavaScript-readable CSRF cookie and response body; the frontend holds the token in memory and sends it in the configured CSRF header. The server verifies the cookie/header match, signature, age, and binding to the current opaque session token. The signing secret is environment-provided and must not be committed. CSRF controls cover login-sensitive and authenticated operations, including registration, login, logout, claim submissions, decisions, role changes, policy uploads, and profile changes.

### Authorization Enforcement

FastAPI is the mandatory authorization boundary. Every protected endpoint must enforce all applicable checks:

1. an authenticated server-side session exists
2. the user has the required role: Employee, Finance Auditor, or Administrator
3. the requested resource belongs to the authorized user or investigation scope
4. the user's organization and department/access scope permit the operation
5. the operation is allowed in the current claim, policy, or investigation status

Examples of required scope checks include:

- an Employee may submit and view only their own claims
- a Finance Auditor may access investigation queues and workspaces only within their assigned organization and department/access scope
- an Administrator may manage users, roles, policies, categories, and system configuration within the authorized organization
- Auditor decisions and evidence changes must require Finance Auditor access and any approved investigation scope

Role checks must not rely on values that are only accepted from the frontend. Backend dependencies and resource-level authorization checks must independently validate roles and object ownership.

### Frontend Route Protection

React Router route protection and role-specific navigation will improve the user experience and hide unauthorized actions. Frontend route protection is not an authorization control:

- direct API requests must still be rejected by FastAPI
- missing, expired, or invalid sessions must be rejected server-side
- insufficient role or resource scope must result in an authorization denial
- frontend route changes must never grant backend access

### Google OAuth

Google OAuth remains an optional future enhancement. It is not part of the MVP authentication decision.

If OAuth is added later, implementation must define:

- account-linking behavior
- invitation or JIT provisioning policy
- secure callback validation
- role assignment by an authorized administrator
- session creation using the same opaque server-side session model

OAuth does not replace backend authentication or authorization enforcement.

### Deferred Authentication Operations

Detailed authentication-event logging, advanced security monitoring, and the System Audit Logs UI are deferred to later development stages. The MVP may record only essential application audit events required for authentication and authorization behavior; comprehensive login, failed-login, refresh/session, role-change, and suspicious-session monitoring is not part of the current implementation scope.

### Phase 2 Implementation Status

The authentication vertical slice is implemented and verified against SQL Server. The initial Alembic migration creates the organization, role, user, user-role, and user-session tables and seeds the single-company organization and three MVP roles. FastAPI provides `GET /auth/csrf`, `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`, and `GET /auth/me`; controlled privileged-role provisioning is performed through the local CLI. Live verification confirmed pending-registration behavior, Argon2id login, server-side opaque sessions with hash-only persistence, role-change session revocation, and logout. Domain-specific resource ownership and investigation-scope checks will be implemented with their respective domain endpoints.

## 12. API Architecture

### API Conventions

- REST-style JSON resources
- Pydantic request/response models
- UTC ISO 8601 timestamps
- server-side pagination and filtering
- stable error response shape
- request IDs for traceability
- no sensitive values in error details

### Proposed Endpoints

#### Authentication

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/auth/csrf` | Issue a signed CSRF token for browser requests |
| POST | `/auth/register` | Register an employee with Pending status |
| POST | `/auth/login` | Verify credentials and create an opaque server-side session |
| POST | `/auth/logout` | Revoke the current session |
| GET | `/auth/me` | Return the authenticated user's profile and roles |

#### Employee Claims

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/claims` | Paginated own claims |
| POST | `/claims` | Submit claim |
| GET | `/claims/{claim_id}` | Own claim detail |
| POST | `/claims/{claim_id}/receipts` | Upload evidence |
| DELETE | `/claims/{claim_id}/receipts/{receipt_id}` | Remove draft evidence only |

#### Auditor Investigations

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/auditor/dashboard` | Summary metrics |
| GET | `/investigations/queue` | Investigation queue |
| GET | `/investigations/{claim_id}` | Investigation workspace |
| POST | `/investigations/{claim_id}/evidence` | Add evidence |
| POST | `/investigations/{claim_id}/decisions` | Record auditor decision |
| GET | `/investigations/history` | Investigation history |

#### Detection and Analytics

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/claims/{claim_id}/score` | Trigger or retrieve ML result |
| GET | `/claims/{claim_id}/findings` | Policy and duplicate findings |
| GET | `/analytics/summary` | Role-authorized analytics |
| GET | `/analytics/reports/{report_id}` | Generated report data |

#### Policy and RAG

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/policies` | Policy list |
| POST | `/admin/policies` | Create policy |
| POST | `/admin/policies/{policy_id}/versions` | Upload version |
| POST | `/admin/policies/{policy_id}/versions/{version_id}/publish` | Publish version |
| GET | `/policies/{policy_id}/versions` | Version history |
| GET | `/policies/{policy_id}/versions/{version_id}/clauses` | Clause explorer |
| POST | `/investigations/{claim_id}/copilot/messages` | Evidence-grounded copilot message |

#### Administration

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/admin/users` | User list |
| PATCH | `/admin/users/{user_id}` | Update profile/status |
| PUT | `/admin/users/{user_id}/roles` | Replace authorized role assignment |
| GET | `/admin/categories` | Category configuration |
| PUT | `/admin/categories/{category_id}` | Update category |

`GET /admin/audit-events` is deferred to a later stage and must not be implemented in the MVP.

### API Authorization Rules

- Employee endpoints for claim submission and claim detail must verify claim ownership for the authenticated Employee
- Finance Auditor endpoints must verify auditor role/permissions and access to the assigned organization, department, investigation, and relevant evidence
- Administrator endpoints must verify Administrator role/permissions for user, role, policy, category, and system configuration operations
- all protected endpoints must verify the FastAPI server-side session, role, organization/access scope, and resource authorization
- role changes must revoke existing `UserSession` records or force server-side permission revalidation on subsequent protected requests

Exact endpoint names may be adjusted during frontend/backend contract review.

## 13. Development Roadmap

The detailed roadmap is in [DEVELOPMENT_ROADMAP.md](./DEVELOPMENT_ROADMAP.md).

Recommended implementation order:

1. Requirements and architecture
2. Frontend shell and mock data
3. Database schema and migrations
4. Authentication and RBAC
5. Employee claim and document ingestion foundation
6. ML pipeline and inference contract
7. Policy and duplicate detection
8. Policy ingestion and RAG
9. Gemini copilot
10. Frontend/backend integration
11. Testing and deployment

Database foundation may begin alongside the frontend shell after contracts are stable. Policy and RAG should follow the claim and finding model rather than precede it.

## 14. Testing Strategy

### Frontend Testing

- component tests for claim form and investigation panels
- routing tests for role restrictions
- mock repository tests
- API state and error handling tests
- accessibility checks for navigation and forms
- responsive layout checks

### Backend Testing

- Pydantic/API validation tests
- authorization matrix tests for every role
- object ownership tests
- SQLAlchemy repository and transaction tests
- Alembic upgrade and downgrade tests
- receipt upload validation tests
- policy rule engine tests
- duplicate candidate tests
- audit event tests

### ML Testing

- split integrity and chronological leakage tests
- feature manifest parity tests
- preprocessing and missing-value tests
- artifact loading tests
- threshold and ranking tests
- synthetic evaluation report
- sensitivity to employee/category histograms

### RAG Testing

- extraction and chunk boundary tests
- policy-version isolation tests
- citation accuracy tests
- insufficient-evidence cases
- retrieval relevance evaluation set
- prompt injection or document instruction tests
- hallucination spot checks

### Security Testing

- opaque-session creation, validation, expiration, logout, and revocation tests
- role escalation attempts
- cross-user claim access attempts
- upload type/size/path validation
- secret scanning
- dependency vulnerability review
- SQL injection prevention through ORM/bound parameters
- prompt and document trust boundary tests
- audit log tampering/immutability checks

### Performance and Resilience

- API endpoint load testing
- SQL query performance review
- receipt processing timeout tests
- Gemini timeout and fallback tests
- model loading and inference latency tests
- paginated retrieval tests

## 15. Technical Risks and Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| Synthetic data is not realistic | Poor ML model behavior | Generate employee profiles, seasonality, category distributions, and controlled anomaly types; document synthetic limitations |
| Isolation Forest false positives | Auditor fatigue | Precision@K, threshold tuning, confidence bands, human review, and model monitoring |
| Historical leakage | Artificially high evaluation metrics | Chronological splits, cut-off timestamp, feature history manifests, and split-integrity tests |
| Receipt extraction errors | Incorrect policy evidence | Preserve originals, store extraction confidence, allow manual correction, and use OCR only when needed |
| Policy version inconsistency | Wrong clauses or findings | Immutable versions, effective dates, versioned finding outputs, and publication workflow |
| RAG retrieval quality | Irrelevant context | Metadata filtering, chunking tests, evaluation set, reranking if measured necessary, and retrieval diagnostics |
| LLM hallucination | Unsupported policy explanations | Grounding, citation verification, low temperature, insufficient-evidence response |
| Duplicate false matches | Incorrect candidate pair | Weighted explainable signals, candidate review state, and manual confirmation |
| RBAC mistakes | Unauthorized access or data exposure | Server-side permission tests, object ownership checks, least privilege |
| SQL schema churn | Migration and API instability | Alembic baseline, contract review, staged migrations |
| API integration drift | Frontend/backend mismatch | Shared TypeScript/Pydantic contract expectations and integration tests |
| Poor performance | Slow uploads/inference/retrieval | Async boundaries, indexes, pagination, caching, and targeted worker separation |
| Financial PII/privacy exposure | Regulatory and trust risk | Allowlisted LLM context, retention policy, encryption at rest/in transit, audit logs, and PENDING legal approval |
| Gemini availability/cost | Copilot outages or excess cost | Timeouts, retry bounds, degraded response, usage limits, and clear provider status |
| Model drift | Declining detection quality | Store predictions and evidence, monitor score distributions, retrain on approved data |

## 16. Your Recommendations and Alternative Approaches

### Recommendation Summary

| Decision | Recommendation | Alternatives considered |
|---|---|---|
| Frontend | React/Vite/TypeScript | Next.js is unnecessary for this SPA |
| Backend | Modular FastAPI monolith | Microservices add unnecessary deployment complexity |
| ML baseline | Isolation Forest | LOF or supervised models require different data assumptions |
| Embeddings | Sentence Transformers | External embedding API is more costly and less controllable initially |
| Vector search | PENDING, prototype small first | pgvector/MSSQL/managed vector is valid after scale requirements |
| Authentication | Opaque server-side session with HttpOnly, Secure cookie | JWT access/refresh-token design and external IdP |
| OAuth | Optional Google integration | Email/password is sufficient for MVP |
| Worker layer | Deferred until required | Celery/queue should not block initial implementation |
| Architecture style | Modular monolith | Separate ML/RAG services too early for the MVP |

### Alternative Authentication Approach

JWT access and refresh tokens are not selected for the MVP. The opaque server-side session approach provides direct logout and role-change invalidation. A different authentication mechanism may be reconsidered only after concrete API or deployment requirements justify it.

### Alternative Vector Store Approach

For a small MVP, evaluate a local or lightweight vector store. SQL Server-native vector support may simplify storage if supported by the chosen SQL Server version. The team must verify version support and operational constraints. Do not assume a managed vector database is required.

### Alternative ML Approach

Isolation Forest is the correct baseline for the first unsupervised implementation. Supervised classifiers should be introduced only after sufficient verified labels and a clear approved target, not as a replacement for policy and duplicate findings.

## 17. Unresolved Questions and Assumptions

Items below are unresolved and must not be silently finalized.

| ID | Topic | Current Decision | Concern / Doubt | Recommended Strategy | Priority |
|---|---|---|---|---:|---|
| UQ-01 | SQL Server hosting | PENDING | SQL Server availability, version, license, and connection environment are unknown | Confirm hosting and version before choosing schemas/vector features | Critical |
| UQ-02 | Session storage scale | FINAL: opaque server-side sessions | Session-record growth, expiry cleanup, concurrent server behavior, and session limits need implementation decisions | Store hashed-token `UserSession` records in SQL Server and define expiration cleanup and session limits during implementation | High |
| UQ-03 | Identity provider | FINAL: email/password for MVP; Google OAuth is optional future | OAuth account linking and provisioning are deferred | Do not implement OAuth in MVP; define account-linking and role provisioning if OAuth is enabled later | Medium |
| UQ-04 | Policy authority | PENDING | Who publishes, approves, and withdraws policies | Require administrator upload plus designated policy approver workflow before production | Critical |
| UQ-05 | Policy effective-date semantics | PENDING | Which version applies to submitted or incurred expenses | Recommend expense transaction date for historical validation; document override behavior | Critical |
| UQ-06 | Data retention | PENDING | Financial, evidence, and AI conversation retention requirements are unknown | Define claim, receipt, model, copilot, and audit log schedules before production | Critical |
| UQ-07 | Gemini data-processing constraints | PENDING | Employee financial PII may not be permitted in external LLM context | Obtain written approval, define allowlist/redaction, and implement provider controls | Critical |
| UQ-08 | Vector database | PENDING | Managed vector search may be unnecessary for initial scale | Prototype a lightweight option and measure retrieval quality/load | Medium |
| UQ-09 | Synthetic dataset scope | PENDING | Exact business distributions and anomaly mix are unspecified | Generate 10,000 transactions with documented profiles and evaluation labels | High |
| UQ-10 | Public dataset use | PENDING | Public dataset licensing and transfer to expense schema are uncertain | Use synthetic MVP first; verify license and schema mapping before external data | Medium |
| UQ-11 | Receipt volume and file limits | PENDING | Upload size, file count, and storage backend affect architecture | Set limits and storage interface before implementation | High |
| UQ-12 | OCR requirements | PENDING | It is unknown whether receipts are scanned or text-bearing PDFs | Add OCR only after extraction quality baseline identifies need | Medium |
| UQ-13 | ML threshold and review capacity | PENDING | Top-K or percentile threshold depends on auditor capacity | Define review SLA and tune Precision@K on validation data | High |
| UQ-14 | Duplicate match threshold | PENDING | False-match tolerance is unspecified | Define a candidate and confirmed-match workflow with explainable weighted signals | High |
| UQ-15 | Investigator scope | PENDING | Auditors may need department or regional restrictions | Add department/scope authorization before exposing queue data | High |
| UQ-16 | Report requirements | PENDING | Required report formats and metrics are unspecified | Defer generation details; define MVP dashboard metrics and export format | Medium |
| UQ-17 | Currency and exchange rates | PENDING | Claims may use a single or multiple currencies | Set policy currency rules and normalized amount strategy before submission API | High |
| UQ-18 | Primary key and ID format | PENDING | UUID versus BIGINT affects API and database design | Choose BIGINT for SQL Server simplicity or UUID for distributed-safe IDs based on deployment | Low |
| UQ-19 | Department and multi-tenancy | PENDING | A single organization versus multiple tenants is unclear | Prototype as department-scoped MVP; do not add tenant tables until required | High |
| UQ-20 | Production deployment target | PENDING | Docker host, cloud provider, TLS, and secret store are unknown | Document deployment target and use environment variables until a managed secret service is approved | High |
| UQ-21 | Audit log immutability | PENDING | Whether append-only behavior is a strict compliance requirement | Implement append-only application semantics and database restrictions once policy is approved | High |
| UQ-22 | AI conversation retention | PENDING | PII and prompt/response history policy is unknown | Do not persist full prompts until retention and redaction decisions are approved | High |

## Clear Doubt and Strategy Report

The table above is the dedicated unresolved-issue report. `PENDING` entries must be resolved before the listed implementation stage.

## Architecture Decision Records

### ADR-01: Modular Monolith

**Status:** Proposed

Use one FastAPI application with modular domains. It reduces deployment and testing complexity for the MVP. ML, RAG, document processing, and policy logic may be separated into packages but not independent services until measured requirements justify it.

### ADR-02: Isolation Forest Baseline

**Status:** Proposed

Isolation Forest is the unsupervised baseline and must provide ranks/scores, not fraud probabilities. Deterministic policy and duplicate findings remain separate.

### ADR-03: Gemini as Grounded Copilot

**Status:** Proposed

Gemini is allowed only to explain and structure evidence supplied by FastAPI and RAG. It has no approval, rejection, mutation, or independent policy authority.

### ADR-04: SQL Server as Operational Data Store

**Status:** Finalized conditionally

SQL Server is adopted if the environment can provide a supported, licensed or approved instance. SQL Server hosting remains PENDING.

### ADR-05: Frontend-First with Mock Data

**Status:** Finalized

Frontend screens and mock repositories should be established first, with HTTP repositories designed behind the same contracts. Backend implementation follows stable UI workflows.
