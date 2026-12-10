# GFT-OAMS — PostgreSQL Logical Database Schema

**Phase:** 02 — System Architecture and Database Design  
**Version:** 1.0 (Draft)  
**Database:** PostgreSQL  
**Status:** Logical schema baseline for technical review

---

## 1. Purpose

This document defines the logical relational database design for GFT-OAMS.

The database must support:
- Government file registration.
- Organizational hierarchy.
- User identity and authorization.
- File custody and movement history.
- Assignments and workflow actions.
- Decisions and document versions.
- SLA monitoring.
- Audit and file access history.
- Notifications.

This is a logical design, not an approved production migration. Physical implementation requires review and testing.

## 2. Database Design Principles

1. PostgreSQL is the authoritative transactional database.
2. UUID primary keys are used for major entities.
3. Foreign keys enforce referential integrity.
4. Unique constraints protect file numbers and account identifiers.
5. Timestamps are stored as `TIMESTAMPTZ` in UTC.
6. Nepal local time is used for display through `Asia/Kathmandu`.
7. Historical movement and audit records are append-only.
8. File access is checked at organization and individual-file level.
9. Sensitive data must not be exposed through unrestricted queries.
10. Database migrations are version-controlled using Alembic.

## 3. Naming and Data Type Standards

| Data | PostgreSQL type |
|---|---|
| Primary identifier | UUID |
| Name / code | VARCHAR |
| Description / remarks | TEXT |
| Date | DATE |
| Event timestamp | TIMESTAMPTZ |
| Boolean flag | BOOLEAN |
| Count / sequence | BIGINT or INTEGER |
| Structured metadata | JSONB |
| Document checksum | VARCHAR |
| Monetary value, if required | NUMERIC |

Use `gen_random_uuid()` for UUID generation where supported by the selected PostgreSQL version.

## 4. Logical Table Inventory

### Identity and authorization

| Table | Purpose |
|---|---|
| users | User accounts |
| roles | Authorization roles |
| permissions | Permission definitions |
| user_roles | User-role mapping |
| role_permissions | Role-permission mapping |

### Organization

| Table | Purpose |
|---|---|
| organizations | Ministry and subordinate units |
| positions | Official positions |
| user_position_assignments | Time-bound position assignments |

### File registry and workflow

| Table | Purpose |
|---|---|
| file_categories | File categories |
| files | Main file record |
| file_movements | Dispatch and receipt history |
| file_assignments | Work assignment history |
| workflow_actions | Remarks and workflow activities |
| decisions | Formal decisions |

### Documents and SLA

| Table | Purpose |
|---|---|
| documents | Document metadata |
| document_versions | Document version history |
| sla_policies | Processing-time policies |
| working_calendars | Office calendars |
| holidays | Public and approved office holidays |
| file_holds | Authorized SLA hold periods |

### Audit and notifications

| Table | Purpose |
|---|---|
| audit_events | Protected system event history |
| file_access_logs | File access records |
| notifications | User notifications |

## 5. Table Specifications

### 5.1 organizations

| Column | Type | Constraint |
|---|---|---|
| id | UUID | PK |
| parent_id | UUID | FK organizations.id, nullable |
| code | VARCHAR(50) | UNIQUE, NOT NULL |
| name | VARCHAR(200) | NOT NULL |
| organization_type | VARCHAR(50) | NOT NULL |
| is_active | BOOLEAN | NOT NULL, default TRUE |
| created_at | TIMESTAMPTZ | NOT NULL |

The hierarchy represents the ministry and its departments, divisions, directorates, branches, and sections.

An organization must not be its own parent. Circular hierarchy must be prevented through application validation or database-supported hierarchy validation.

### 5.2 users

| Column | Type | Constraint |
|---|---|---|
| id | UUID | PK |
| username | VARCHAR(100) | UNIQUE, NOT NULL |
| full_name | VARCHAR(200) | NOT NULL |
| email | VARCHAR(255) | UNIQUE, nullable |
| password_hash | TEXT | NOT NULL for local authentication |
| account_status | VARCHAR(30) | NOT NULL |
| last_login_at | TIMESTAMPTZ | nullable |
| created_at | TIMESTAMPTZ | NOT NULL |
| updated_at | TIMESTAMPTZ | NOT NULL |

Password values must never be stored in plain text. External identity providers may require a different authentication identifier model.

### 5.3 roles and permissions

**roles**

