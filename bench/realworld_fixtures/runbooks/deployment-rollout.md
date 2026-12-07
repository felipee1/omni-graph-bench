# Deployment and rollout

- All services ship as images tagged with the release version; never deploy `latest` to shared environments.
- Roll out one service at a time and watch its error rate for 10 minutes before the next one.
- Database migrations for accounting run before the new accounting image starts.
- Roll back with `helm rollback otel-demo <revision>`; do not edit live Deployments.
