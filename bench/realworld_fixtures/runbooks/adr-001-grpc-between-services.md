# ADR-001: gRPC between services

Status: accepted.

Synchronous calls between backend services use gRPC with the shared `pb/demo.proto` contract. Exceptions: services that
expose plain HTTP for historical reasons (shipping, email, quote). New synchronous APIs should prefer gRPC.
