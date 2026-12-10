# GFT-OAMS Architecture Decision Records (ADR)

## 1. परिचय

यस दस्तावेजले Government File Tracking and Officer Accountability Management System (GFT-OAMS) को Architecture, Technology Stack, Security, Data Management तथा Deployment सम्बन्धी प्रमुख प्राविधिक निर्णयहरू अभिलेख गर्दछ।

यी निर्णयहरू हालको प्राविधिक डिजाइनका आधारमा प्रस्ताव गरिएका हुन्। मन्त्रालयको स्वीकृति तथा सम्बन्धित सरोकारवालाको समीक्षा आवश्यक हुनेछ।

## 2. ADR-01: Modular Monolith Architecture

**निर्णय:** प्रारम्भिक संस्करणमा Modular Monolith Architecture प्रयोग गर्ने।

**कारण:**
- प्रारम्भिक विकास तथा Deployment सरल हुने।
- एउटै Application भित्र स्पष्ट Module Separation कायम गर्न सकिने।
- Microservices को अतिरिक्त Operational Complexity कम हुने।
- भविष्यमा आवश्यक Module छुट्टै Service मा रूपान्तरण गर्न सकिने।

**प्रस्तावित Modules:**
- Authentication and Authorization
- User and Organization Management
- File Registry
- File Movement and Tracking
- Workflow and Decision Management
- Document Management
- SLA and Escalation
- Notification
- Dashboard and Reporting
- Audit and Accountability

**परिणाम:** Module बीच स्पष्ट Interface र जिम्मेवारी कायम गर्नुपर्नेछ।

## 3. ADR-02: PostgreSQL Database

**निर्णय:** मुख्य Relational Database का रूपमा PostgreSQL प्रयोग गर्ने।

**कारण:**
- ACID Transaction समर्थन।
- Foreign Key तथा Referential Integrity।
- Complex Query र Reporting क्षमता।
- JSONB Data Type समर्थन।
- Indexing तथा Transaction Management।
- Backup र Replication सुविधाहरू।

**प्रयोग हुने Data:**
- Users and Organizations
- Files and File Metadata
- File Movements
- Assignments and Decisions
- Workflow and SLA
- Notifications
- Audit Events

**परिणाम:** Database Migration Alembic मार्फत व्यवस्थापन गरिनेछ।

## 4. ADR-03: Redis for Cache and Background Processing

**निर्णय:** Redis लाई Cache तथा Background Job Queue का लागि प्रयोग गर्ने।

**प्रस्तावित प्रयोग:**
- Frequently accessed data caching
- Notification job queue
- Report generation jobs
- Background processing
- Temporary session-related data

**महत्त्वपूर्ण नियम:**
Redis लाई मुख्य रेकर्डको स्थायी Database मानिने छैन। File Movement, Decision तथा Audit Records PostgreSQL मा सुरक्षित राखिनेछन्।

## 5. ADR-04: Private Object Storage

**निर्णय:** File Attachment तथा Document Storage का लागि Private Object Storage प्रयोग गर्ने।

**प्रस्तावित Document Types:**
- PDF
- DOCX
- XLSX
- Images
- Scanned Documents

**Security Requirements:**
- Private bucket/container
- Encryption at rest
- Access-controlled download
- File type and size validation
- Malware scanning
- Retention policy
- Backup and recovery

Database मा Document Metadata र Storage Reference राखिनेछ। Document Binary छुट्टै Object Storage मा राखिनेछ।

## 6. ADR-05: File Movement History and Audit Protection

**निर्णय:** File Movement History तथा Critical Audit Events लाई Append-only Design मा व्यवस्थापन गर्ने।

**File Movement Record मा:**
- File ID
- Sender
- Recipient
- Dispatch Timestamp
- Receipt Timestamp
- Movement Status
- Instructions
- Related Assignment
- Recorded By

