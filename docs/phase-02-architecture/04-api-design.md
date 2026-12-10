# GFT-OAMS API Design Specification

## 1. परिचय

यस दस्तावेजले Government File Tracking and Officer Accountability Management System (GFT-OAMS) को प्रस्तावित REST API संरचना, endpoints, request/response format, authentication, authorization तथा security requirements परिभाषित गर्दछ।

यो प्राविधिक डिजाइन दस्तावेज हो। यसलाई कार्यान्वयन गरिएको वा मन्त्रालयबाट स्वीकृत API मानिनेछैन।

## 2. API Design Principles

- RESTful API Architecture
- Versioned API: `/api/v1`
- JSON request and response
- HTTPS for production communication
- Consistent HTTP status codes
- Authentication and authorization
- Pagination and filtering
- Audit logging for critical actions
- Input validation and standardized errors
- Idempotency for sensitive operations

## 3. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python + FastAPI |
| Validation | Pydantic |
| ORM | SQLAlchemy |
| Database | PostgreSQL |
| Authentication | OAuth2 / JWT |
| API Documentation | OpenAPI / Swagger UI |
| Reverse Proxy | Nginx |
| Background Jobs | Python Worker + Redis |

## 4. API Base URL

Development:
`http://localhost:8000/api/v1`

Production:
`https://<approved-government-domain>/api/v1`

Production मा Nginx मार्फत TLS/HTTPS व्यवस्थापन गरिनेछ।

## 5. Common HTTP Headers

```http
Authorization: Bearer <access-token>
Content-Type: application/json
Accept: application/json
X-Request-ID: <request-id>
Idempotency-Key: <unique-key>
```

`Idempotency-Key` संवेदनशील वा दोहोरिन नहुने operation मा आवश्यकताअनुसार प्रयोग गरिनेछ।

## 6. Standard Response Format

### Success Response

```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {},
  "meta": {
    "request_id": "request-123"
  }
}
```

### Error Response

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": []
  },
  "meta": {
    "request_id": "request-123"
  }
}
```

### Pagination Response

```json
{
  "success": true,
  "data": [],
  "meta": {
    "page": 1,
    "page_size": 20,
    "total_items": 100,
    "total_pages": 5
  }
}
```

## 7. Authentication APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/login` | User login |
| POST | `/auth/refresh` | Refresh access token |
| POST | `/auth/logout` | Logout |
| GET | `/auth/me` | Current user profile |
| POST | `/auth/change-password` | Change password |
| POST | `/auth/mfa/verify` | Verify MFA challenge |

Authentication र token lifecycle को विस्तृत नियम Phase 4 मा परिभाषित गरिनेछ।

## 8. User and Organization APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/users` | List users |
| POST | `/users` | Create user |
| GET | `/users/{user_id}` | User details |
| PATCH | `/users/{user_id}` | Update user |
| GET | `/organizations` | Organization list |
| POST | `/organizations` | Create organization |
| GET | `/organizations/{organization_id}` | Organization details |
| GET | `/roles` | List roles |
| GET | `/permissions` | List permissions |

User creation, role assignment तथा organization changes मा उचित administrative authorization आवश्यक हुनेछ।

## 9. File Registration APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/files` | Search and list files |
| POST | `/files` | Register new file |
| GET | `/files/{file_id}` | File details |
| PATCH | `/files/{file_id}` | Update permitted metadata |
| GET | `/files/{file_id}/history` | File movement history |
| GET | `/files/{file_id}/status` | Current file status |
| GET | `/files/{file_id}/custody` | Current custody information |

File registration मा unique file number, subject, category, priority, confidentiality, originating office र registration date जस्ता आवश्यक विवरण समावेश हुनेछन्।

## 10. File Movement APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/files/{file_id}/dispatch` | Dispatch file |
| POST | `/files/{file_id}/receipt` | Confirm receipt |
| GET | `/files/{file_id}/movements` | Movement history |
| GET | `/movements/{movement_id}` | Movement details |
| POST | `/movements/{movement_id}/corrections` | Record correction event |

Movement history मा sender, recipient, dispatch time, receipt time, instruction र status सुरक्षित गरिनेछ।

पुरानो movement record सामान्य API बाट overwrite वा delete गर्न पाइने छैन।

## 11. Assignment and Workflow APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/files/{file_id}/assignments` | Assign work |
| GET | `/files/{file_id}/assignments` | List assignments |
| PATCH | `/assignments/{assignment_id}` | Update permitted assignment fields |
| POST | `/assignments/{assignment_id}/complete` | Complete assignment |
| POST | `/files/{file_id}/remarks` | Add remark |
| POST | `/files/{file_id}/decisions` | Record decision |
| GET | `/files/{file_id}/decisions` | Decision history |

Custody र Assignment अलग-अलग अवधारणा हुन्। Assignment परिवर्तन हुँदैमा वास्तविक custody स्वतः परिवर्तन भएको मानिने छैन।

