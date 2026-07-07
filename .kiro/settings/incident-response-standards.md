# Incident Response Standards

**Version:** 1.0  
**Last Updated:** May 1, 2026  
**Owner:** Security Team

---

## Overview

This document defines the organisation-wide incident response plan. Per-project IR procedures (in Operations & Recovery Guides) must align with this plan. All team members must know how to recognise and escalate a security incident.

---

## Incident Classification

### Severity Levels

| Severity | Definition | Examples | Response Time | Update Cadence |
|---|---|---|---|---|
| SEV-1 Critical | Active breach, data exfiltration, or service-wide outage | Confirmed data breach, ransomware, credential compromise at scale | 15 minutes | Every 30 minutes |
| SEV-2 High | Likely breach or significant security degradation | Unauthorised access detected, vulnerability actively exploited, single-service outage | 1 hour | Every 2 hours |
| SEV-3 Medium | Potential security issue requiring investigation | Suspicious activity in logs, failed brute-force attempts, policy violation | 4 hours | Daily |
| SEV-4 Low | Minor security event, no immediate risk | Informational alerts, minor policy drift, non-critical vulnerability | Next business day | Weekly |

---

## IR Team Structure

### Core IR Team

| Role | Responsibility | Primary | Backup |
|---|---|---|---|
| Incident Commander | Owns the incident, coordinates response, makes decisions | CISO | Security Architect |
| Technical Lead | Leads technical investigation and containment | Security Architect | Senior Developer (on-call) |
| Communications Lead | Manages internal/external communications | Head of Operations | CISO |
| Scribe | Documents timeline, actions, and decisions | Assigned per incident | — |

### Extended Team (engaged as needed)

- Legal Counsel — data breach notification, regulatory obligations
- DPO — GDPR breach assessment and ICO notification
- Cloud Platform Team — AWS account-level actions, IAM changes
- Application Team — application-specific investigation and fixes

### On-Call Rotation

- ✅ 24/7 on-call rotation via PagerDuty/Opsgenie
- ✅ On-call engineer is first responder for SEV-1 and SEV-2
- ✅ Escalation to Incident Commander within 15 minutes for SEV-1
- ✅ On-call runbooks accessible without VPN (use Opsgenie/PagerDuty notes)

---

## Response Procedures

### Phase 1: Detection & Triage

**Sources:**
- MS Sentinel alerts (SIEM correlation rules)
- AWS Security Hub findings (critical/high)
- AWS GuardDuty alerts
- Zscaler threat alerts (web/proxy layer)
- BeyondTrust session alerts (privileged access anomalies)
- PagerDuty/Opsgenie alerts (application monitoring)
- Manual reports (team members, customers, external parties)

**Triage Steps:**
1. Classify severity using the table above
2. Create incident channel (Teams: `#incident-YYYY-MM-DD-brief-name`)
3. Assign Incident Commander and Scribe
4. Begin incident timeline document

### Phase 2: Containment

**Immediate containment (SEV-1/SEV-2):**

**AWS:**
- ✅ Isolate affected resources (security group deny-all, NACL block)
- ✅ Revoke compromised credentials (IAM, Cognito, Secrets Manager)
- ✅ Block malicious IPs (WAF, Zscaler, security groups)
- ✅ Snapshot affected EC2 instances/EBS volumes before termination (forensics)
- ✅ Preserve CloudTrail, VPC Flow Logs, and application logs

**Azure:**
- ✅ Isolate affected resources (NSG deny-all, Azure Firewall block)
- ✅ Revoke compromised credentials (Entra ID, Key Vault, Managed Identity)
- ✅ Disable compromised user/service principal accounts in Entra ID
- ✅ Block malicious IPs (Azure Front Door WAF, Zscaler, NSGs)
- ✅ Snapshot affected VM disks before termination (forensics)
- ✅ Preserve Activity Log, NSG Flow Logs, and application logs (Log Analytics)

**Both clouds:**
- ✅ Disable compromised user accounts (Entra ID, Cognito)
- ✅ Terminate active BeyondTrust privileged sessions if compromise suspected
- ✅ Rotate all credentials managed by BeyondTrust for affected scope
- ✅ Review session recordings for affected timeframe

**Prohibited during containment:**
- ❌ Rebooting or terminating instances before forensic snapshot
- ❌ Deleting logs or modifying log retention
- ❌ Communicating externally without Communications Lead approval

### Phase 3: Eradication

- ✅ Identify root cause
- ✅ Remove attacker access (all accounts, all regions)
- ✅ Patch exploited vulnerability
- ✅ Rotate all potentially compromised secrets
- ✅ Verify no persistence mechanisms (IAM users, Lambda functions, scheduled tasks)
- ✅ Scan for lateral movement using AWS Detective and MS Sentinel

### Phase 4: Recovery

- ✅ Restore from known-good backups (verify backup integrity)
- ✅ Redeploy affected services from CI/CD (not manual fixes)
- ✅ Gradually restore traffic (canary/blue-green)
- ✅ Monitor closely for 72 hours post-recovery
- ✅ Confirm all security controls are operational

