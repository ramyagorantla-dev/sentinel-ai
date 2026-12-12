# Identity and Authentication Threat Detection

## Detection objective
Identify suspicious authentication patterns while accounting for expected user behavior, network changes, service accounts, and logging gaps. Authentication anomalies are leads for investigation, not proof of account compromise.

## Useful events and fields
Collect event time in a consistent timezone, user or service principal, source IP and network, device identifier, user agent, authentication result and reason, authentication method, MFA result, application/resource, session or correlation ID, and risk signals. Retain both successful and failed events and document parser field mappings.

## Detection patterns
- **Password guessing or brute force:** repeated failures for one account or many accounts from a source over a defined rolling window. Tune thresholds to the identity provider and baseline; account for NAT, shared egress, scanners, and mistyped credentials.
- **Password spraying:** a source attempts a small number of common passwords across many accounts. Look for distributed low-and-slow failures and unusual account breadth, not only a high per-user count.
- **Failure followed by success:** failures followed by success for the same account, especially from a new device, ASN, geography, or application. Correlate timestamps and session identifiers; success alone does not establish compromise.
- **MFA fatigue or suspicious approval:** repeated prompts, denials followed by approval, unexpected factor enrollment, or unusual recovery activity. Confirm with the account owner through a trusted channel.
- **Unusual session or token activity:** new device, impossible or unlikely travel, anomalous session reuse, unfamiliar OAuth consent or refresh token behavior. Validate against VPNs, proxies, mobile routing, and known travel.
- **Privilege change:** new role assignment, privileged group membership, MFA removal, password reset, or new authentication factor near a suspicious login.

## Investigation steps
1. Preserve source events and verify event-time ordering, timezone, and completeness.
2. Establish a baseline for the identity, device, source, application, and relevant time window.
3. Correlate failures and successes by account and source; also examine distributed sources targeting many accounts.
4. Review MFA, device registration, password reset, OAuth consent, privilege changes, mailbox rules, and downstream application access.
5. Ask the user through a separate trusted channel about the event and any prompt or credential interaction.
6. If compromise is supported by evidence, follow the organization's containment process to revoke sessions and credentials, preserve logs, and investigate persistence and data access.

## False-positive controls
Do not use a fixed count without a time window. Account for shared NAT, corporate VPN exits, identity-provider retries, service accounts, test systems, clock skew, and legitimate travel. A rule should state its window, grouping keys, exclusions, and evidence needed for escalation.

## References
- MITRE ATT&CK Enterprise tactics and techniques: https://attack.mitre.org/matrices/enterprise/
- MITRE ATT&CK Credential Access: https://attack.mitre.org/tactics/TA0006/
- NIST SP 800-61 Rev. 3: https://csrc.nist.gov/pubs/sp/800/61/r3/final
