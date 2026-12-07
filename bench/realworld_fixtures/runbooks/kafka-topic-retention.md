# Kafka topics and retention

Owner: data-platform.

- Topics are created by the broker on first use (`auto.create.topics.enable=true`).
- Retention is 24 hours in the demo; consumers that fall further behind lose messages.
- Consumer group lag above 10,000 messages pages the data-platform on-call.
- Changing a message schema: follow ADR-002 (additive protobuf fields only).
