# ADR-002: protobuf schema compatibility

Status: accepted.

- Only additive changes: new fields get new, never-used field numbers.
- Never renumber, retype or delete a field; mark retired fields `reserved`.
- Consumers must tolerate unknown and missing fields.
