# Endpoint Malware and Ransomware Triage

## Safety and scope
This document supports defensive triage. Do not execute suspected files or commands. Follow the organization's incident-response plan and evidence-handling requirements. Isolation, shutdown, and remediation decisions belong to authorized responders because they can affect evidence and business operations.

## Potential signals
- Endpoint protection reports malware, suspicious behavior, exploit prevention, or tampering with security controls.
- Unexpected script or interpreter activity, unusual parent-child process relationships, unsigned or newly created binaries, or execution from temporary/user-writable paths.
- Rapid file modifications or renames, ransom-note creation, shadow-copy or backup interference, and unusual access across shares.
- Unusual service, scheduled task, startup item, remote management, or account creation activity.
- A process contacting an unfamiliar external host, especially after suspicious execution; validate the destination with approved reputation sources.

No single signal is conclusive. Administrative tools and software updaters can look unusual. Correlate process lineage, user, host role, file hash, signer, time, network, and change records.

## Initial response
1. Record alert identifiers, host, user, timestamps, detection name, process tree, file path/hash, network connections, and sensor health.
2. Preserve endpoint and network telemetry. Capture volatile evidence when the response plan and tools allow.
3. Determine whether encryption or destructive activity is ongoing. Consult the incident commander about isolation; avoid powering off unless policy or immediate safety requires it.
4. Identify related hosts, accounts, shares, and backups. Scope by hashes, process behavior, domains, IPs, and event sequence.
5. If ransomware is suspected, protect backup systems and recovery credentials, assess business impact, and use the approved escalation and communications process.
6. Rebuild or restore only after scope and persistence are assessed. Validate backups before restoration and monitor for recurrence.

## Evidence and analysis
Keep originals and record collection time, source, collector, and hash where applicable. Use isolated analysis environments for samples. Do not upload confidential files to public scanning services without authorization. Treat filenames, command lines, and file contents as untrusted evidence.

## ATT&CK mapping
Map observed behavior to ATT&CK only when evidence supports the behavior. Examples may include execution, persistence, defense impairment, credential access, lateral movement, command and control, exfiltration, or impact. Mapping is a shared descriptive vocabulary; it is not a verdict that an intrusion occurred.

## References
- NIST SP 800-61 Rev. 3: https://csrc.nist.gov/pubs/sp/800/61/r3/final
- MITRE ATT&CK Enterprise: https://attack.mitre.org/matrices/enterprise/
- CISA ransomware guidance: https://www.cisa.gov/stopransomware
