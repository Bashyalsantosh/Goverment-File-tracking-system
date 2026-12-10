# GFT-OAMS — System Architecture

**Project:** Government File Tracking and Officer Accountability Management System  
**Phase:** 02 — System Architecture and Database Design  
**Version:** 1.0 (Draft)  
**Status:** Architecture baseline for technical review

---

## 1. Purpose

This document defines the high-level system architecture for GFT-OAMS. The system will track government files from registration to final decision, maintain custody and movement history, monitor pending work, and provide authorized management reports.

The initial deployment targets one government ministry with approximately 500 users. The architecture should support future expansion to additional departments and ministries.

## 2. Architecture Principles

1. Security and confidentiality by design.
2. Least-privilege access.
3. Every file movement must be traceable.
4. Audit records must be protected from ordinary modification or deletion.
5. PostgreSQL is the authoritative transactional data store.
6. Documents are stored separately from relational metadata.
7. Modular design with clear module boundaries.
8. API-first integration.
9. Backup, disaster recovery, and operational monitoring.
10. No automated conclusion of misconduct from delay or workload data.

## 3. Architecture Style

### Decision: Modular Monolith

The initial system will use a modular monolith rather than microservices.

Reasons:
- A single ministry deployment does not initially require distributed services.
- Easier deployment and operational support.
- Simpler database transactions for file movement.
- Lower infrastructure and monitoring complexity.
- Modules can be separated into services later if justified by measured scale.

Modules must have clear ownership of business logic and controlled interfaces. Direct access to another module's internal implementation should be avoided.

## 4. High-Level Architecture

```mermaid
flowchart TB
    U[Government Users]
    A[Authorized Administrators]
    subgraph CLIENT["Presentation Layer"]
        WEB[React + TypeScript Web Application]
    end
    subgraph EDGE["Access Layer"]
        RP[Reverse Proxy / Nginx]
        TLS[TLS and Security Headers]
    end
    subgraph APP["Application Layer - FastAPI"]
        AUTH[Identity and Access]
        ORG[Organization]
        REG[File Registry]
        MOV[File Movement]
        WF[Workflow and Decisions]
        DOC[Document Management]
        SLA[SLA and Calendar]
        NOTIF[Notifications]
        REP[Reporting]
        AUD[Audit and Access Logs]
    end
    subgraph DATA["Data Layer"]
        PG[(PostgreSQL)]
        REDIS[(Redis)]
        OBJ[(Private Object Storage)]
    end
    WORKER[Background Worker]
    MON[Monitoring and Alerting]
    U --> WEB
    A --> WEB
    WEB --> RP
    RP --> TLS
    TLS --> AUTH
    TLS --> REG
    TLS --> MOV
    TLS --> WF
    TLS --> DOC
    TLS --> REP
    AUTH --> PG
    ORG --> PG
    REG --> PG
    MOV --> PG
    WF --> PG
    DOC --> PG
    SLA --> PG
    AUD --> PG
    DOC --> OBJ
    NOTIF --> REDIS
    SLA --> REDIS
    REDIS --> WORKER
    WORKER --> PG
    WORKER --> NOTIF
    APP --> MON
    WORKER --> MON
```

## 5. Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Frontend | React, TypeScript | User interface |
| Styling | Tailwind CSS | Responsive UI |
| Backend | Python, FastAPI | REST API and business logic |
| Validation | Pydantic | Request and response validation |
| ORM | SQLAlchemy | Database access |
| Migration | Alembic | Version-controlled schema changes |
| Database | PostgreSQL | Transactional system of record |
| Cache/Queue | Redis | Cache and background task coordination |
| Background processing | Python worker | Notifications, scheduled tasks, reports |
| Reverse proxy | Nginx | TLS termination and request routing |
| Document storage | Private object storage | File attachments and generated documents |
| Containers | Docker | Consistent deployment |
| Monitoring | Prometheus and Grafana | Metrics and operational dashboards |
| Testing | Pytest | Automated backend tests |

Technology versions must be pinned and reviewed before production deployment.

## 6. Application Modules

### 6.1 Identity and Access Management
- User accounts and authentication.
- Role-based permissions.
- Organization-scoped access.
- File-level authorization.
- MFA integration where approved.
- Account suspension and session management.

### 6.2 Organization Management
- Ministry.
- Department/division.
- Directorate.
- Branch/section.
- Designated official positions.
- Organizational hierarchy and effective dates.

### 6.3 File Registry
- Unique file registration number.
- Subject, category, priority, and confidentiality.
- Registration date in Nepali and Gregorian display formats.
- QR code or barcode reference.
- File metadata and current status.

### 6.4 File Movement
- Dispatch and receipt events.
- Sender and recipient.
- Dispatch and receipt timestamps.
- Transfer instructions.
- Current custodian.
- Complete movement history.

Dispatch and receipt must be recorded as separate events. A dispatched file must not automatically be treated as received.

### 6.5 Workflow and Decision Management
- Assignment and reassignment.
- Recommendations and remarks.
- Approval and rejection.
- Delegation.
- Return for clarification.
- Final decision and closure.

### 6.6 Document Management
- Private attachment storage.
- Document metadata.
- File type and size validation.
- Version tracking.
- Access authorization.
- Malware scanning before documents become available.