**नियमहरू:**
- सामान्य User ले पुरानो Movement Record परिवर्तन वा Delete गर्न पाउने छैन।
- Correction आवश्यक भए छुट्टै Correction Event थपिनेछ।
- Critical Actions को Audit Event सुरक्षित राखिनेछ।
- Database Permission, Controlled Procedures र Protected Archival प्रयोग गरिनेछ।

**परिणाम:** सामान्य Application Access बाट इतिहास परिवर्तन गर्न कठिन बनाइनेछ। पूर्ण Tamper-proof Guarantee भने केवल Application Design बाट दाबी गरिने छैन।

## 7. ADR-06: Custody and Assignment Separation

**निर्णय:** File Custody र Work Assignment लाई छुट्टाछुट्टै अवधारणाका रूपमा व्यवस्थापन गर्ने।

**Custody:**
कुन अधिकारी वा कार्यालयसँग फाइल हाल रहेको छ भन्ने अभिलेख।

**Assignment:**
कुन अधिकारीलाई कुन काम गर्न जिम्मेवारी दिइएको छ भन्ने अभिलेख।

**उदाहरण:**
- फाइल शाखा अधिकृतसँग हुन सक्छ।
- टिप्पणी तयार गर्ने जिम्मेवारी अर्को कर्मचारीलाई दिइएको हुन सक्छ।

**कारण:**
- वास्तविक File Location स्पष्ट हुने।
- जिम्मेवारी र भौतिक/प्रणालीगत अभिरक्षा छुट्याउन सकिने।
- Accountability Reporting बढी विश्वसनीय हुने।

## 8. ADR-07: UTC Timestamp and Nepal Time Display

**निर्णय:** Database मा Timestamp UTC मा राख्ने र User Interface मा Nepal Time (Asia/Kathmandu) अनुसार प्रदर्शन गर्ने।

**कारण:**
- विभिन्न Server र System बीच समयको एकरूपता।
- Audit तथा Event Ordering सरल हुने।
- नेपाल समयअनुसार प्रयोगकर्तालाई मिति र समय देखाउन सकिने।

**नियमहरू:**
- Database timestamps: UTC
- Display timezone: Asia/Kathmandu
- API timestamp format: ISO 8601
- Date-only सरकारी अभिलेखका लागि छुट्टै Date Field प्रयोग गरिने।

## 9. ADR-08: Multi-layer Access Control

**निर्णय:** RBAC, Organizational Scope र File-level Access Control संयुक्त रूपमा प्रयोग गर्ने।

**RBAC:**
User को Role अनुसार अनुमति निर्धारण।

**Organizational Scope:**
कार्यालय, महाशाखा, शाखा तथा इकाइको अधिकार क्षेत्र निर्धारण।

**File-level Access:**
विशेष गोपनीय फाइलमा छुट्टै पहुँच अनुमति निर्धारण।

**अतिरिक्त Security:**
- MFA
- Password Hashing
- Session Expiration
- Encryption in Transit
- Encryption at Rest
- Privileged User Monitoring
- Access Audit Logging

**महत्त्वपूर्ण नियम:** Role भएको आधारमा मात्र सबै फाइलमा पहुँच स्वतः प्राप्त हुने छैन।

## 10. ADR-09: Government-controlled Hosting

**निर्णय:** Production Deployment सरकारी नियन्त्रण वा स्वीकृत Hosting Environment मा गर्ने प्रस्ताव।

**सम्भावित Infrastructure:**
- Government Data Centre
- Approved Private Cloud
- Government-controlled Virtualization Platform

**Infrastructure Components:**
- Application Server
- PostgreSQL Database Server
- Redis Server
- Private Object Storage
- Reverse Proxy
- Monitoring Server
- Backup Infrastructure

**आवश्यक समीक्षा:**
- सरकारी Hosting Policy
- Data Residency
- Network Security
- Procurement Requirements
- Operational Ownership

## 11. ADR-10: High Availability, Backup and Disaster Recovery

