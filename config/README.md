# Your own configuration files

This folder is mounted read-only at `/config` in the `api` container. Everything here except this
file is ignored by Git.

| Setting in `.env` | File | Shape |
|---|---|---|
| `LEAD_RUBRIC_FILE=/config/rubric.json` | business description, services, weights, threshold | `DEFAULT_RUBRIC` in `backend/app/qualification/rubric.py` |
| `LEAD_CRM_PROPERTY_MAP_FILE=/config/crm-properties.json` | CRM property names and constants | `DEFAULT_MAP` in `backend/app/crm/mapping.py` |

The files must be readable by the container's user (`chmod 644`) and are read once: run
`docker compose up -d --force-recreate api` after a change. Secrets do not belong here; they live
in `secrets/`.