### 6.7 SLA and Calendar
- Approved working-day calendar.
- Holidays and office schedules.
- Due dates and aging.
- Authorized extensions.
- Approved hold periods.
- Overdue notifications and escalation rules.

### 6.8 Notifications
- In-app notifications.
- Email/SMS integration when authorized.
- Assignment and receipt alerts.
- Due-date reminders.
- Escalation notifications.

### 6.9 Reporting
- Pending files.
- Overdue files.
- File aging.
- Unit-level workload.
- Processing time.
- Movement and custody reports.
- Export to approved formats.

### 6.10 Audit and Access Logging
- Authentication events.
- File access events.
- Movement events.
- Permission changes.
- Administrative actions.
- Export and download events.

## 7. Data Architecture

### PostgreSQL
PostgreSQL is the authoritative source for:
- Users and roles.
- Organizational structure.
- File metadata.
- Movement history.
- Assignments and decisions.
- SLA records.
- Audit events.

### Redis
Redis is used for:
- Cache.
- Background task queues.
- Temporary coordination data.

Redis must not become the authoritative record for file movements or decisions.

### Object Storage
Private object storage holds:
- Uploaded attachments.
- Scanned documents.
- Generated reports.

Database records store object identifiers and metadata, not public file URLs. Access must be authorized through the application.

## 8. Critical Transaction Rules

1. File registration must generate a unique file number.
2. Movement events must preserve sender, recipient, and timestamps.
3. Dispatch and receipt must be separate records.
4. Current custody must be consistent with accepted movement events.
5. A failed transaction must not leave a partial movement.
6. Critical audit events must be written reliably.
7. Ordinary users must not update or delete historical movement records.
8. File closure must preserve the complete history.
9. Database constraints must enforce critical uniqueness and relationships.

## 9. Security Architecture

- TLS for data in transit.
- Encryption at rest using approved infrastructure controls.
- RBAC plus organization scope and file-level access checks.
- MFA for privileged and sensitive accounts where policy requires.
- Secure password hashing.
- Session expiration and revocation.
- Rate limiting and input validation.
- Protection against SQL injection, XSS, CSRF, and broken access control.
- Private document storage.
- Secret management outside source code.
- Privileged access monitoring.
- Audit-log protection and restricted database permissions.

Confidentiality labels and access rules must be approved by the ministry's authorized policy owners.

## 10. Deployment Architecture

Initial deployment should use a government-controlled data centre or an explicitly approved hosting environment.

Logical deployment components:
- Load balancer or reverse proxy.
- Frontend application.
- FastAPI application.
- Background worker.
- PostgreSQL database.
- Redis.
- Private object storage.
- Monitoring and logging services.
- Backup and disaster recovery infrastructure.

Production topology, redundancy, network segmentation, and infrastructure sizing require a separate deployment design and capacity assessment.

## 11. Availability, Backup and Disaster Recovery

- Scheduled database backups.
- Point-in-time recovery where supported.
- Encrypted backup storage.
- Separate backup failure alerts.
- Regular restore testing.
- Document-storage backup and integrity verification.
- Documented Recovery Time Objective (RTO) and Recovery Point Objective (RPO).
- Disaster recovery exercise and sign-off.

RTO and RPO values must be formally approved before production.

## 12. Scalability

The system should be designed for:
- At least 500 initial users.
- Concurrent access.
- Large movement and audit histories.
- Database indexing and query optimization.
- Pagination for large result sets.
- Background processing for expensive tasks.
- Future read replicas or service separation if justified by monitoring.

Capacity targets must be validated through load testing.

## 13. Observability

Monitor:
- API response time and error rate.
- Database connections and query performance.
- CPU, memory, and storage.
- Queue length and worker failures.
- Authentication failures.
- Backup status.
- Application availability.

Logs must not unnecessarily expose confidential file contents, passwords, tokens, or sensitive personal information.

## 14. Architecture Decision Records

| ID | Decision | Reason |
|---|---|---|
| ADR-001 | Modular monolith | Operational simplicity for initial deployment |
| ADR-002 | PostgreSQL | Transactional consistency and relational integrity |
| ADR-003 | Redis for cache and queues | Separates temporary coordination from authoritative data |
| ADR-004 | Private object storage | Separates document binaries from metadata |
| ADR-005 | Append-only movement history | Preserves custody traceability |
| ADR-006 | UTC timestamps | Consistent storage and timezone-safe processing |
| ADR-007 | RBAC plus organizational and file scope | Enforces least-privilege access |

## 15. Open Decisions

The following require authorized stakeholder approval:
1. Final organizational hierarchy and position mapping.
2. File numbering policy.
3. Confidentiality classifications.
4. Retention and archival policy.
5. Legally valid digital approval and signature requirements.
6. SLA working-day and escalation policy.
7. Approved hosting and object storage platform.
8. RTO and RPO.
9. MFA and identity-provider requirements.
10. Integration with existing government systems.

## 16. Important Accountability Principle

GFT-OAMS records factual events such as custody, dispatch, receipt, assignment, workload, elapsed time, and recorded reasons for delay.

The system must not automatically infer negligence, misconduct, or disciplinary liability solely from a pending or overdue file. Such conclusions require authorized human review and applicable government procedures.

---

**Document status:** Draft architecture baseline. Subject to security review, technical validation, and ministry approval.
