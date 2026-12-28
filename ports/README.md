# Doppler: Microsoft Sentinel, Google SecOps and Elastic

The same data source as the Splunk add-on of this repository, for three other platforms.

| Platform | Status |
|---|---|
| Google SecOps | `google-secops/doppler`: response integration (Ping, Search Activity Logs). Waits for the submission to chronicle/content-hub |
| Elastic | Already in the Elastic catalog (`doppler`), nothing to do |
| Microsoft Sentinel | Not possible for now. The activity log endpoint has no date filter, so a polling connector would load the same events at every run. Doppler can also push its logs to a generic HTTPS endpoint, which would need a receiver in Azure. |

The Google integration answers questions during an investigation. It does not collect logs continuously.

## Checks

- `mp validate`: 23 of 23. `mp test`: 5 of 5, against a simulated API (rate limit, wrong credentials, period filter).
- **Not tested on a real Doppler account or SecOps instance.**

Prepared with AI assistance.
