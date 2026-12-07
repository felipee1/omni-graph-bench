# Runbook: currency conversion rates

Owner: payments-platform. The currency service (C++) loads `currency_conversion.json` at start-up.

- Rates are static in the demo; updating them needs a new image.
- The `GetSupportedCurrencies` list must stay in sync with the frontend currency switcher.
- If conversions return zero units, check that the JSON was mounted and is valid UTF-8.
