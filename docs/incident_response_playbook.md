# Account Compromise Response Playbook

## Initial triage
1. Confirm the account, identity provider, event timestamp, source network and affected systems.
2. Preserve authentication logs, email headers, endpoint telemetry and relevant audit records.
3. Validate the alert with the account owner through a separate trusted channel.

## Containment
1. Revoke active sessions and refresh tokens for a confirmed compromised account.
2. Reset credentials using the approved identity workflow and require multifactor authentication.
3. Disable or isolate the account only under the organization's incident process. Check for malicious inbox rules, OAuth grants, forwarding and privilege changes.

## Investigation and recovery
1. Search for the same source IP, user agent, device and indicators across identity and endpoint logs.
2. Identify accessed data, lateral movement and persistence. Record a timestamped evidence trail.
3. Restore access after validation, monitor for recurrence, notify the incident owner and document lessons learned.

## Phishing triage
Preserve the original message and headers. Inspect the sender and reply-to identities, URLs and attachments in approved isolated tooling. Do not click links or submit credentials. Search mailboxes for matching messages and remove confirmed malicious copies using the organization's procedures.
