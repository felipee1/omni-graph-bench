# Feature flags (flagd)

Flags are defined in `src/flagd/demo.flagd.json` and edited through flagd-ui.

| Flag | Effect |
|---|---|
| `paymentFailure` | payment returns errors for a share of charges |
| `cartFailure` | cart `EmptyCart` fails |
| `adHighCpu` | ad service burns CPU |
| `kafkaQueueProblems` | floods the queue and slows consumers |
| `intlShippingSlowdown` | shipping delays non-US requests |

Leave every flag off after a game day.
