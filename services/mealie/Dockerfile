# syntax=docker/dockerfile:1
#
# Mealie v3.31.0 for Railway (official image, pinned by digest; API and
# frontend in one process). To upgrade, replace tag and digest together and
# redeploy; Mealie migrates the database on start.
FROM ghcr.io/mealie-recipes/mealie:v3.31.0@sha256:97e21ac96e9a8d1ee15aaf558ba3f14998936b9d6f334e40ebb4c6c2127dc12f

COPY --chmod=0755 railway-start.sh /usr/local/bin/railway-start
COPY --chmod=0644 railway_admin.py /usr/local/lib/railway_admin.py

ENV PORT=9000
EXPOSE 9000
ENTRYPOINT ["/usr/local/bin/railway-start"]
