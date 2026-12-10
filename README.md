mkdir -p docs/phase-01-requirements

cat > docs/phase-01-requirements/01-project-overview.md <<'EOF'
# GFT-OAMS - Project Overview

## Project Name
Government File Tracking and Officer Accountability Management System

## Initial Deployment Scope
One Nepal Government Ministry, covering:
- Secretariat
- Divisions / Directorates
- Sections
- Branches

## Target Users
- Secretary
- Joint Secretary
- Under Secretary
- Section Officer
- Naib Subba
- Kharidar
- Registration and Dispatch Staff
- System Administrator
- Internal Auditor

## Core Objectives
1. Digital file registration.
2. Unique file numbering.
3. Real-time file movement tracking.
4. Officer and office accountability.
5. Pending and overdue file monitoring.
6. Digital remarks and decisions.
7. Management dashboards.
8. Audit logging and confidentiality.
EOF

cat > docs/phase-01-requirements/02-functional-requirements.md <<'EOF'
# Functional Requirements

## FR-01 Authentication
Secure login, logout, session management and MFA support.

## FR-02 User Management
Create, update, deactivate and manage ministry users.

## FR-03 Organization Management
Maintain ministry hierarchy from secretariat to branches.

## FR-04 File Registration
Register incoming, outgoing and internally created files with unique identifiers.

## FR-05 File Movement
Record sender, receiver, dispatch time, receipt time and movement history.

## FR-06 Assignment
Assign files to authorized officials and offices.

## FR-07 Remarks and Decisions
Record official remarks, recommendations, approvals and decisions.

## FR-08 Document Management
Upload documents, preserve versions and control access.

## FR-09 SLA Management
Calculate deadlines using approved working days and holidays.

## FR-10 Notifications
Notify officials about assignments, receipts and overdue files.

## FR-11 Dashboard
Show pending files, overdue files, workload and processing time.

## FR-12 Search
Search by file number, subject, date, status and responsible office.

## FR-13 Reports
Generate PDF, Excel and CSV reports.

## FR-14 Audit
Maintain protected audit logs of important system activities.

## FR-15 Closure
Support authorized file closure, reopening and archival.
EOF

cat > docs/phase-01-requirements/03-non-functional-requirements.md <<'EOF'
# Non-Functional Requirements

- Initial capacity: 500+ named users.
- Support thousands of files and millions of movement records.
- Secure authentication and authorization.
- Encryption in transit and at rest.
- Responsive browser-based interface.
- Nepali Unicode and English support.
- Asia/Kathmandu timezone for display.
- PostgreSQL transactional data integrity.
- Automated backup and disaster recovery.
- Monitoring, logging and alerting.
- Maintainable and scalable architecture.
- Proposed availability target: 99.5%, subject to approval.
- Proposed performance target: 95% of ordinary requests within 3 seconds under agreed load.
EOF

cat > docs/phase-01-requirements/04-business-rules.md <<'EOF'
# Business Rules

1. Every file must have a unique identifier.
2. Every movement must record an authenticated actor.
3. Dispatch and receipt must be separate events.
4. Movement history must not be silently modified or deleted.
5. Access must follow role, organizational scope and file confidentiality.
6. Delegation must have an approved scope and validity period.
7. Holds and deadline extensions must record reasons and authorization.
8. SLA calculations must follow approved ministry calendars.
9. Reopening a closed file requires authorization and a reason.
10. Performance indicators must not automatically imply misconduct.
11. Historical actions must remain attributable after staff transfers.
12. Document replacement must preserve version history.
EOF

cat > docs/phase-01-requirements/05-workflow-requirements.md <<'EOF'
# Workflow Requirements

## Standard File Lifecycle
1. File registration
2. Classification
3. Initial scrutiny
4. Assignment
5. Dispatch
6. Receipt acknowledgement
7. Processing and remarks
8. Recommendation
9. Authorized decision
10. Communication or execution
11. Closure
12. Archival or retention

## Exceptional Workflows
- Return for correction
- Reassignment
- Delegation
- Temporary hold
- Deadline extension
- Confidentiality reclassification
- Reopening
EOF

cat > docs/phase-01-requirements/06-security-requirements.md <<'EOF'
# Security Requirements