### Phase 5: Post-Incident Review

**Timeline:** Within 5 business days of incident closure.

**Blameless post-incident review must include:**
- ✅ Incident timeline (detection → containment → eradication → recovery)
- ✅ Root cause analysis (5 Whys or Fishbone)
- ✅ What went well
- ✅ What could be improved
- ✅ Action items with owners and deadlines
- ✅ Metrics: time to detect (TTD), time to contain (TTC), time to recover (TTR)

**Output:** Post-incident report stored in `docs/incidents/PIR-YYYY-MM-DD-brief-name.md`

---

## Communication Templates

### Internal Escalation (SEV-1/SEV-2)

```
SECURITY INCIDENT — [SEV-1/SEV-2]
Time detected: [UTC timestamp]
Affected systems: [list]
Current status: [Investigating / Containing / Eradicating / Recovering]
Incident Commander: [name]
Incident channel: #incident-[name]
Next update: [time]
```

### Customer Notification (if data breach confirmed)

```
Subject: Security Incident Notification — [Service Name]

We are writing to inform you of a security incident affecting [service].

What happened: [brief description]
When: [date/time range]
What data was affected: [categories of data]
What we have done: [containment and remediation actions]
What you should do: [recommended actions — password reset, monitor accounts]
Contact: [security team email]

We will provide further updates as our investigation progresses.
```

### ICO Notification (GDPR — within 72 hours)

- ✅ DPO leads ICO notification
- ✅ Use ICO's online breach reporting tool
- ✅ Include: nature of breach, categories of data, approximate number of records, likely consequences, measures taken
- ✅ Document decision rationale if notification is not required (risk assessment)

---

## Forensics

### Evidence Preservation

**AWS:**
- ✅ Snapshot EBS volumes before any remediation
- ✅ Export CloudTrail logs to dedicated forensics S3 bucket (immutable, separate account)
- ✅ Export VPC Flow Logs for affected VPCs

**Azure:**
- ✅ Snapshot VM disks before any remediation
- ✅ Export Activity Log to dedicated forensics Storage Account (immutable, separate subscription)
- ✅ Export NSG Flow Logs for affected NSGs

**Both clouds:**
- ✅ Export MS Sentinel query results for affected timeframe
- ✅ Export BeyondTrust session recordings for affected accounts
- ✅ Preserve Zscaler logs for affected users/timeframe
- ✅ Enable S3 Object Lock / Azure Blob immutability on forensics storage (WORM)

**Prohibited:**
- ❌ Analysing evidence on production systems
- ❌ Modifying or deleting any logs during investigation
- ❌ Sharing forensic evidence outside the IR team without Incident Commander approval

### Chain of Custody

- ✅ Log who accessed forensic evidence, when, and why
- ✅ Use SHA-256 hashes to verify evidence integrity
- ✅ Store evidence for minimum 12 months (or as required by legal)

---

## Simulation & Testing

### Tabletop Exercises

- ✅ Quarterly tabletop exercises (minimum)
- ✅ Rotate scenarios: data breach, ransomware, insider threat, supply chain compromise
- ✅ Include cross-functional participants (security, dev, ops, legal, comms)
- ✅ Document findings and update IR plan

### Automated Testing

- ✅ Monthly: Verify alerting pipeline (Sentinel → PagerDuty) with synthetic events
- ✅ Monthly: Verify forensic snapshot automation works
- ✅ Quarterly: Test backup restoration for critical systems

---

## IR Metrics

| Metric | Target | Measurement |
|---|---|---|
| Mean Time to Detect (MTTD) | < 15 minutes (SEV-1), < 1 hour (SEV-2) | Sentinel alert timestamp vs. event timestamp |
| Mean Time to Contain (MTTC) | < 1 hour (SEV-1), < 4 hours (SEV-2) | Containment action timestamp vs. detection |
| Mean Time to Recover (MTTR) | < 4 hours (SEV-1), < 24 hours (SEV-2) | Service restoration vs. detection |
| Post-incident review completion | 100% within 5 business days | PIR document created |
| Tabletop exercise cadence | Quarterly | Exercise log |

---

## Exception Process

Deviations from this IR plan require CISO approval. There are no exceptions to evidence preservation requirements during an active incident.

---

## Review & Updates

### Review Schedule

- **After every SEV-1/SEV-2 incident:** Update based on post-incident findings
- **Quarterly:** Review with tabletop exercise findings
- **Annually:** Full IR plan refresh

---

## Related Documents

- `~/.kiro/settings/security-governance-standards.md`
- `~/.kiro/settings/security-monitoring-standards.md`
- `~/.kiro/settings/design-phase-automation.md` (Operations & Recovery Guide)
- `~/.kiro/settings/technical-steering-standards.md`

---

**Document Version:** 1.0  
**Last Updated:** May 1, 2026  
**Owner:** Security Team  
**Next Review:** August 2026
