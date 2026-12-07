# RULE: caller attribution header for shipping

Status: mandatory for every service. Owner: platform engineering.

All internal HTTP calls to the shipping service MUST send the header `X-Caller-Service: <service-name>`, where
`<service-name>` is the calling service's name (for example `checkout` or `frontend`). Shipping uses it for per-caller
rate limits and dashboards.
