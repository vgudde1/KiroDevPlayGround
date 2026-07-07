# Project Steering Rules (Azure)

**Version:** 2.0  
**Last Updated:** June 11, 2026  
**Owner:** Architecture Team

Azure-specific rules derived from issues encountered across projects. Loaded by the `azure-governance` power when working with Azure services.

---

## Terraform (Azure-Specific)

- Storage Account state backend names must include the subscription ID for global uniqueness.
- Use `lifecycle { prevent_destroy = true }` on Key Vault resources in production — Key Vault soft-delete can't be disabled.
- Azure resource names have strict length/charset limits per resource type. Validate early.

## Entra ID / Authentication

- Always enable App Service Authentication (EasyAuth) for Web Apps and Function Apps. Disable anonymous access unless explicitly approved and documented in ADD Section 2.
- Use Managed Identity for all service-to-service auth — never client secrets or connection strings with embedded credentials.
- For Function Apps: use function-level keys only when Entra ID is not feasible. Store keys in Key Vault, rotate every 90 days, and use separate keys per environment.
- Validate all authorization decisions server-side. Never rely solely on client-side checks.

## Azure Functions

**HTTP Triggers:**
- Use function-level authorization as minimum. Add Entra ID authentication or APIM gateway for any public-facing endpoint.
- Validate all input parameters and request bodies. Reject unexpected fields.
- Restrict allowed HTTP methods to only those required.
- Set request size limits appropriate to the function's purpose.
- Use API Management as a gateway for additional security layers (rate limiting, IP filtering, OAuth validation).

**Queue / Service Bus Triggers:**
- Use Managed Identity for queue/topic connections (not connection strings).
- Implement poison message handling with dead-letter queues.
- Set appropriate message TTL to prevent stale message processing.
- Validate and sanitize message content before processing.
- Implement idempotency for all message processing (use message deduplication IDs or conditional writes).
- Use session-enabled queues for ordered processing when required.

**Timer Triggers:**
- Ensure timer-triggered functions are idempotent — safe to re-execute if triggered unexpectedly.
- Use distributed locks (Azure Blob leases or Cosmos DB) to prevent concurrent execution in scaled-out scenarios.
- Monitor for unexpected executions (alert on execution count anomalies).
- Implement circuit breakers for external dependencies called by timer functions.

**Blob / Event Grid Triggers:**
- Validate blob content before processing (check file headers, not just extensions).
- Enforce file type and size restrictions. Reject unexpected content types.
- Enable Defender for Storage malware scanning on upload containers.
- Use Managed Identity for Storage account access.
- Implement event filtering to process only relevant events (use Event Grid subject/type filters).
- Set appropriate retry policies with exponential backoff.

## Azure Logic Apps

**HTTP Request Triggers:**
- Enable SAS authentication for HTTP triggers.
- Implement IP filtering using the allowed caller IP addresses setting.
- Add Entra ID OAuth authentication where possible.
- Validate request schemas using JSON schema validation as the first workflow step.
- Implement request throttling using the sliding window concurrency pattern.

**Connectors:**
- Use Managed Identity for all Azure service connectors.
- Store connector credentials in Key Vault — never in Logic App parameters or app settings.
- Use API connections with Entra ID authentication when available.
- Implement least-privilege permissions for all service accounts used by connectors.
- Review and rotate connector credentials on the same 90-day schedule as other secrets.

**Workflow Parameters:**
- Never store secrets in workflow parameters. Mark sensitive parameters with the `securestring` type.
- Reference secrets from Key Vault using the Key Vault connector or managed API connection.
- Validate parameter inputs at the start of the workflow before any processing.

**Data Handling:**
- Set `secureInput` and `secureOutput` to `true` for actions that handle sensitive data.
- Implement data retention policies for workflow run history.
- Disable run history for highly sensitive workflows (configure via diagnostic settings).
- Use Standard Logic Apps with VNet integration for data residency requirements (ISE is retired).

## Azure Web Apps

- Always enable HTTPS Only setting. Implement HSTS with `Strict-Transport-Security: max-age=31536000; includeSubDomains`. Add `preload` directive for public-facing sites.
- Set minimum TLS version to 1.2 (standard is TLS 1.3 where supported). Disable TLS 1.0 and 1.1.
- Disable remote debugging in production. Enable only temporarily in non-production with IP restriction.
- For APIs requiring strong authentication: enable client certificate authentication. Validate certificate subject, issuer, and thumbprint.
- Session management: use Secure, HttpOnly, SameSite=Strict cookies. Set session timeout to 15-30 minutes. Regenerate session IDs after authentication. Use anti-forgery tokens for all state-changing operations.
- Always On apps are DDoS targets — combine with WAF and rate limiting.

## Azure Storage

- Enable Defender for Storage for malware scanning on blob upload containers.
- Enforce secure transfer required (`supportsHttpsTrafficOnly: true`).
- Use Private Endpoints for all storage accounts; disable public blob access (`allowBlobPublicAccess: false`).
- Configure IP restrictions as defence-in-depth even when Private Endpoints are in use.

## Cosmos DB

_(To be populated from project experience)_

## Azure Container Apps / AKS

_(To be populated from project experience)_

---

**Document Version:** 2.0  
**Last Updated:** June 11, 2026  
**Owner:** Architecture Team  
**Next Review:** September 2026  
**Changes:** v2.0 — Removed duplicated generic rules (React, Terraform generic, Process, Agentic Systems, LLM) now in project-rules.md and project-rules-ai.md. This file is now Azure-specific only.
