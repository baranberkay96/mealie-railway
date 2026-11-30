# Notice

This repository is a Railway template package for Mealie. It contains a Dockerfile, a start script and a small bootstrap script written for this template (MIT-licensed); it does not contain Mealie source code.

| Component | License | Used as |
|---|---|---|
| Mealie v3.31.0 | AGPL-3.0 | Official image `ghcr.io/mealie-recipes/mealie:v3.31.0@sha256:97e21ac9…`, extended with our scripts |
| PostgreSQL 18 | PostgreSQL License | `ghcr.io/railwayapp-templates/postgres-ssl:18.6` (Railway) |

## Our own code

- `services/mealie/railway-start.sh`: on the first boot, runs Mealie on 127.0.0.1, calls `railway_admin.py`, stops it and serves on `PORT`.
- `services/mealie/railway_admin.py`: signs in with Mealie's default login and changes e-mail, name and password through Mealie's API (`/api/auth/token`, `/api/users/self`, `/api/users/{id}`, `/api/users/password`).

## Upstream files checked (tag v3.31.0)

- `docker/Dockerfile`, `docker/entry.sh`, `docker/healthcheck.sh`, `mealie/main.py`, `mealie/core/settings/settings.py`, `mealie/repos/seed/init_users.py`, `mealie/routes/auth/auth.py`, `mealie/routes/users/crud.py`

Mealie is a trademark of its owners. This community template is not affiliated with or endorsed by the Mealie project.