- Role-Based Access Control (RBAC).
- Organizational scope restrictions.
- File-level confidentiality controls.
- MFA for privileged users.
- TLS for network communication.
- Encryption at rest.
- Private document storage.
- Malware scanning for uploads.
- Protected audit logs.
- Session timeout.
- Privileged activity monitoring.
- Backup encryption.
- Security incident response procedures.
EOF

cat > docs/phase-01-requirements/07-acceptance-criteria.md <<'EOF'
# Acceptance Criteria

- [ ] Initial deployment covers one ministry.
- [ ] Secretariat-to-branch hierarchy is documented.
- [ ] User roles and permissions are approved.
- [ ] File registration requirements are approved.
- [ ] Movement and receipt processes are documented.
- [ ] SLA and holiday policies are confirmed.
- [ ] Confidentiality classifications are approved.
- [ ] Dashboard and report requirements are approved.
- [ ] Security and audit requirements are approved.
- [ ] Business owner and process owners sign off.
EOF

cat > docs/phase-01-requirements/08-risk-register.md <<'EOF'
# Risk Register

| Risk | Mitigation |
|---|---|
| Unclear workflows | Conduct process mapping |
| Inconsistent file numbering | Approve numbering policy |
| Unauthorized file access | Enforce least privilege and audit access |
| Poor migration data | Clean and reconcile source data |
| User adoption challenges | Conduct role-based training |
| Infrastructure outage | Implement backup and DR |
| Incorrect SLA calculation | Approve calendars and test calculations |
| Misleading performance reports | Document metric definitions and context |
| Scope expansion | Use formal change control |
EOF

cat > docs/phase-01-requirements/09-assumptions-and-open-decisions.md <<'EOF'
# Assumptions and Open Decisions

## Assumptions
- Ministry will provide the approved organization hierarchy.
- Ministry will nominate business, IT and security owners.
- Hosting will use a government-approved environment.
- Ministry will approve file categories and workflow rules.

## Open Decisions
- Ministry name and organization codes.
- File numbering format.
- Confidentiality labels.
- Category-specific workflows.
- Delegated approval authority.
- Working days, holidays and SLA.
- Records retention and archival policy.
- Identity provider and MFA.
- Backup, RPO, RTO and disaster recovery.
- Document storage and malware scanning.
- Email and SMS integration.
- Digital signature legal and technical requirements.
EOF

cat > docs/phase-01-requirements/10-consolidated-srs.md <<'EOF'
# GFT-OAMS Software Requirements Specification

**Version:** 1.0  
**Phase:** 1 - Requirements Analysis  
**Deployment:** One Nepal Government Ministry  
**Coverage:** Secretariat through branches  
**Status:** Draft baseline for ministry approval

## 1. Purpose
GFT-OAMS will digitize government file registration, movement, assignment, processing, decision recording, monitoring and records management.

## 2. Scope
The initial deployment covers one ministry and its approved organizational hierarchy. Cross-ministry exchange is outside the initial scope.

## 3. Users
Secretary, Joint Secretary, Under Secretary, Section Officer, Naib Subba, Kharidar, registration/dispatch staff, administrators and auditors.

## 4. Functional Scope
- Authentication and user administration
- Organization hierarchy
- File registration and unique numbering
- File movement and receipt acknowledgement
- Assignment and delegation
- Remarks, recommendations and decisions
- Document uploads and versioning
- Deadline and SLA management
- Notifications and escalation
- Dashboards, search and reports
- Audit and file access history
- Closure and archival

## 5. Proposed Technology
- Frontend: React, TypeScript, Tailwind CSS
- Backend: Python FastAPI
- Database: PostgreSQL
- Cache and background jobs: Redis
- Deployment: Docker, Nginx
- Hosting: Government data centre or approved private cloud

Technology selection remains subject to government standards and approval.

## 6. Non-Functional Scope
Security, confidentiality, auditability, availability, performance, scalability, Nepali Unicode, accessibility, backup and disaster recovery.

## 7. Accountability Principle
The system records evidence, custody, workload, delays and authorized explanations. A delay indicator alone must not be treated as proof of individual misconduct.

## 8. Approval
This SRS becomes the approved requirements baseline only after ministry stakeholder validation and formal sign-off.
EOF