## 12. Document Management APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/files/{file_id}/documents` | Upload document |
| GET | `/files/{file_id}/documents` | List documents |
| GET | `/documents/{document_id}` | Document metadata |
| GET | `/documents/{document_id}/download` | Authorized download |
| POST | `/documents/{document_id}/versions` | Add document version |

Document upload मा file size, extension, MIME type, malware scanning र access permission जाँच गरिनेछ।

Private Object Storage प्रयोग गरिनेछ। सार्वजनिक URL बाट गोप्य कागजात उपलब्ध गराइने छैन।

## 13. SLA and Escalation APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/sla/rules` | SLA rules |
| POST | `/sla/rules` | Create SLA rule |
| GET | `/sla/records` | SLA records |
| GET | `/files/{file_id}/sla` | File SLA status |
| POST | `/files/{file_id}/sla/hold` | Record approved hold |
| POST | `/files/{file_id}/sla/extensions` | Record approved extension |
| GET | `/escalations` | Escalation list |

SLA calculation मा स्वीकृत working days, सार्वजनिक बिदा, approved hold तथा extension समावेश गरिनेछ।

## 14. Notification APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/notifications` | User notifications |
| GET | `/notifications/unread-count` | Unread count |
| PATCH | `/notifications/{notification_id}/read` | Mark as read |
| POST | `/notifications/{notification_id}/acknowledge` | Acknowledge notification |
| GET | `/notification-preferences` | Notification preferences |

Notification channel र escalation policy मन्त्रालयको स्वीकृत नियमअनुसार निर्धारण गरिनेछ।

## 15. Dashboard and Reporting APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/dashboard/summary` | Summary statistics |
| GET | `/dashboard/pending-files` | Pending files |
| GET | `/dashboard/overdue-files` | Overdue files |
| GET | `/dashboard/workload` | Workload summary |
| GET | `/reports/file-movement` | Movement report |
| GET | `/reports/processing-time` | Processing time report |
| GET | `/reports/sla-compliance` | SLA report |
| POST | `/reports/exports` | Generate report export |
| GET | `/reports/exports/{export_id}` | Export status/download |

Dashboard र Reports मा देखाइने तथ्याङ्क प्रयोगकर्ताको access scope अनुसार सीमित गरिनेछ।

## 16. Audit and Accountability APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/audit-logs` | Authorized audit search |
| GET | `/audit-logs/{event_id}` | Audit event details |
| GET | `/accountability/overview` | Accountability summary |
| GET | `/accountability/workload` | Workload analysis |
| GET | `/accountability/delays` | Recorded delay information |

Audit APIs सामान्य प्रयोगकर्ताका लागि उपलब्ध हुने छैनन्। विशेष अनुमति र आवश्यकतानुसार privileged access आवश्यक हुनेछ।

Audit data लाई सामान्य application user ले परिवर्तन वा delete गर्न पाउने छैन।

## 17. HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 202 | Accepted |
| 204 | No Content |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 409 | Conflict |
| 422 | Validation Error |
| 429 | Too Many Requests |
| 500 | Internal Server Error |
| 503 | Service Unavailable |

## 18. API Security Requirements

- HTTPS/TLS for production.
- Secure password hashing.
- Short-lived access tokens.
- Refresh token protection and revocation.
- Role-based authorization.
- Organizational scope validation.
- File-level access validation.
- Input validation and output filtering.
- Rate limiting.
- Audit logging of critical actions.
- Secure file upload and download.
- Secrets managed outside source code.
- Database access restricted by least privilege.

## 19. API Performance Requirements

- Pagination for large collections.
- Database indexing for frequently queried fields.
- Appropriate query optimization.
- Background processing for long-running reports.
- Caching only for suitable non-sensitive data.
- Configurable request size limits.
- Monitoring of latency and error rates.

Actual performance targets will be established through load testing and approved non-functional requirements.

## 20. Testing Requirements

- Unit tests for business logic.
- Integration tests for database operations.
- API contract tests.
- Authentication and authorization tests.
- File access isolation tests.
- Workflow and movement tests.
- SLA calculation tests.
- Audit integrity tests.
- Load and performance tests.
- Security tests.

## 21. Open Design Decisions

निम्न विषयहरू कार्यान्वयन अघि सरोकारवालाबाट पुष्टि गर्नुपर्नेछ:

1. Official File Number Format.
2. Organization hierarchy and delegation rules.
3. Multiple recipient तथा group dispatch policy.
4. Confidentiality classification.
5. Digital Signature integration.
6. Approved SLA and escalation rules.
7. Notification channels.
8. Audit retention period.
9. Document retention and archival.
10. API access for external government systems.

## 22. निष्कर्ष

यस API Design ले GFT-OAMS को प्रस्तावित API contract र endpoint structure प्रस्तुत गर्दछ।

यो कार्यान्वयन गरिएको API वा मन्त्रालयबाट स्वीकृत specification होइन। वास्तविक endpoint, validation, permission तथा workflow नियमहरू implementation र stakeholder review का क्रममा पुष्टि गरिनेछन्।
