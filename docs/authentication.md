# Authentication र User Management

- Password hashing: pwdlib (Argon2)
- JWT: PyJWT (HS256), secret `JWT_SECRET` (कम्तीमा ३२ अक्षर)
- Access token: १५ मिनेट
- Refresh token: ७ दिन, database मा hash मात्र, प्रयोगपछि नयाँ
- Revoke भएको refresh token फेरि आए सोही शृङ्खला रद्द
- issuer/audience प्रयोग गरिएको छैन

## Logout
Logout ले refresh token मात्र रद्द गर्छ। जारी access token म्याद
नसकिँदासम्म चल्छ। Password परिवर्तनमा पनि यही नियम लागू हुन्छ।
Deactivate गरिएको user को token तुरुन्त अस्वीकार हुन्छ।

## Endpoint (/api/v1)
- POST /auth/login, /auth/refresh, /auth/logout: access token चाहिँदैन
- GET /auth/me, POST /auth/change-password: login चाहिन्छ
- GET /users, /users/{id}: user.read
- POST /users, PATCH /users/{id}: user.manage
- POST /users/{id}/activate, deactivate, reset-password: user.manage

## सुरक्षा नियम
- Password कम्तीमा १२ अक्षर
- ५ पटक गलत password भए १५ मिनेट lock
- Admin ले दिएको password पहिलो login पछि बदल्नुपर्छ
- महत्त्वपूर्ण घटना audit_events मा राखिन्छ

## पहिलो admin
`docker compose exec api python -m app.bootstrap_admin`
Code मा कुनै default password छैन।
