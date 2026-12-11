# GFT-OAMS — Master Project & Module Tracker

**Project:** Government File Tracking and Officer Accountability Management System
**Repository:** Bashyalsantosh/Goverment-File-tracking-system
**Initial Scope:** One Ministry — Secretariat to Branch
**Status:** Under Development
**Document Type:** Master Development Tracker
**Last Updated:** 2026-12-11

---

## 1. Project Overview

GFT-OAMS is intended to digitize government file registration, movement,
decision tracking, accountability, and reporting within a ministry.

This tracker records implementation progress. A completed development
milestone does not imply ministry approval or production authorization.

## 2. Overall Project Status

| Phase | Module | Status |
|---|---|---|
| 0 | Project Initiation and Scope | DONE |
| 1 | Requirements and SRS | DONE |
| 2 | Architecture and API Design | DONE |
| 3 | Backend Foundation | PR #3 MERGED |
| 4 | Backend Stabilization | IN PROGRESS — PR #6 and #7 OPEN |
| 5 | Authentication and User Management | NOT STARTED |
| 6 | RBAC and Organization Management | NOT STARTED |
| 7 | File Registration and Numbering | NOT STARTED |
| 8 | File Movement and Workflow | NOT STARTED |
| 9 | Document Management | NOT STARTED |
| 10 | SLA and Escalation | NOT STARTED |
| 11 | Notification System | NOT STARTED |
| 12 | Dashboard and Reporting | NOT STARTED |
| 13 | Audit and Accountability | NOT STARTED |
| 14 | Frontend Integration | NOT STARTED |
| 15 | Integration, Security Testing and UAT | NOT STARTED |
| 16 | Deployment and Operational Documentation | NOT STARTED |

## 3. Completed Foundation

### Phase 0 — Project Initiation
- [x] Project concept and objectives
- [x] Initial ministry scope
- [x] Development repository established

### Phase 1 — Requirements and SRS
- [x] Project overview
- [x] Functional requirements
- [x] Non-functional requirements
- [x] Business rules
- [x] Workflow requirements
- [x] Security requirements
- [x] Acceptance criteria
- [x] Risk register
- [x] Assumptions and open decisions
- [x] Consolidated SRS

### Phase 2 — Architecture and API Design
- [x] System architecture
- [x] Conceptual ER diagram
- [x] Database schema
- [x] API design
- [x] Architecture decision records
- [x] Cross-document consistency review
- [x] Phase 2 documentation commit and push

### Phase 3 — Backend Foundation
- [x] FastAPI project structure
- [x] PostgreSQL configuration
- [x] SQLAlchemy setup
- [x] Alembic migrations
- [x] Docker Compose
- [x] Environment configuration
- [x] Health endpoints
- [x] Initial database migration
- [x] Backend foundation PR #3 merged

## 4. Current Phase — Backend Stabilization

### PR #6 — Request-scoped Database Session
**Title:** feat: add request-scoped database session dependency
**Status:** OPEN — awaiting review/merge
**Merge state:** CLEAN
**Formal review:** Not recorded

Scope:
- [ ] Implement request-scoped SQLAlchemy session dependency
- [ ] Verify session lifecycle and cleanup
- [ ] Validate API dependency integration
- [ ] Obtain review and merge PR #6

### PR #7 — Backend Integration and Readiness Tests
**Title:** test: add backend integration and readiness tests
**Status:** OPEN — awaiting review/merge
**Merge state:** CLEAN
**CI:** 2/2 checks successful at last verification
**Formal review:** Not recorded

Scope:
- [x] Add pytest development dependency
- [x] Add HTTPX-compatible test dependency
- [x] Test root and liveness endpoints
- [x] Test readiness success
- [x] Test database failure handling
- [x] Test Redis failure handling and client cleanup
- [x] Validate SQLAlchemy ORM mappings and expected tables
- [x] Integrate tests into backend CI
- [x] Local test suite passed: 6 tests
- [x] GitHub CI passed: 2/2 checks
- [ ] Obtain review and merge PR #7

**Exit criteria for Phase 4**
- [ ] PR #6 merged
- [ ] PR #7 merged
- [ ] Main branch CI successful after merges
- [ ] Database session lifecycle verified
- [ ] Automated backend tests pass on main

## 5. Functional Module Roadmap

### Phase 5 — Authentication and User Management
- [ ] Login and logout
- [ ] Secure password hashing
- [ ] JWT access-token generation
- [ ] Token validation and expiration handling
- [ ] Protected API dependencies
- [ ] User creation and update
- [ ] User activation and deactivation
- [ ] Password change/reset workflow
- [ ] User listing and pagination
- [ ] Authentication tests

