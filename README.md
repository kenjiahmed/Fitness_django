# PulseGym

PulseGym is a server-rendered Django fitness app with a Liquid Glass interface,
member workouts, classes, progress tracking, QR attendance, and staff tools.

## Development

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py manage.py migrate
py manage.py seed_demo
py manage.py runserver
```

Open <http://127.0.0.1:8000/> for the public welcome page. The component
showcase is available at <http://127.0.0.1:8000/ui/>.

The demo command is safe to run repeatedly. It creates:

- `admin@pulsegym.com`, `trainer@pulsegym.com`, and `member@pulsegym.com`
- Password `Demo1234!` for each demo account
- Three plans, 40 exercises, workout templates, two weeks of classes, metrics, goals, subscriptions, and check-ins

Useful routes include `/accounts/login/`, `/dashboard/`, `/workouts/`,
`/classes/`, `/progress/`, `/attendance/`, `/memberships/plans/`, and
`/dashboard/staff/`.

## Checks

```powershell
py manage.py check
py manage.py test
py manage.py collectstatic --noinput
```

For French translations, install GNU gettext and run
`py manage.py compilemessages`. The language selector is available in the
shared header.

## Production notes

Use `config.settings.prod`, set `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`,
and `DATABASE_URL` in the environment, configure PostgreSQL in the deployment
environment, run migrations, and serve `staticfiles/` through the web server.
