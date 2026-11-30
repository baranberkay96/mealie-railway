# Mealie 3.31 Recipe Manager and Meal Planner (Postgres): composer spec

## Listing

| Field | Value |
|---|---|
| Name | **Mealie 3.31 Recipe Manager and Meal Planner (Postgres)** |
| Description | Recipes, meal plans and shopping lists; URL import, admin preset. (65 chars) |
| Category | Other |
| Icon | `https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/mealie.svg` |
| Repo | `baranberkay96/mealie-railway`, root `/services/mealie` |

## Base market templates (checked 2026-11-30)

| Code | Active | Notes |
|---|---|---|
| `aEkcNZ` | 21 | `mealie:latest`, `postgres-ssl:latest`, default login `changeme@example.com`/`MyPassword` left active |
| `mealie` | 1 | third-party repo |
| `mealie-1` | 0 | `latest`, SQLite |

## Services

| Service | Source | Port | Healthcheck | Volume |
|---|---|---|---|---|
| Mealie | repo `/services/mealie` (`FROM ghcr.io/mealie-recipes/mealie:v3.31.0@sha256:97e21ac9…`, 0.38 GB compressed) | 9000 public | `/api/app/about` (900 s) | `/app/data` |
| Postgres | `postgres-ssl:18.6@sha256:f21aa09e…` | 5432 private | — | `/var/lib/postgresql/data` |

## Design

1. **Default login replaced before serving (8.37/8.41).** First boot: Mealie on 127.0.0.1:3999, `railway_admin.py` signs in with the default login, sets e-mail/name/password, verifies the default login is refused; then Mealie serves on `PORT` (dual-stack). A marker on the volume skips this later (repeated failed default logins would lock the admin).
2. **Deploy-form values (8.29):** invalid e-mail → `admin@example.com`; password < 8 → random (logged).
3. Sign-up closed; Postgres on the private network.

## Improvements over market templates

- No default login exposed, digest pins, healthcheck, volume for images/backups, Postgres 18.

## Verification checklist

- [ ] SUCCESS, `/api/app/about` 200; log "Admin set".
- [ ] Default login refused, admin login works; create a recipe; image upload persists.
- [ ] Short password redeploy: SUCCESS, old password still works.

## Open questions

- URL import depends on the target site; AI import needs a key.