**निर्णय:** Production Environment मा Backup, Monitoring र Disaster Recovery व्यवस्था आवश्यक हुनेछ।

**प्रस्तावित उपायहरू:**
- नियमित Database Backup
- Point-in-Time Recovery आवश्यकताको मूल्याङ्कन
- Object Storage Backup
- Backup Encryption
- Backup Restore Testing
- Application Health Monitoring
- Database Monitoring
- Infrastructure Monitoring
- Disaster Recovery Procedure

**RTO:** सेवा पुनः सञ्चालन गर्न स्वीकार्य अधिकतम समय।

**RPO:** Data Loss को स्वीकार्य अधिकतम समय।

RTO र RPO का वास्तविक लक्ष्य मन्त्रालयको आवश्यकता र स्वीकृत बजेटका आधारमा निर्धारण गरिनेछ।

## 12. ADR-11: API and Application Technology Stack

**निर्णय:** प्रारम्भिक Technology Stack निम्नानुसार प्रस्ताव गरिएको छ।

| Layer | Proposed Technology |
|---|---|
| Frontend | React + TypeScript |
| UI | Tailwind CSS |
| Backend | Python + FastAPI |
| Validation | Pydantic |
| ORM | SQLAlchemy |
| Migration | Alembic |
| Database | PostgreSQL |
| Cache/Queue | Redis |
| Reverse Proxy | Nginx |
| Containerization | Docker |
| Background Jobs | Python Worker |
| Monitoring | Prometheus + Grafana |

Technology चयनलाई सरकारी IT Policy, उपलब्ध जनशक्ति तथा Infrastructure सँग मिलाएर अन्तिम रूप दिनुपर्नेछ।

## 13. ADR-12: Accountability Monitoring Principles

**निर्णय:** Accountability Monitoring तथ्यमा आधारित हुनेछ।

**Dashboard मा देखाइने विवरण:**
- Pending Files
- Overdue Files
- File Aging
- Processing Duration
- Officer Workload
- Office-wise Workload
- Movement History
- Recorded Delay Reasons
- SLA Compliance

**महत्त्वपूर्ण सिद्धान्त:**
- ढिलाइ देखिनु आफैँमा अनियमितता वा दोष प्रमाण होइन।
- कार्यभार, स्वीकृत विदा, कार्यालय बन्द, कानुनी प्रक्रिया तथा अन्य कारणलाई सन्दर्भसहित मूल्याङ्कन गर्नुपर्नेछ।
- प्रणालीले तथ्य र अभिलेख देखाउनेछ; प्रशासनिक निर्णय अधिकारप्राप्त निकायले गर्नेछ।

## 14. निर्णयहरूको समीक्षा तथा स्वीकृति

निम्न विषयहरू औपचारिक सरोकारवाला समीक्षा तथा स्वीकृतिका लागि खुला रहनेछन्:

1. मन्त्रालयको संगठनात्मक संरचना।
2. फाइल वर्गीकरण र गोपनीयता स्तर।
3. आधिकारिक File Number Format।
4. हस्ताक्षर तथा Digital Signature Policy।
5. SLA तथा Escalation नियम।
6. Data Retention and Archiving Policy।
7. Hosting तथा Data Residency Policy।
8. RTO तथा RPO लक्ष्य।
9. User Access Approval Process।
10. Audit Log Retention तथा Review Authority।

## 15. निष्कर्ष

यस Architecture Decision Records दस्तावेजले GFT-OAMS को प्रस्तावित प्राविधिक आधार स्पष्ट गर्दछ।

यो कार्यान्वयन गरिएको प्रणाली, अन्तिम प्राविधिक सम्झौता वा मन्त्रालयबाट स्वीकृत Architecture होइन। Production Implementation अघि सम्बन्धित प्राविधिक टोली, सूचना सुरक्षा निकाय तथा मन्त्रालयका अधिकारप्राप्त सरोकारवालाबाट समीक्षा र स्वीकृति आवश्यक हुनेछ।
