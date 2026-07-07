# Project Steering Rules (AWS)

**Version:** 2.0  
**Last Updated:** June 11, 2026  
**Owner:** Architecture Team

AWS-specific rules derived from issues encountered across projects. Loaded by the `aws-governance` power when working with AWS services.

---

## AWS Cognito (SPA Integration)

- Never use OIDC auto-discovery with Cognito. Always provide metadata explicitly (authorization_endpoint, token_endpoint, userinfo_endpoint, jwks_uri) because Cognito's hosted UI does not return CORS headers on `/.well-known/openid-configuration`.
- Always send `user.id_token` in the Authorization header, not `user.access_token`. API Gateway's `COGNITO_USER_POOLS` authorizer validates the ID token (which has `aud`), not the access token.
- Build Cognito logout URLs manually with `client_id` and `logout_uri` query parameters. Standard OIDC `end_session_endpoint` does not work with Cognito.
- Cognito `sub` claims are random UUIDs. Seed data must map real Cognito user subs after user creation, not use hardcoded placeholder IDs.

## AWS API Gateway (CORS)

- Always add `aws_api_gateway_gateway_response` resources for `UNAUTHORIZED`, `ACCESS_DENIED`, `DEFAULT_4XX`, and `DEFAULT_5XX` with `Access-Control-Allow-Origin` headers. Without these, the browser blocks error responses entirely.
- OPTIONS methods must always use `authorization = "NONE"` with MOCK integration. Preflight requests never carry auth tokens.

## Terraform (AWS-Specific)

- The `awsApplication` tag value must come from `aws_servicecatalogappregistry_application.main.application_tag["awsApplication"]` (Resource Groups ARN), not `.arn` (ServiceCatalog ARN). Using the wrong ARN means myApplications won't discover the resources.
- S3 state bucket names must include the AWS account ID for global uniqueness (e.g. `merlin-terraform-state-${account_id}`).
- API Gateway: every resource (including parent path segments like `/external`) must have at least an OPTIONS method. A resource with no methods causes `CreateDeployment` to fail with "No integration defined for method". Always add the CORS module to parent resources, not just leaf resources. Any manually-created methods/integrations (outside the `for_each`) must be added to the deployment's `depends_on`.
- KMS key policies must not use bare `arn:aws:iam::ACCOUNT:root` as Principal without a condition — Security Hub flags this as "publicly accessible". Use `EnableIAMPolicies` pattern: root principal with `Condition: { StringEquals: { "aws:PrincipalAccount": ACCOUNT_ID } }`.
- GuardDuty: enable all protection features (Lambda, EKS Runtime, Runtime Monitoring) even if not using those services — they cost $0 when no matching resources exist and prevent Security Hub high-severity findings.
- After deploying Lambda functions, verify they return real data — not placeholder responses. Terraform's `source_code_hash` will overwrite Lambda code on every apply if the placeholder zip changes. Either add `lifecycle { ignore_changes = [filename, source_code_hash] }` after the first deploy, or always redeploy Lambdas via the deploy script after `terraform apply`.

## Lambda Packaging & Deployment

- Always install pip dependencies into the Lambda zip with `--platform manylinux2014_x86_64 --only-binary=:all: --implementation cp --python-version 3.12`. macOS binary wheels do not work on Lambda's Amazon Linux runtime.
- Verify the correct import API for any Python library before using it. Example: `ulid-py` uses `ulid.new()`, not `ULID()`.
- Deploy Lambda packages over ~50MB via S3 (`--s3-bucket` / `--s3-key`), not direct upload. The direct upload limit is 67MB; S3-based deploy supports up to 250MB unzipped.
- Keep heavy dependencies (Playwright, browser drivers) in Docker containers, not Lambda. Use the "thin agent + Lambda" pattern: the container crawls, Lambda thinks.
- Set Lambda timeout to 2.5× the expected execution time (e.g. 300s timeout for a 120s target). Never set timeout equal to target.
- Exclude subdirectories with independent deployment targets (containers, separate Lambdas) from the main Lambda zip. Use explicit `-x` patterns. A `requirements.txt` inside the zip is treated by Inspector as declarative evidence of what's deployed — even if nothing installs from it in that Lambda context.
- Do NOT strip `playwright/driver/` from Lambda/container packages. The Node.js driver is required even for CDP-only connections. Use `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1` to skip browser binaries while keeping the driver.

