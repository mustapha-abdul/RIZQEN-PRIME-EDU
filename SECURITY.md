# Security baseline

- Enforce school and authority scope on every server-side read and write; never trust a school ID supplied by the browser.
- Apply least privilege and deny access by default.
- Keep medical, safeguarding and welfare information separately permissioned.
- Use HTTPS, secure cookies, CSRF protection and DEBUG=False in production.
- Keep secrets out of source control and logs.
- Validate uploads, restrict file sizes and store uploads outside executable/static paths.
- Maintain audit events for sensitive changes and test database restoration.
- Offline data is sensitive: IndexedDB is not automatically encrypted. Use minimal local data, device/session safeguards and a lost-device process.

This checklist is a starting baseline, not a security certification.
