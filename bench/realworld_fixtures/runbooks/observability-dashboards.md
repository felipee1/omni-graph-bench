# Observability: where to look

- Traces: Jaeger at `/jaeger/ui`. Every service exports OTLP to the collector on port 4317 (gRPC) or 4318 (HTTP).
- Metrics: Prometheus scrapes the collector; dashboards live in Grafana under the "Demo" folder.
- Logs: OpenSearch, index pattern `otel-logs*`.
- New services must set `OTEL_SERVICE_NAME`; the collector drops spans without it.
