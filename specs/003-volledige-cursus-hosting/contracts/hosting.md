# Contract: hosting achter bestaande NPM

- Services: alleen `typgeit`. Geen nginx/NPM-container.
- Poort: `${TYPGEIT_BIND:-127.0.0.1}:${TYPGEIT_PORT:-8063}:8000`; intern altijd 8000.
- Config: `deploy/typgeit.env` (geheim, 600, `env_file`) en `deploy/compose.env` (bind/poort/netwerk,
  `--env-file` via `deploy/compose.sh`). Nooit `source`.
- Proxy: NPM-Proxy Host met domein, scheme `http`, upstream conform README-tabel, SSL + Force SSL; geen
  eigen headers. App vertrouwt `X-Forwarded-Proto`, niet `X-Forwarded-Host`. `ALLOWED_HOSTS` en
  `CSRF_TRUSTED_ORIGINS` zijn het publieke domein.
- Upstream-opties: zelfde host (127.0.0.1:8063, NPM niet in Docker), andere LAN-host (LAN-bind), NPM in
  Docker op gedeeld netwerk (`docker-compose.proxy-network.yml`, `http://typgeit:8000`). NPM-container
  nooit naar 127.0.0.1.
- Publiek: alleen 80/443 naar NPM, nooit 8063.
- Setup-validatie: https-URL met volledig domein zonder pad, poort 1–65535, IPv4-bind, netwerknaam;
  bestaande secrets blijven zonder expliciete bevestiging; back-ups `*.bak-<tijd>`; oude poort 8000 → melding.
- Uitgesloten van git/image: `typgeit.env*`, `compose.env*`, `*.bak-*`, `*.tmp`, `*.new`, sleutels, `backups/`.
