# Deploy and Host Mealie with Railway

Mealie is an open-source recipe manager and meal planner: import recipes from any website by URL, organise them with tags and categories, plan meals on a calendar, build shopping lists and share everything with your household. This template runs Mealie 3.31 with PostgreSQL 18 and your admin account set on the first deploy.

## About Hosting Mealie

Mealie is a Python (FastAPI) backend with a Nuxt frontend served from one container. It stores recipes, users and plans in PostgreSQL and keeps recipe images and backups in its data directory on a volume.

On a fresh database Mealie creates an admin with a published default login (`changeme@example.com` / `MyPassword`). This template starts Mealie privately on first boot, replaces that login with your e-mail, name and generated password through Mealie's own API, and only then serves the public URL. Public sign-up stays closed.

## Common Use Cases

- Family recipe collection imported from websites with one click
- Weekly meal planning with a shared calendar
- Shopping lists generated from planned recipes
- Cookbooks shared between households on one server
- Scaling recipes and converting units while cooking

## Dependencies for Mealie Hosting

- Mealie v3.31.0 (official image, pinned by digest)
- PostgreSQL 18 (Railway's `postgres-ssl` image)
- A Railway volume for recipe images and backups (`/app/data`)

### Deployment Dependencies

- Mealie: https://mealie.io/ and https://github.com/mealie-recipes/mealie
- Installation docs: https://docs.mealie.io/documentation/getting-started/installation/installation-checklist/
- Backend configuration: https://docs.mealie.io/documentation/getting-started/installation/backend-config/

### Implementation Details

| Service | Purpose | Volume |
|---|---|---|
| Mealie | Web app and API, healthcheck `/api/app/about` | `/app/data` |
| Postgres | Recipes, users, meal plans (private network) | `/var/lib/postgresql/data` |

**First login:** open the public URL and sign in with `MEALIE_ADMIN_EMAIL` and `MEALIE_ADMIN_PASSWORD` from the Mealie service's Variables tab. Change the password in your profile. The variables are only used on the first deploy; a password shorter than 8 characters is replaced by a random one (see the deploy logs).

**More users:** invite them from Admin > Users or create invitation links; set `ALLOW_SIGNUP=true` only if you want open registration.

**E-mail:** outbound SMTP needs a Railway Pro plan. Set the `SMTP_*` variables for invitations and password resets.

**AI features (optional):** set `OPENAI_API_KEY` to import recipes from photos or free text.

**Backups:** Mealie's Admin > Backups creates archives in `/app/data/backups` that you can download.

**Upgrades:** Mealie is pinned in `services/mealie/Dockerfile` (tag and digest). Replace both with a newer release and redeploy; Mealie migrates on start.

### Why Deploy Mealie on Railway?

Railway runs Mealie and its database with private networking, a persistent volume and HTTPS, so your household can reach its recipes from any phone or laptop. The instance is closed to strangers from the first minute and uses only a few hundred megabytes of memory.