- id UUID PRIMARY KEY
- name VARCHAR(100) UNIQUE NOT NULL
- description TEXT
- is_active BOOLEAN NOT NULL DEFAULT TRUE

**permissions**

- id UUID PRIMARY KEY
- code VARCHAR(150) UNIQUE NOT NULL
- description TEXT

**user_roles**

- user_id UUID REFERENCES users(id)
- role_id UUID REFERENCES roles(id)
- assigned_by UUID REFERENCES users(id)
- assigned_at TIMESTAMPTZ NOT NULL
- PRIMARY KEY (user_id, role_id)

**role_permissions**

- role_id UUID REFERENCES roles(id)
- permission_id UUID REFERENCES permissions(id)
- PRIMARY KEY (role_id, permission_id)

Role membership alone must not grant unrestricted access to every government file. Organization scope and file-level authorization are also required.

### 5.4 positions and user_position_assignments

**positions**

- id UUID PRIMARY KEY
- organization_id UUID REFERENCES organizations(id)
- position_code VARCHAR(50) NOT NULL
- title VARCHAR(200) NOT NULL
- is_active BOOLEAN NOT NULL DEFAULT TRUE
- UNIQUE (organization_id, position_code)

**user_position_assignments**

- id UUID PRIMARY KEY
- user_id UUID REFERENCES users(id)
- position_id UUID REFERENCES positions(id)
- effective_from TIMESTAMPTZ NOT NULL
- effective_to TIMESTAMPTZ NULL
- assigned_by UUID REFERENCES users(id)
- created_at TIMESTAMPTZ NOT NULL

Effective dates preserve historical organizational responsibility when officials are transferred.

### 5.5 file_categories

- id UUID PRIMARY KEY
- code VARCHAR(50) UNIQUE NOT NULL
- name VARCHAR(150) NOT NULL
- description TEXT
- is_active BOOLEAN NOT NULL DEFAULT TRUE

### 5.6 files

| Column | Type | Constraint |
|---|---|---|
| id | UUID | PK |
| file_number | VARCHAR(100) | UNIQUE, NOT NULL |
| subject | VARCHAR(500) | NOT NULL |
| description | TEXT | nullable |
| category_id | UUID | FK file_categories.id |
| registered_by | UUID | FK users.id |
| registering_organization_id | UUID | FK organizations.id |
| priority | VARCHAR(30) | NOT NULL |
| confidentiality | VARCHAR(30) | NOT NULL |
| current_status | VARCHAR(40) | NOT NULL |
| registered_at | TIMESTAMPTZ | NOT NULL |
| closed_at | TIMESTAMPTZ | nullable |
| created_at | TIMESTAMPTZ | NOT NULL |
| updated_at | TIMESTAMPTZ | NOT NULL |

Business rules:
- File number must be unique.
- File registration must be transactional.
- File number generation must be concurrency-safe.
- Closed files must preserve their historical records.
- Confidentiality values must follow an approved ministry classification policy.

The current status is a convenient projection of the workflow. It must remain consistent with recorded events.

### 5.7 file_movements

| Column | Type | Constraint |
|---|---|---|
| id | UUID | PK |
| file_id | UUID | FK files.id, NOT NULL |
| sender_user_id | UUID | FK users.id |
| recipient_user_id | UUID | FK users.id |
| from_organization_id | UUID | FK organizations.id |
| to_organization_id | UUID | FK organizations.id |
| dispatched_at | TIMESTAMPTZ | nullable |
| received_at | TIMESTAMPTZ | nullable |
| movement_status | VARCHAR(30) | NOT NULL |
| instructions | TEXT | nullable |
| created_at | TIMESTAMPTZ | NOT NULL |

Rules:
- Dispatch and receipt are separate lifecycle events.
- A dispatch does not mean that the recipient has received the file.
- Receipt must not precede dispatch.
- Movement records must not be silently overwritten.
- Corrections must be represented through authorized correction events with an audit trail.
- Recipient may be an institutional endpoint rather than an individual; if required, a separate recipient endpoint entity must be introduced.

### 5.8 file_assignments

- id UUID PRIMARY KEY
- file_id UUID REFERENCES files(id)
- assigned_to_user_id UUID REFERENCES users(id)
- assigned_by_user_id UUID REFERENCES users(id)
- assigned_at TIMESTAMPTZ NOT NULL
- due_at TIMESTAMPTZ
- completed_at TIMESTAMPTZ
- assignment_status VARCHAR(30) NOT NULL
- assignment_instructions TEXT

