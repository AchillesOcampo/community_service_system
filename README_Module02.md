# Community Service Request & Registration Portal

A Django portal for publishing community service events, accepting student
registration requests, and allowing staff to review requests and manage events.

## Setup

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

Create the database tables and an administrator account:

```powershell
python manage.py migrate
python manage.py createsuperuser
```

Start the development server:

```powershell
python manage.py runserver
```

Browse public events at `http://127.0.0.1:8000/`. Staff can sign in at
`http://127.0.0.1:8000/accounts/login/`; the dashboard is at
`http://127.0.0.1:8000/registration/`.

The authenticated registration API is available at
`http://127.0.0.1:8000/api/registrations/`.
