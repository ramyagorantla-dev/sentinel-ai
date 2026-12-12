# Network, DNS, and Suspicious URL Investigation

## Objective and limits
Assess URL and network indicators without visiting untrusted destinations from an analyst workstation. String heuristics can identify review signals but cannot establish domain reputation, payload safety, or current maliciousness. Sentinel's local URL analyzer does not follow redirects or query live threat-intelligence services.

## URL review checklist
- Parse the actual hostname and registrable domain; distinguish subdomains from the organization-controlled domain.
- Look for misspellings, homoglyph/punycode encoding, misleading brand strings, user-info before the host, unusual ports, excessive subdomains, and URL shorteners.
- Compare displayed link text with the destination, inspect encoded paths and query strings safely as text, and record any redirect chain only using approved isolated tooling.
- Consider domain age, certificate and DNS history, hosting context, and reputation only through approved sources. HTTPS indicates encrypted transport, not that a site is trustworthy.
- Do not submit internal URLs, credentials, or sensitive indicators to public services without authorization.

## Network correlation
Correlate DNS queries, proxy requests, TLS metadata, firewall events, endpoint process lineage, and identity events by timestamp, host, user, and destination. Look for first-seen destinations, unusual periodic connections, rare parent processes, unexpected egress, and a destination contacted shortly after suspicious email or endpoint activity.

## Investigation workflow
1. Preserve the original URL and source message or log entry; defang it in notes when practical.
2. Extract hostname, registrable domain, path, query, and observed timestamps without opening it.
3. Identify affected users and devices from mail, DNS, proxy, identity, and endpoint data.
4. Determine whether the URL was clicked, redirected, downloaded content, or received credentials; distinguish delivery from execution and compromise.
5. Use approved isolated analysis and reputation sources. Record provider, query time, and result because reputation can change.
6. Block or remove indicators only through authorized change controls, considering shared hosting and business impact.

## Caution
Do not label a URL malicious solely because it is long, uses a CDN, has a new domain, or contains words such as “login” or “secure.” Combine independent evidence and state what has not been checked.

## References
- CISA phishing guidance: https://www.cisa.gov/resources-tools/resources/phishing-guidance-stopping-attack-cycle-phase-one
- MITRE ATT&CK Initial Access: https://attack.mitre.org/tactics/TA0001/
- NIST SP 800-61 Rev. 3: https://csrc.nist.gov/pubs/sp/800/61/r3/final