Assignments represent responsibility for work. They do not automatically establish physical or electronic custody of the file.

### 5.9 workflow_actions

- id UUID PRIMARY KEY
- file_id UUID REFERENCES files(id)
- actor_user_id UUID REFERENCES users(id)
- action_type VARCHAR(50) NOT NULL
- remarks TEXT
- action_at TIMESTAMPTZ NOT NULL
- correlation_id UUID

Examples include:
- RECEIVED
- ASSIGNED
- REMARK_ADDED
- RECOMMENDED
- RETURNED
- APPROVED
- REJECTED
- CLOSED

Only authorized action types and transitions may be recorded.

### 5.10 decisions

- id UUID PRIMARY KEY
- file_id UUID REFERENCES files(id)
- decision_maker_id UUID REFERENCES users(id)
- decision_type VARCHAR(40) NOT NULL
- decision_text TEXT NOT NULL
- decided_at TIMESTAMPTZ NOT NULL
- reference_number VARCHAR(100)

A decision must be attributable to an authorized official. Digital signature and multi-signatory requirements require a separate approved design.

### 5.11 documents and document_versions

**documents**

- id UUID PRIMARY KEY
- file_id UUID REFERENCES files(id)
- uploaded_by UUID REFERENCES users(id)
- document_name VARCHAR(255) NOT NULL
- storage_key TEXT NOT NULL
- mime_type VARCHAR(150)
- file_size_bytes BIGINT
- uploaded_at TIMESTAMPTZ NOT NULL
- document_status VARCHAR(30) NOT NULL

**document_versions**

- id UUID PRIMARY KEY
- document_id UUID REFERENCES documents(id)
- version_number INTEGER NOT NULL
- storage_key TEXT NOT NULL
- checksum VARCHAR(128) NOT NULL
- created_at TIMESTAMPTZ NOT NULL
- created_by UUID REFERENCES users(id)
- UNIQUE (document_id, version_number)

Binary documents remain in private object storage. Database records contain metadata and storage identifiers, not public access URLs.

### 5.12 sla_policies

- id UUID PRIMARY KEY
- name VARCHAR(150) NOT NULL
- target_working_days INTEGER NOT NULL
- applicable_action VARCHAR(50)
- is_active BOOLEAN NOT NULL DEFAULT TRUE
- effective_from DATE NOT NULL
- effective_to DATE

SLA policy changes must preserve historical applicability. A change in policy must not silently recalculate previously approved results.

### 5.13 working_calendars and holidays

**working_calendars**

- id UUID PRIMARY KEY
- name VARCHAR(150) NOT NULL
- timezone VARCHAR(60) NOT NULL DEFAULT 'Asia/Kathmandu'
- working_days JSONB NOT NULL
- is_active BOOLEAN NOT NULL DEFAULT TRUE

**holidays**

- id UUID PRIMARY KEY
- calendar_id UUID REFERENCES working_calendars(id)
- holiday_date DATE NOT NULL
- description VARCHAR(255)
- UNIQUE (calendar_id, holiday_date)

Approved government working calendars must be maintained by authorized administrators.

### 5.14 file_holds

- id UUID PRIMARY KEY
- file_id UUID REFERENCES files(id)
- approved_by UUID REFERENCES users(id)
- hold_started_at TIMESTAMPTZ NOT NULL
- hold_ended_at TIMESTAMPTZ
- reason TEXT NOT NULL
- created_at TIMESTAMPTZ NOT NULL

Only authorized holds may affect SLA calculations. Each hold must retain approval and reason information.

### 5.15 audit_events

- id UUID PRIMARY KEY
- actor_user_id UUID REFERENCES users(id)
- file_id UUID REFERENCES files(id)
- event_type VARCHAR(100) NOT NULL
- occurred_at TIMESTAMPTZ NOT NULL
- correlation_id UUID
- metadata JSONB
- source_ip INET

Audit records must be protected through restricted database privileges, append-only application behavior, and controlled archival. Database administrators and privileged operators must also be subject to independent monitoring.

### 5.16 file_access_logs

- id UUID PRIMARY KEY
- user_id UUID REFERENCES users(id)
- file_id UUID REFERENCES files(id)
- access_type VARCHAR(40) NOT NULL
- accessed_at TIMESTAMPTZ NOT NULL
- source_ip INET