## DynamoDB

- Strip DynamoDB key fields from API responses using prefix matching: `{k: v for k, v in item.items() if not k.startswith(("PK", "SK", "GSI"))}`. Never enumerate specific key names — new GSIs will be missed.
- Seed data field names must exactly match Pydantic model field names. A mismatch (e.g. `total_di` vs `base_di`) silently produces empty/missing values.
- Seed data must include all fields used in frontend filters. Missing boolean fields like `is_active` evaluate as falsy and silently hide records.
- Use deterministic IDs (`uuid5` with a namespace) for seed data that should be idempotent on re-run. Random UUIDs (`uuid4`) create duplicates on every execution.
- DynamoDB rejects Python floats. Convert all floats to `Decimal(str(value))` before writes. Convert back to float in GET responses for JSON serialisation.
- Always use expression attribute names (`#name`) in `UpdateExpression` for all field names — not just known reserved words. DynamoDB has 573 reserved keywords including `name`, `status`, `count`, `size`, `type`, `key`, and `value`. Using bare field names causes `ValidationException` at runtime with no warning at write time.
- Never use `Limit` on DynamoDB `scan` with `FilterExpression`. `Limit` caps items *scanned*, not items *returned*. A scan of 25 items in a single-table design may return 0 matching items if the first 25 are different entity types. Use `Limit` only on `query` (where all items match the key condition). For scans with filters, omit `Limit` and paginate via `LastEvaluatedKey`.
- When DynamoDB is encrypted with a customer-managed KMS key (CMK), **every IAM role that reads or writes to the table** must have `kms:Encrypt`, `kms:Decrypt`, and `kms:GenerateDataKey` on that key — including Step Functions execution roles, EventBridge targets, and any service integration that writes directly (not just Lambda roles).

## boto3 / AWS SDK

- Always pass `region_name=` explicitly to `boto3.resource()` and `boto3.client()` in containers. Don't rely on environment variables — they may not propagate.
- Set explicit `read_timeout` on boto3 clients calling long-running services. The default 60s is insufficient for agent invocations or Step Functions. Use `Config(read_timeout=900)`.
- `invoke_agent_runtime` returns a `StreamingBody`, not a string. Check `hasattr(response_body, "read")` and call `.read().decode("utf-8")` before parsing.
- When using AWS services less than 6 months old, verify the pinned boto3 version includes the service definition. `bedrock-agentcore` requires boto3 ~1.38+. Pin to a version that includes all required services.

## S3

- Every S3 bucket must have a bucket policy denying `s3:*` when `aws:SecureTransport` is `false`. This applies to all buckets regardless of data classification, including Terraform state buckets, log buckets, and frontend hosting buckets. No exceptions.
- S3 pre-signed URLs authenticate the request but do not bypass CORS. The bucket must have an explicit CORS configuration allowing the browser's origin for pre-signed URL access from frontends.
- Always create the S3 client with a regional endpoint (`endpoint_url=f"https://s3.{region}.amazonaws.com"`) when generating presigned URLs for browser upload. The global endpoint (`s3.amazonaws.com`) returns a 307 redirect for regional buckets, which browsers block as a cross-origin redirect.
- Do not include SSE headers (`ServerSideEncryption`, `SSEKMSKeyId`) in presigned URL `Params` unless the frontend will send those exact headers. If the bucket has default encryption configured, objects are encrypted automatically without client-side headers — omit them from `generate_presigned_url`.

## AWS PaaS Security

