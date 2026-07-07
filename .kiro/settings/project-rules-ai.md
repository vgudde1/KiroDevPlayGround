# Project Steering Rules (AI/ML)

**Version:** 1.0  
**Last Updated:** June 11, 2026  
**Owner:** Architecture Team

AI/ML runtime rules derived from issues encountered across projects. Loaded by the `design-governance` power when working with AI, LLM, or agentic systems. Supplements the security-focused `ai-ml-security-standards.md`.

---

## LLM Prompting (Cloud-Agnostic)

- Set `max_tokens` high enough for detailed analysis. 4096 output tokens (~3000 words) is insufficient for analysing 20+ items. Check `stopReason == "max_tokens"` (Bedrock) or `finish_reason == "length"` (Azure OpenAI) to detect truncation.
- Avoid adversarial language in prompts ("Red Team", "attack", "exploit"). Content filters on both Bedrock and Azure OpenAI block responses with adversarial framing. Use professional compliance language for the same analysis.
- Put critical instructions in tool results, not buried in system prompts. LLMs follow instructions in the data they just received more reliably than instructions from earlier context.
- Always strip markdown code fences before JSON parsing. Models (especially Nova Lite) inconsistently wrap JSON responses in ` ```json ... ``` `. Pattern: strip leading ` ``` ` line and trailing ` ``` `.

## Bedrock-Specific

- `converse()` requires `toolConfig` on EVERY call once the message history contains `toolUse`/`toolResult` blocks — even on "summarise" follow-ups with no tool intent. Omitting it throws `ValidationException`.
- Bedrock Guardrails have ~1-2 TPS on-demand rate limit for `ApplyGuardrail`. Parallel agent architectures MUST: reduce parallelism, stagger calls with exponential backoff, or request a Service Quotas increase. Make guardrail attachment conditional (env var toggle) for dev environments.
- When tuning guardrail sensitivity for security/architecture content, lower VIOLENCE and MISCONDUCT filters to MEDIUM. Terms like "threat model", "attack vector", "penetration testing", "kill chain" trigger false positives at HIGH. Document the rationale in STRIDE/DREAD.
- Do NOT bypass guardrails entirely — tune sensitivity instead.
- After guardrail throttling, retry failed dimensions sequentially with 3s gaps after the parallel round completes.

## Azure OpenAI-Specific

- Azure OpenAI content filtering is enabled by default. If legitimate use cases are being blocked, request a content filter configuration change via Azure portal — do not attempt to bypass.
- Use deployment-specific endpoints, not the global endpoint. Each deployment has its own rate limits.

## AgentCore

- AgentCore Runtimes only support arm64 images (as of June 2026). Always build with `--platform linux/arm64`. On Apple Silicon this is native; on Intel/CI use buildx with QEMU.
- MCP servers must listen on port 8000 (`0.0.0.0:8000/mcp`). HTTP protocol agents (non-MCP) use port 8080. Do not override.
- AgentCore agents must use `BedrockAgentCoreApp` with `@app.entrypoint` and `app.run()`. They are not CLI scripts — payloads arrive via the framework, not `sys.argv`.
- The correct pip package for the AgentCore CLI is `bedrock-agentcore-starter-toolkit`, not `bedrock-agentcore-cli`.
- AgentCore's SDK-managed IAM roles are separate from Terraform-managed roles. New permissions (SSM, DynamoDB, S3) must be added to both via post-deploy scripts.
- Do NOT strip `playwright/driver/` from container packages. The Node.js driver is required even for CDP-only connections. Use `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1` to skip browser binaries while keeping the driver.
- Set browser session timeout to 300s, not the 1-hour default. Proactively renew before timeout. Cap auto-recovery attempts (max 3 per operation).

## AgentCore MCP Gateway

- Gateway targets REQUIRE `CredentialProviderConfigurations` with `CredentialProviderType: GATEWAY_IAM_ROLE`. There is no "no-auth" default for MCP server targets.
- `CredentialProvider.IamCredentialProvider.Service` must be `"bedrock-agentcore"` for MCP servers on AgentCore Runtime. Use `"execute-api"` for API Gateway, `"lambda"` for Lambda Function URLs.
- MCP server endpoint URL format: `https://bedrock-agentcore.{region}.amazonaws.com/runtimes/{url-encoded-ARN}/invocations?qualifier=DEFAULT`. In Terraform use `urlencode()`.
- The gateway service role needs both `bedrock-agentcore:InvokeAgentRuntime` (for targets) AND `bedrock-agentcore:InvokeGateway` (for the gateway itself).
- For SigV4-authenticated gateways, use `httpx.Auth` with per-request signing. Pre-signing headers at connection time does NOT work — SigV4 includes the request body hash. Use `mcp>=1.19.0` for the `auth` parameter on `streamablehttp_client`.
- MCP SDK `auth` parameter requires `mcp>=1.19.0`, which requires `uvicorn>=0.31.1`. Don't pin uvicorn to older versions.
- Do NOT use `nest_asyncio` with uvloop (uvicorn's default loop). It throws `ValueError: Can't patch loop of type <class 'uvloop.Loop'>`. Structure handlers as fully async end-to-end instead.
- AgentCore Gateway with MCP runtime targets has auth flow issues (as of June 2026). For production, use direct `InvokeAgentRuntime` SDK calls. Gateway is better for external MCP servers or Lambda targets. Re-evaluate quarterly.
- Gateway URL is chicken-and-egg with the research runtime. Use two-pass deploy: create runtimes + gateway first, then update research runtime with gateway URL via CLI. Add `lifecycle { ignore_changes = [template_body] }` in Terraform.

## Agentic Systems

- Don't retry long-running agent invocations at the orchestration layer (e.g. Step Functions retry, Logic Apps retry). The agent handles its own retries internally. External retries cause duplicate work and resource contention.
- Every "complete" status must have a deliverable. If guardrails force early termination, produce a partial result rather than nothing. Frontends polling for `complete && result` will hang forever on empty results.
- Include a kill switch for any agentic system. AWS: SSM Parameter Store. Azure: App Configuration feature flags. Both are free, work in containers, and activatable from the console in seconds. Cache lookups (e.g. 5s) to avoid excessive API calls. Fail open if unreachable.
- Scope automated crawling to the target domain plus an explicit allowlist of trusted document-hosting domains (Box, Google Drive, S3, SharePoint, Notion). Never crawl arbitrary external URLs from discovery.
- Agentic system prompts need iterative tuning from real runs. Observe behaviour, tighten instructions, repeat. A fixed graph with deterministic edges is a pipeline, not an agent.
- Optimise analyst cost, not orchestrator cost. 95%+ of LLM spend is in analysts receiving full context. The orchestrator overhead is negligible.
- Bound re-assessment/retry loops explicitly. Check a specific condition (e.g., `round_count == 1`) rather than a truthy flag that remains true on subsequent rounds. Unbounded loops on "context available" conditions run forever.
- Use camelCase in data contracts and API responses for agentic system outputs. Match the frontend's expected casing — don't mix camelCase and snake_case between orchestrator and renderer.

---

**Document Version:** 1.0  
**Last Updated:** June 11, 2026  
**Owner:** Architecture Team  
**Next Review:** September 2026  
**Changes:** v1.0 — New file. Consolidated AI/ML runtime rules from project-rules.md and project-rules-azure.md. Added Bedrock toolConfig, Nova fence stripping, guardrail rate limits/tuning, AgentCore arm64/ports, MCP gateway auth, SigV4 pattern, nest_asyncio/uvloop, and loop bounding from lessons learned.