Access events may include view, download, print, and export. Logging must not unnecessarily store document contents or secrets.

### 5.17 notifications

- id UUID PRIMARY KEY
- recipient_user_id UUID REFERENCES users(id)
- notification_type VARCHAR(50) NOT NULL
- message TEXT NOT NULL
- related_file_id UUID REFERENCES files(id)
- created_at TIMESTAMPTZ NOT NULL
- read_at TIMESTAMPTZ
- delivery_status VARCHAR(30)

Notifications are not authoritative workflow records. Redis may support delivery queues, while PostgreSQL stores durable notification records.

## 6. Key Relationships

1. One organization may contain multiple subordinate organizations.
2. One organization may define multiple positions.
3. A user may have historical position assignments.
4. A user may hold multiple roles.
5. One role may have multiple permissions.
6. One file has one registration record and many movement events.
7. One file may have many assignments and workflow actions.
8. One file may have multiple decisions and documents.
9. One document may have multiple versions.
10. One file may have multiple SLA holds.
11. One file may generate multiple audit and access events.

## 7. Indexing Strategy

Recommended initial indexes:

| Table | Index |
|---|---|
| files | UNIQUE(file_number) |
| files | (current_status, registered_at) |
| files | (registering_organization_id, current_status) |
| files | (category_id, registered_at) |
| file_movements | (file_id, dispatched_at DESC) |
| file_movements | (recipient_user_id, received_at) |
| file_assignments | (assigned_to_user_id, assignment_status, due_at) |
| workflow_actions | (file_id, action_at DESC) |
| documents | (file_id, uploaded_at DESC) |
| audit_events | (file_id, occurred_at DESC) |
| audit_events | (actor_user_id, occurred_at DESC) |
| file_access_logs | (file_id, accessed_at DESC) |
| notifications | (recipient_user_id, read_at, created_at DESC) |

Indexes must be validated with real query patterns and `EXPLAIN ANALYZE`. Avoid excessive indexes that slow down writes.

## 8. Transaction and Consistency Requirements

### File registration
- Generate a unique file number.
- Create the file record.
- Record the registration audit event.
- Commit all required records in one transaction.

### File dispatch
- Validate the current custodian and authorized sender.
- Record the dispatch event.
- Update the current custody projection.
- Record the audit event.
- Commit atomically.

### File receipt
- Validate the pending dispatch and authorized recipient.
- Record receipt separately.
- Update current custody only after valid receipt.
- Record the audit event.
- Commit atomically.

### Decision
- Validate role and workflow authority.
- Record the decision and workflow event.
- Preserve the original decision history.
- Record the audit event.

## 9. Append-Only and Audit Protection

For file_movements and audit_events:
- Do not expose ordinary update or delete endpoints.
- Restrict database UPDATE and DELETE privileges.
- Use database triggers or controlled procedures where appropriate.
- Record corrections as new events instead of overwriting history.
- Protect backups and exported audit records.
- Consider cryptographic integrity verification and external protected log archival.

No single database permission model can prevent every privileged administrator from tampering. Production controls must include separation of duties and independent monitoring.

## 10. Data Access and Confidentiality

Authorization must combine:
1. User identity.
2. Assigned role and permissions.
3. Active organizational position.
4. Organization scope.
5. File confidentiality classification.
6. Explicit file-level access grants where applicable.

Consider PostgreSQL Row-Level Security (RLS) as an additional defense. RLS must be tested carefully with connection pooling and transaction-scoped user context. It does not replace application authorization.

## 11. Retention and Archival

Retention periods must be approved under applicable government records policies.

The schema must support:
- Active files.
- Closed files.
- Archived files.
- Legal holds.
- Retention review.
- Authorized disposal with documented approval.

Do not automatically delete official records merely because a file is closed.

## 12. Open Design Questions

Before physical SQL implementation, confirm:
1. Official file-number format and sequence rules.
2. Whether one movement may have multiple recipients.
3. Whether institutional inboxes need separate entities.
4. Whether custody and work assignment require independent state machines.
5. Whether files need explicit access-grant tables.
6. Whether decisions require multiple signatories.
7. Approved confidentiality classification values.
8. Official retention and archival rules.
9. Required audit retention and integrity controls.
10. Expected daily movement and document volume.

---

**Document status:** Draft logical database schema. Requires technical review, security review, and ministry stakeholder approval before production implementation.