**Lambda Security:**
- Lambda function URLs must use `AWS_IAM` auth type for internal services — never `NONE` unless behind CloudFront with WAF.
- Use API Gateway with Cognito/IAM authorizers for public-facing Lambda endpoints.
- Set reserved concurrency to prevent a single function consuming the account's concurrency limit (DoS to other functions).
- Validate all event inputs regardless of trigger source (API Gateway, SQS, S3, EventBridge). Do not trust event structure.
- Configure dead-letter queues for all async invocations (unprocessed events must not be silently dropped).
- Use Lambda Powertools for structured logging, tracing, and input validation.

**SQS / EventBridge Security:**
- Use dead-letter queues with `maxReceiveCount` set (typically 3-5 retries before DLQ).
- Set message retention appropriate to processing SLA (not the 14-day maximum unless justified).
- Implement idempotency for all message consumers (use DynamoDB conditional writes or Powertools idempotency).
- Validate and sanitize message content before processing — messages from other accounts/services are untrusted input.

**API Gateway Security:**
- Enable throttling: set per-method and per-client rate limits appropriate to the API's purpose.
- Use usage plans with API keys for third-party consumers (in addition to IAM/Cognito auth).
- Set integration timeout appropriately (max 29 seconds for REST APIs).
- Enable request validation (body, query parameters, headers) at the gateway level.
- Attach WAF with Bot Control + IP Reputation managed rule groups to all public API stages.

**Step Functions:**
- Use IAM execution roles scoped to minimum required actions per state machine.
- Store credentials in Secrets Manager — never in state machine definition or input payloads.
- Validate inputs at state machine entry using JSONPath choice states or input transformation.
- Enable CloudWatch Logs for execution history (set log level to `ERROR` minimum, `ALL` for sensitive workflows).
- Implement error handling with Retry + Catch patterns on every task state.

**Session Management (application-level):**
- Use DynamoDB or ElastiCache (Redis) for session storage — never local filesystem or in-memory on multi-instance deployments.
- Set session cookies: `Secure`, `HttpOnly`, `SameSite=Strict`.
- Session timeout: 15-30 minutes for sensitive applications.
- Regenerate session ID after authentication (prevent session fixation).
- Implement CSRF protection with anti-forgery tokens for all state-changing operations.

## WebSocket (AWS-Specific)

- `PostToConnection` does NOT work through an `execute-api` VPC endpoint with private DNS. The endpoint intercepts DNS but returns `ForbiddenException` for WebSocket management API calls. Remove the execute-api endpoint; WebSocket callbacks route via NAT Gateway (TLS 1.3, AWS backbone). Document this exclusion in the AAD with security justification.
- When CloudFront proxies API requests, set the frontend API base URL to the relative path (`/v1`), not the API Gateway URL. Using the CloudFront relative path is same-origin — no CORS, no preflight.
- When CloudFront proxies to an API Gateway origin, set `origin_path = "/${var.environment}"` (the stage name). Without this, CloudFront forwards `/api/v1/...` but API Gateway expects `/{stage}/api/v1/...`, returning 403 for every request.

## Inspector Finding Triage

- **Source of truth:** Always query Security Hub (`securityhub get-findings`), not Inspector API directly. Inspector findings may not be visible via `inspector2 list-findings` on member accounts when Inspector is managed by an Organizations delegated admin.
- **Scan lag:** Inspector's package inventory updates are not instant after a deploy. Findings referencing OLD package versions (check `VulnerablePackages.Version` in the finding detail) may persist for up to 24 hours. Findings auto-resolve on the next scan cycle. Do not panic-remediate based on stale scan data.
- **Artifact scanning:** Inspector scans `requirements.txt` and `METADATA` files inside Lambda zips as declarative evidence. Ensure all dependency files are either current or excluded from deployment artifacts.

---

**Document Version:** 2.0  
**Last Updated:** June 11, 2026  
**Owner:** Architecture Team  
**Next Review:** September 2026  
**Changes:** v2.0 — Extracted from project-rules.md into dedicated AWS file. Added Lambda zip exclusions, Inspector triage, WebSocket VPC endpoint, boto3 version verification, and CloudFront origin_path rules from lessons learned.
