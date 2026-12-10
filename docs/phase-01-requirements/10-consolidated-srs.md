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
