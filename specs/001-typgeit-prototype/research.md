# Onderzoek en besluiten (plan)

| Besluit | Keuze | Reden / alternatief |
|---------|-------|---------------------|
| Framework | Django 6.1.3 | Accounts, formulieren, migraties, admin; FastAPI vereist losse frontend. |
| Auth | django-allauth 65.23.0, `ACCOUNT_EMAIL_VERIFICATION=mandatory`, login by e-mail | Onderhouden helper voor verificatie/reset; geen leeftijdsveld. |
| Opslag | SQLite, WAL, volume `/data` | Gevraagd; eigen-gebruikerslimiet onbekend, migratiepad naar PostgreSQL via Django. |
| Frontend | Templates + Tailwind 4.3.5 CLI + native JS | Geen serververzoek per toets; HTMX niet nodig. |
| Progress opslaan | `fetch` POST na afronden, CSRF-header, JSON met alleen tellers | Geen vrije tekst; server valideert en leidt eigenaar af uit sessie. |
| Mail | SMTP via env (`EMAIL_HOST` etc.), standaard STARTTLS 587, console in DEBUG | Ziggo-waarden alleen op host. Geen TLS-verificatie uitzetten. |
| Server | gunicorn 27.0.1 (1 worker, threads) + WhiteNoise | Eén worker past bij SQLite-schrijfbeperking. |
| Container | `python:3.15.2-slim-trixie`, multi-stage (Node bouwt CSS), niet-root uid 10001 | Tag bestaat (gecontroleerd 2026-11-28). Lokale Docker-daemon was niet beschikbaar: build niet geverifieerd. |
| SQLite-runtimeversie | Wordt getoond door `manage.py typgeit_check` | Runtimeversie hangt van de image/Python-build af; niet aangenomen. |
| Wachtwoordhash | Django-standaard | Argon2 niet nodig; geen extra native dependency voor Python 3.15. |
| Inhoud | 6 korte oefeningen, geen AVI, geen toetsenbordafbeelding | Beperkt oefenaanbod, geen volledige leerlijn. |
| Scoring | Nauwkeurigheid = juist/(juist+fouten); tijd = actieve tijd zonder pauze | Snelheid wordt niet beoordeeld. |

Open (buiten prototype): privacybeleid/toestemming voor kinderen, kindvalidatie, mailbezorging, back-upbeleid,
HTTPS-terminatie (reverse proxy), AVI/woordkeuze met onderwijsexpert.
