# GFT-OAMS — Conceptual Entity Relationship Diagram

**Phase:** 02 — System Architecture and Database Design  
**Version:** 1.0 (Draft)  
**Database target:** PostgreSQL

---

## 1. Purpose

This document defines the conceptual entities and relationships required for government file registration, organizational ownership, file movement, workflow, document management, SLA monitoring, and auditability.

This is a conceptual model. Physical table names, data types, indexes, constraints, and migration scripts will be specified in the logical and physical database design.

## 2. Entity Groups

| Group | Entities |
|---|---|
| Identity | users, roles, permissions, user_roles |
| Organization | organizations, positions, user_position_assignments |
| Registry | files, file_categories |
| Movement | file_movements |
| Workflow | file_assignments, workflow_actions, decisions |
| Documents | documents, document_versions |
| SLA | sla_policies, working_calendars, holidays, file_holds |
| Audit | audit_events, file_access_logs |
| Notifications | notifications |

## 3. Identity and Organization ERD

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ ORGANIZATIONS : contains
    ORGANIZATIONS ||--o{ POSITIONS : defines
    USERS ||--o{ USER_POSITION_ASSIGNMENTS : has
    POSITIONS ||--o{ USER_POSITION_ASSIGNMENTS : assigned_to
    USERS ||--o{ USER_ROLES : receives
    ROLES ||--o{ USER_ROLES : assigned
    ROLES ||--o{ ROLE_PERMISSIONS : contains
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : granted

    ORGANIZATIONS {
        uuid id PK
        uuid parent_id FK
        string name
        string code
        string organization_type
        boolean is_active
    }

    USERS {
        uuid id PK
        string username UK
        string full_name
        string email
        string password_hash
        string account_status
        datetime created_at
    }

    POSITIONS {
        uuid id PK
        uuid organization_id FK
        string title
        string position_code
        boolean is_active
    }

    USER_POSITION_ASSIGNMENTS {
        uuid id PK
        uuid user_id FK
        uuid position_id FK
        datetime effective_from
        datetime effective_to
    }

    ROLES {
        uuid id PK
        string name UK
        string description
    }

    USER_ROLES {
        uuid user_id FK
        uuid role_id FK
        datetime assigned_at
    }

    PERMISSIONS {
        uuid id PK
        string code UK
        string description
    }

    ROLE_PERMISSIONS {
        uuid role_id FK
        uuid permission_id FK
    }
```

## 4. File Registry and Movement ERD

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ FILES : registers
    USERS ||--o{ FILES : registers
    FILE_CATEGORIES ||--o{ FILES : classifies
    FILES ||--o{ FILE_MOVEMENTS : has
    USERS ||--o{ FILE_MOVEMENTS : dispatches
    USERS ||--o{ FILE_MOVEMENTS : receives

    FILE_CATEGORIES {
        uuid id PK
        string name
        string code UK
        boolean is_active
    }

    FILES {
        uuid id PK
        string file_number UK
        string subject
        uuid category_id FK
        uuid registered_by FK
        uuid registering_organization_id FK
        string priority
        string confidentiality
        string current_status
        datetime registered_at
        datetime closed_at
    }

    FILE_MOVEMENTS {
        uuid id PK
        uuid file_id FK
        uuid sender_user_id FK
        uuid recipient_user_id FK
        uuid from_organization_id FK
        uuid to_organization_id FK
        datetime dispatched_at
        datetime received_at
        string movement_status
        text instructions
    }
```

## 5. Workflow and Document ERD

```mermaid
erDiagram
    FILES ||--o{ FILE_ASSIGNMENTS : assigned
    USERS ||--o{ FILE_ASSIGNMENTS : assigned_to
    FILES ||--o{ WORKFLOW_ACTIONS : has
    USERS ||--o{ WORKFLOW_ACTIONS : performs
    FILES ||--o{ DECISIONS : receives
    USERS ||--o{ DECISIONS : makes
    FILES ||--o{ DOCUMENTS : contains
    DOCUMENTS ||--o{ DOCUMENT_VERSIONS : versions

    FILE_ASSIGNMENTS {
        uuid id PK
        uuid file_id FK
        uuid assigned_to_user_id FK
        uuid assigned_by_user_id FK
        datetime assigned_at
        datetime due_at
        string assignment_status
    }

    WORKFLOW_ACTIONS {
        uuid id PK
        uuid file_id FK
        uuid actor_user_id FK
        string action_type
        text remarks
        datetime action_at
    }

    DECISIONS {
        uuid id PK
        uuid file_id FK
        uuid decision_maker_id FK
        string decision_type
        text decision_text
        datetime decided_at
    }

    DOCUMENTS {
        uuid id PK
        uuid file_id FK
        uuid uploaded_by FK
        string document_name
        string storage_key
        string mime_type
        datetime uploaded_at
    }

    DOCUMENT_VERSIONS {
        uuid id PK
        uuid document_id FK
        integer version_number
        string storage_key
        string checksum
        datetime created_at
    }
```

## 6. SLA, Audit and Notification ERD

```mermaid
erDiagram
    SLA_POLICIES ||--o{ FILES : governs
    WORKING_CALENDARS ||--o{ HOLIDAYS : defines
    FILES ||--o{ FILE_HOLDS : may_have
    FILES ||--o{ AUDIT_EVENTS : generates
    USERS ||--o{ AUDIT_EVENTS : performs
    USERS ||--o{ FILE_ACCESS_LOGS : accesses
    FILES ||--o{ FILE_ACCESS_LOGS : accessed
    USERS ||--o{ NOTIFICATIONS : receives

    SLA_POLICIES {
        uuid id PK
        string name
        integer target_working_days
        boolean is_active
    }

    WORKING_CALENDARS {
        uuid id PK
        string name
        string timezone
    }

    HOLIDAYS {
        uuid id PK
        uuid calendar_id FK
        date holiday_date
        string description
    }

    FILE_HOLDS {
        uuid id PK
        uuid file_id FK
        uuid approved_by FK
        datetime hold_started_at
        datetime hold_ended_at
        string reason
    }

    AUDIT_EVENTS {
        uuid id PK
        uuid actor_user_id FK
        uuid file_id FK
        string event_type
        datetime occurred_at
        string correlation_id
        json metadata
    }

    FILE_ACCESS_LOGS {
        uuid id PK
        uuid user_id FK
        uuid file_id FK
        string access_type
        datetime accessed_at
    }

    NOTIFICATIONS {
        uuid id PK
        uuid recipient_user_id FK
        string notification_type
        string message
        datetime created_at
        datetime read_at
    }
```

## 7. Entity Responsibilities

### Identity
- USERS: Individual system accounts.
- ROLES: Named authorization roles.
- PERMISSIONS: Individual allowed actions.
- USER_ROLES: User-to-role assignments.
- ROLE_PERMISSIONS: Role-to-permission mapping.

### Organization
- ORGANIZATIONS: Ministry, department, division, branch, or section hierarchy.
- POSITIONS: Authorized posts within an organization.
- USER_POSITION_ASSIGNMENTS: Time-bound assignment of users to positions.

### Registry and movement
- FILES: Master record for a registered government file.
- FILE_CATEGORIES: Classification of file subject or type.
- FILE_MOVEMENTS: Dispatch and receipt history.

### Workflow and documents
- FILE_ASSIGNMENTS: Work assigned to an official.
- WORKFLOW_ACTIONS: Recorded workflow actions and remarks.
- DECISIONS: Formal recorded decisions.
- DOCUMENTS: Document metadata and storage references.
- DOCUMENT_VERSIONS: Version history of stored documents.

### SLA and audit
- SLA_POLICIES: Approved processing-time rules.
- WORKING_CALENDARS: Office working-day definitions.
- HOLIDAYS: Non-working dates.
- FILE_HOLDS: Authorized periods when SLA calculation is paused.
- AUDIT_EVENTS: Protected record of significant system events.
- FILE_ACCESS_LOGS: Records of access to protected files.
- NOTIFICATIONS: Messages delivered to system users.

## 8. Important Relationship and Integrity Rules

1. A file must have one unique file number.
2. A file can have many movement records.
3. A movement must reference an existing file.
4. Sender and recipient must be valid user identities or explicitly modeled institutional endpoints.
5. Dispatch and receipt timestamps must be stored separately.
6. Receipt cannot precede dispatch.
7. A file may have multiple assignments over its lifecycle.
8. A decision must record its decision-maker and decision timestamp.
9. Document versions must preserve the reference to their stored object.
10. User-to-position assignments should preserve effective dates.
11. Historical movement and audit records must not be silently overwritten.
12. Access to confidential files must be authorized independently of ordinary role membership.

## 9. Modeling Decisions Requiring Further Design

The logical schema must clarify:
- Whether institutional recipients can be represented without a named user.
- Whether one movement can have multiple recipients.
- Whether delegation changes custody or only authority to act.
- Whether assignments and physical/electronic custody are separate concepts.
- Whether a decision requires multiple signatories.
- How confidentiality restrictions are inherited or overridden.
- How retention, archival, and legal holds work.
- How file-number sequences are generated safely under concurrent registration.

## 10. Important Design Note

The conceptual diagram does not establish legal authority or official government procedure. Organizational hierarchy, file custody, delegation, approval, and retention rules require confirmation by authorized ministry stakeholders.

---

**Document status:** Draft conceptual data model. Subject to logical database design and stakeholder validation.
