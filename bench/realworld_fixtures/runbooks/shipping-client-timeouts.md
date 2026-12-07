# RULE: timeouts when calling the shipping service

Status: mandatory for every service. Owner: platform engineering.

Any service that calls the shipping service's HTTP API MUST set an explicit HTTP timeout of 5 seconds or less on every
request, because the `intlShippingSlowdown` feature flag can stall non-US requests for a long time. On timeout the
caller MUST degrade gracefully (treat the result as unavailable and continue) and MUST NOT crash or propagate the
exception to its own caller.