### Phase 6 — RBAC and Organization Management
- [ ] Role management
- [ ] Permission management
- [ ] Role-permission assignment
- [ ] User-role assignment
- [ ] Permission enforcement on APIs
- [ ] Organization hierarchy
- [ ] Position/designation management
- [ ] User organization and position assignment
- [ ] Authorization and hierarchy tests

### Phase 7 — File Registration and Numbering
- [ ] File registration API
- [ ] Unique file-number generation
- [ ] Subject and category management
- [ ] Priority classification
- [ ] Confidentiality classification
- [ ] File ownership and originating office
- [ ] File listing, filtering and search
- [ ] Duplicate and validation tests

### Phase 8 — File Movement and Workflow
- [ ] Forward file to another officer/office
- [ ] Receive file
- [ ] Return file with remarks
- [ ] Approve and reject actions
- [ ] Movement history
- [ ] Pending-file tracking
- [ ] Role and authority validation
- [ ] Workflow integrity tests

### Phase 9 — Document Management
- [ ] Document upload
- [ ] Document download and access control
- [ ] File attachment association
- [ ] Document metadata
- [ ] Version management
- [ ] File type and size validation
- [ ] Secure storage strategy

### Phase 10 — SLA and Escalation
- [ ] Define configurable processing deadlines
- [ ] Track received and pending dates
- [ ] Identify overdue files
- [ ] Escalation rules
- [ ] Escalation history
- [ ] SLA reporting

### Phase 11 — Notification System
- [ ] In-app notifications
- [ ] Assignment notifications
- [ ] Pending and overdue notifications
- [ ] Email integration, subject to approval
- [ ] Notification preferences
- [ ] Delivery status and retry handling

### Phase 12 — Dashboard and Reporting
- [ ] Officer dashboard
- [ ] Branch dashboard
- [ ] Pending-file summary
- [ ] File movement statistics
- [ ] Processing-time reports
- [ ] SLA compliance reports
- [ ] Export and reporting controls

### Phase 13 — Audit and Accountability
- [ ] Append-only audit events
- [ ] Record actor and timestamp
- [ ] Record file movement and decisions
- [ ] Track changes to sensitive records
- [ ] Audit search and filters
- [ ] Audit access restrictions
- [ ] Audit integrity tests

### Phase 14 — Frontend Integration
- [ ] Frontend technology and architecture decision
- [ ] Authentication screens
- [ ] User and role management screens
- [ ] File registration screens
- [ ] File movement screens
- [ ] Officer dashboard
- [ ] Responsive layouts
- [ ] API integration and UI tests

### Phase 15 — Integration, Security Testing and UAT
- [ ] Backend integration test suite
- [ ] Frontend integration tests
- [ ] Authorization and access-control tests
- [ ] Input validation and security tests
- [ ] Dependency and vulnerability review
- [ ] Backup and restore testing
- [ ] User acceptance test plan
- [ ] Stakeholder UAT and documented sign-off

### Phase 16 — Deployment and Operations
- [ ] Deployment architecture
- [ ] Production configuration and secrets management
- [ ] HTTPS and network security
- [ ] Database backup and recovery
- [ ] Monitoring and logging
- [ ] Disaster recovery plan
- [ ] Deployment runbook
- [ ] Administrator and user documentation
- [ ] Ministry approval before production use

## 6. Development Workflow

Every implementation task must follow:

1. GitHub Issue
2. Feature branch
3. Implementation
4. Automated tests and validation
5. Pull Request
6. Review and documented review limitations
7. Merge after required checks and approval

Do not mark a module DONE based only on code being written.
Use evidence from tests, CI, merged PRs, and acceptance criteria.

## 7. Engineering Rules

1. Validate each implementation batch before marking it complete.
2. Preserve data integrity and least-privilege access.
3. Never commit secrets or production credentials.
4. Keep database migrations version-controlled.
5. Maintain automated tests for critical workflows.
6. Update this tracker at every milestone.
7. Do not claim independent review when only self-review occurred.
8. Do not claim ministry approval or production readiness without formal evidence.

## 8. Current Next Actions

- [ ] Complete review and merge process for PR #6
- [ ] Complete review and merge process for PR #7
- [ ] Verify main branch CI after merges
- [ ] Create Phase 5 Authentication and User Management GitHub Issue
- [ ] Implement authentication through the standard GitHub workflow

## 9. Project Governance Notes

- SRS, architecture, ERD, schema and API design are proposed project artifacts.
- They are not ministry-approved specifications.
- Security controls, retention, hosting, legal compliance and operational
  policies require stakeholder review.
- Production deployment requires formal authorization and UAT sign-off.

---

**Tracker maintenance rule:** Update status only when supported by repository,
test, CI, review, merge or stakeholder-approval evidence.
