# RIZQEN PRIME EDU

A premium multi-school management platform by RIZQEN INTERNATIONAL.

## Principles
- Private, public and government-school support.
- Strict school data isolation and least-privilege roles.
- Offline-first workflows with explicit sync states.
- Mobile-first, low-bandwidth design.
- Privacy and security for student and staff records.

## Local setup
Python 3.11+: install requirements, run migrations, create a superuser, then start the Django development server.

## Render deployment
Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
Start: `gunicorn config.wsgi:application`
Set SECRET_KEY, DEBUG=False, ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS and DATABASE_URL. Run migrations as a release/pre-deploy command.

This is the initial foundation, not a claim that every planned module is complete. Offline writes require an IndexedDB outbox, idempotency keys, conflict handling and device safeguards before production use.
