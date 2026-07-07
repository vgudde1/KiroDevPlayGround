# Technology Placement Steering Standards

**Version:** 1.0  
**Last Updated:** February 23, 2026  
**Owner:** Architecture Team  
**Based on:** Severn Trent Technology Placement Policy (AMP8)

---

## Overview

This document defines the standards and decision framework for determining where applications and workloads should be hosted. It ensures placement decisions are deliberate, cost-effective, and aligned with organizational goals while balancing innovation with resilience and cost control.

---

## Core Principles

### 1. SaaS-First Strategy

**Principle:** Prioritize cloud-native, subscription-based software solutions.

**Rationale:**
- Reduces operational overhead
- Accelerates deployment
- Enhances user experience
- Provides automatic updates and scaling

**When to Use SaaS:**
- ✅ Standard business functions (CRM, ERP, HR)
- ✅ Commodity capabilities
- ✅ Rapid deployment needed
- ✅ Minimal customization required

**When NOT to Use SaaS:**
- ❌ Critical differentiation required
- ❌ Specific regulatory requirements not met
- ❌ Performance requirements not achievable
- ❌ Exit strategy concerns
- ❌ Industry-specific needs not addressed

**Supports:**
- Reliable, high-quality services
- Efficient operation
- Stakeholder engagement

### 2. Lean Towards Cloud

**Principle:** Default to public cloud unless there's a strong case against it.

**Strong Case Against:**
- Technically impossible
- Regulatorily forbidden
- Financially infeasible (significant TCO difference)

**Decision Criteria:**
- Focus on long-term TCO, not short-term pricing
- Ignore modest price differences between providers
- Consider strategic value over cost optimization

**Supports:**
- Service quality and reliability
- Environmental sustainability
- Operational efficiency
- Innovation and resilience

### 3. Dual Cloud Strategy

**Principle:** Two strategic cloud providers balance complexity with flexibility.

**Strategic Providers:**
1. **AWS** - Primary for Asset and Operations
2. **Azure** - Primary for Customer and Back Office (SAP)

**Rationale:**
- Mitigates concentration risk
- Provides vendor negotiation leverage
- Enables best-of-breed selection
- Avoids single point of failure

**Avoid:**
- ❌ More than two strategic providers (excess complexity)
- ❌ Single provider (concentration risk)

**Supports:**
- Service reliability
- Operational efficiency
- Innovation and resilience

### 4. Fenced Autonomy

**Principle:** Business units have independence within governance boundaries.

**Central IT Provides:**
- Cloud governance framework
- Approved provider list
- Supporting platforms
- Security and compliance guardrails

**Business Units Control:**
- Provider selection (within approved list)
- Implementation approach
- Support model
- Budget allocation

**Boundaries Requiring Central IT:**
- New provider evaluation
- Cross-LOB integrations
- Security exceptions
- Compliance requirements

**Supports:**
- Operational efficiency
- Stakeholder engagement
- Innovation

### 5. Data Gravity and Physics

**Principle:** Applications should be near their data and integrations.

**Considerations:**
- Locate apps in same cloud as primary data sources
- Minimize cross-cloud data transfer
- Reduce latency for real-time requirements
- Simplify integration complexity

**Edge Computing:**
- Deploy locally for:
  - Regulatory requirements
  - Security needs
  - Performance requirements
  - Resilience needs

**Supports:**
- Service quality and reliability

### 6. Managed Segregation

**Principle:** Align lines of business to preferred cloud providers.

**LOB Alignment:**

| Line of Business | Preferred Provider | Rationale |
|------------------|-------------------|-----------|
| Asset Management | AWS | Existing workloads, IoT/edge affinity |
| Operations | AWS | SCADA, operational systems |
| Customer | Azure | CRM integration, analytics |
| Back Office (SAP) | Azure | SAP RISE, Microsoft stack |
| Finance | Azure | SAP integration |
| HR | Azure | SAP integration |
| Procurement | Azure | SAP integration |

**Team Assignment:**
- Assign teams to projects based on LOB alignment
- Don't choose provider based on team availability
- Build cross-provider skills over time

**Supports:**
- Service reliability
- Operational efficiency
- Stakeholder engagement
- Innovation

### 7. Sovereign Migration

**Principle:** Migrate to UK operations for sovereignty and risk reduction.

**Requirements:**
- **Strategic:** UK regions (primary)
- **Approved:** EU-Ireland (acceptable)
- **Conditional:** EU-Amsterdam (service limitations)
- **Disallowed:** Americas, APAC, other EMEA

**Migration Approach:**
- Leverage maintenance windows
- Prioritize high-risk/high-criticality systems
- Low-risk systems may remain in EU

**Supports:**
- Service reliability
- Stakeholder engagement

### 8. Provider Differentiation

**Principle:** Exploit provider-specific capabilities for business benefit.

**Considerations:**
- Providers have natural affinities
- Proprietary features may provide advantage
- Balance lock-in risk with business value
- Standardization is not always optimal

**Provider Affinities:**

| Provider | Operations Style | Technology Stack | Strengths |
|----------|-----------------|------------------|-----------|
| AWS | DevOps, Traditional | LAMP, Java, IoT | Innovation, breadth |
| Azure | Traditional | Microsoft, SAP | Enterprise integration |
| On-Premises | Traditional | Legacy versions | Specific constraints |

**Supports:**
- Service quality
- Environmental sustainability
- Operational efficiency
- Stakeholder engagement
- Innovation

---

## Provider Classification

### Strategic Providers

**Definition:** Most strategic relationships, prioritized for workload placement.

| Provider | Category | Commercial Readiness | Preferred For |
|----------|----------|---------------------|---------------|
| **AWS** | Cloud | High | Asset, Operations, Back Office |
| **Azure** | Cloud | High | Customer, SAP (Finance, HR, Procurement) |

**Characteristics:**
- Full support from central IT
- Established governance
- Cost optimization programs
- Training and enablement
- Strategic roadmap alignment

### Approved Providers

**Definition:** Acceptable for general use but not strategic.

**Current Status:** None defined

**Characteristics:**
- Meet baseline requirements
- Less central support
- Use only when strategic providers don't fit
- Self-service model

### Conditionally Approved Providers

**Definition:** Permitted only for specific use cases.

| Provider | Category | Commercial Readiness | Allowed Use Cases |
|----------|----------|---------------------|-------------------|
| **Redcentric** | On-Premises | High | • Hybrid failover from cloud<br>• Cloud-incompatible solutions<br>• Licensing restrictions |
| **STW Edge Sites** | On-Premises | Medium | • OT/IT integration<br>• Edge computing requirements |
| **GCP** | Cloud | None | • Small-scale AI pilots (with AI policy approval) |
| **IBM Cloud** | Cloud | Zero | • Small-scale AI pilots (with AI policy approval) |

**Notes:**
- Redcentric: Assessing hyper-converged infrastructure for hybrid capability
- Edge Sites: Standards currently being defined
- GCP/IBM: Wider use assessed in 2027/28 framework renewal

### Disallowed Providers

**Definition:** Not permitted under any circumstances.

| Provider | Reason |
|----------|--------|
| **OCI (Oracle Cloud)** | Not evaluated, assess in 2027/28 |
| **Alibaba Cloud** | Regional restrictions |
| **Huawei Cloud** | Regional restrictions |
| **Tencent Cloud** | Regional restrictions |

### Unapproved Providers

**Definition:** Not yet evaluated.

**Process:**
1. Submit request to Enterprise Architecture team
2. Business case and technical evaluation
3. Security and compliance review
4. SARB approval required
5. Classification assigned

---

## Location Standards

### Strategic Locations

**UK Regions:**
- ✅ Primary choice for all workloads
- ✅ Meets sovereignty requirements
- ✅ Lowest latency for UK operations
- ✅ Regulatory compliance

### Approved Locations

**EU - Ireland:**
- ✅ Acceptable for most workloads
- ✅ GDPR compliant
- ✅ Good connectivity to UK
- ⚠️ Not sovereign

### Conditionally Approved Locations

**EU - Amsterdam:**
- ⚠️ Service availability limitations
- ⚠️ Use only if required services unavailable in UK/Ireland
- ⚠️ Document justification

### Disallowed Locations

- ❌ **EMEA (Other):** Compliance and connectivity concerns
- ❌ **North and Latin America:** Data sovereignty, latency
- ❌ **APAC:** Data sovereignty, latency

---

## Placement Decision Process

### Preparatory Work

**Gather Information:**

1. **Location Requirements:**
   - Specific location needs?
   - Latency considerations?
   - Data sovereignty requirements?
   - Acceptable alternatives?

2. **Application Stack:**
   - Runtime environment?
   - Middleware requirements?
   - Database technology?
   - Licensing restrictions?

3. **Integration Dependencies:**
   - Which applications integrate?
   - Where are they located?
   - Integration platform used?
   - Traffic volume?

4. **Data Sources:**
   - Where is data sourced from?
   - Data volume transferred?
   - Real-time vs batch?

5. **Data Sinks:**
   - Shared data stores?
   - Other applications consuming data?
   - Where are consumers located?

6. **Criticality:**
   - Business impact of downtime?
   - Resilience requirements?
   - Recovery time objectives?

### Step 1: Identify Preferred Provider

**Process:**
1. Determine Line of Business
2. Check LOB-to-provider alignment
3. Consider use case specifics
4. Rank-order if multiple matches

**Priority:**
- Use case alignment > LOB alignment

**Example:**
- Asset Management project → AWS (preferred)
- Customer project → Azure (preferred)
- SAP integration → Azure (preferred)

### Step 2: Consider Data Gravity

**Process:**
1. List all integration points
2. Identify provider for each
3. Estimate data volume per integration
4. Rank providers by data volume

**Data Gravity Table:**

| System | LOB | Current Location | Notes |
|--------|-----|------------------|-------|
| SAP ECC | Back Office | Azure | Migrating to RISE |
| Kraken | Customer | SaaS (AWS) | CRM system |
| GISST/ESRI | Asset | Azure/On-Prem | GIS platform |
| Site SCADA | Asset | Edge/On-Prem | Operational systems |
| ESCADA | Asset | On-Prem → Azure | In migration |
| Customer Analytics | Customer | Azure | Data platform |
| Salesforce FSM | Mixed | SaaS (AWS) | Field service |
| Netbase | Asset | Azure | Smart metering |
| Powercurve | Customer | Azure | Credit decisioning |

**Decision:**
- If Step 1 and Step 2 align → Strong indicator
- If misaligned → Proceed to Step 3

### Step 3: Consider Affinities

**Technical Affinities:**
- **AWS:** LAMP stack, Java, DevOps, IoT
- **Azure:** Microsoft stack, SAP, traditional ops
- **On-Premises:** Legacy software versions

**Evaluation:**
- How important are affinities vs data gravity?
- Can preferred provider meet requirements?
- License portability considerations?

**Rule:**
- Affinities may adjust ranking
- Cannot override strategic provider if feasible

### Step 4: Consider Technical Fit

**Team Skills:**
- Experience with providers?
- Learning curve impact?
- Delivery risk?

**Personal Preferences:**
- Architect familiarity?
- Confidence in provider fit?

**Rule:**
- ❌ Cannot override preferred provider if app CAN be delivered
- ✅ May adjust ranking among multiple preferred options

### Step 5: Consider Cost and Sustainability

**Cost Threshold:** $5,000/month

**Requirements:**
- Detailed cost estimate (provider calculator)
- Sustainability assessment
- Compare top 2-3 options if not strongly preferred

**Decision Criteria:**
- Significant cost difference → Adjust ranking
- Trivial differences → Ignore
- Focus on long-term TCO

**Sustainability:**
- Energy efficiency
- Carbon footprint
- Resource optimization
- Provider commitments

### Step 6: Filter Choices

**Location Filter:**
1. Check location requirements
2. Verify region availability
3. Confirm service availability in region
4. Verify instance types available

**If No Match:**
- Move to next in rank order
- If no preferred provider matches → Consult Enterprise Architecture

**Non-Preferred Provider Filters:**
- Check classification (approved, conditional, disallowed)
- Verify use case alignment
- Confirm data sensitivity compatibility
- Validate criticality requirements

### Step 7: Prepare Exit Approach

**Evaluate:**

1. **Licensing Constraints:**
   - Non-transferable licenses?
   - Bundled infrastructure dependencies?
   - Vendor-specific runtimes?

2. **Architecture Portability:**
   - Containerized?
   - Open standards used?
   - Abstraction layers present?
   - Proprietary service dependencies?

3. **Data Migration:**
   - Data volume?
   - Data format (proprietary vs standard)?
   - Integration dependencies?
   - Regulatory constraints?

**Adjust Ranking:**
- High exit difficulty → Lower ranking
- Easy portability → Maintain ranking

### Step 8: Prepare Justification

**Format:** Single paragraph

**Include:**
- Chosen provider
- LOB/use case alignment
- Integration/data gravity rationale
- Team experience
- Technical capabilities
- Exit considerations

**Example:**
```
I have chosen AWS because it is the preferred provider for the Asset 
Management LOB. The application integrates heavily with SCADA systems 
and IoT devices located at edge sites, with data flowing to AWS-based 
analytics platforms. While some integrations exist with Azure-based 
systems, the primary data gravity is towards AWS. The team has strong 
AWS experience, and AWS provides the required IoT and edge computing 
capabilities. The solution uses containerized architecture with minimal 
proprietary AWS services, providing good exit optionality.
```

---

## Decision Rights and Governance

### Decision Authority

**Solution Architect:**
- Initial placement recommendation
- Justification documentation
- Exception requests

**Technical Advisory Group (TAG):**
- Review placement decisions
- Provide technical guidance
- Approve standard placements

**Design Authority (DA):**
- Approve exceptions
- Resolve disputes
- Escalate to SARB if needed

**Strategic Architecture Review Board (SARB):**
- Approve provider/location changes
- Set strategic direction
- Final dispute resolution

### Governance Process

**Standard Placement:**
1. Architect follows 8-step process
2. Documents justification
3. Submits with design
4. TAG reviews and approves

**Exception Request:**
1. Architect identifies exception need
2. Documents business case
3. Submits to DA
4. DA reviews and decides
5. SARB escalation if needed

**Provider/Location Changes:**
1. Business case to SARB
2. Technical evaluation
3. Commercial assessment
4. SARB decision
5. Policy update

---

## Integration with Design Process

### Design Phase Requirements

**Placement Considerations Section:**
- Provider selection justification
- Location rationale
- Data gravity analysis
- Exit strategy
- Cost estimate (if >$5k/month)
- Sustainability assessment (if >$5k/month)

**Architecture Decision Record:**
- Document placement decision
- Alternatives considered
- Trade-offs evaluated
- Risks identified

### Review Checkpoints

**Initial Design Review:**
- Placement approach validated
- Data gravity confirmed
- Integration dependencies mapped

**Detailed Design Review:**
- Cost estimates reviewed
- Exit strategy assessed
- Sustainability evaluated

**Pre-Deployment Review:**
- Final placement confirmed
- Governance approvals obtained
- Monitoring plan established

---

## Cost Management

### Cost Estimation

**Required When:**
- Monthly cost > $5,000
- New strategic application
- Significant architecture change

**Estimation Tools:**
- AWS Pricing Calculator
- Azure Pricing Calculator
- Include: compute, storage, network, services

**Cost Components:**
- Infrastructure (compute, storage, network)
- Platform services (databases, analytics, AI)
- Data transfer (ingress/egress)
- Support and management
- Licensing (if applicable)

### Cost Optimization

**Strategies:**
- Reserved instances (1-3 year)
- Savings plans
- Spot instances (non-critical)
- Auto-scaling
- Right-sizing
- Storage tiering

**Monitoring:**
- Monthly cost reviews
- Budget alerts
- Anomaly detection
- Optimization recommendations

---

## Sustainability Considerations

### Assessment Required

**When:**
- Monthly cost > $5,000
- High compute/storage requirements
- AI/ML workloads
- Data-intensive applications

### Evaluation Criteria

**Energy Efficiency:**
- Provider renewable energy commitment
- Data center PUE (Power Usage Effectiveness)
- Carbon-neutral operations

**Resource Optimization:**
- Right-sizing compute
- Storage lifecycle policies
- Efficient algorithms
- Workload scheduling

**Provider Commitments:**
- AWS: Carbon neutral by 2040
- Azure: Carbon negative by 2030
- Renewable energy percentage

---

## Exception Process

### Valid Exception Reasons

**Technical:**
- Required capability unavailable
- Performance requirements not met
- Integration constraints
- Legacy system dependencies

**Regulatory:**
- Specific compliance requirements
- Data sovereignty mandates
- Industry certifications needed

**Financial:**
- Significant cost difference (>30%)
- Licensing restrictions
- Contractual obligations

**Operational:**
- Team capability constraints
- Timeline pressures (with mitigation plan)
- Support requirements

### Exception Request Process

1. **Document Exception:**
   - Standard being violated
   - Business/technical justification
   - Alternatives considered
   - Risk assessment
   - Mitigation plan
   - Duration (if temporary)

2. **Submit to DA:**
   - Include cost-benefit analysis
   - Provide timeline
   - Identify review date

3. **DA Review:**
   - Technical feasibility
   - Risk acceptability
   - Strategic alignment

4. **Decision:**
   - Approve with conditions
   - Reject with rationale
   - Request more information

5. **Document in ADD Section 2 (Architecture Decisions):**
   - Record decision
   - Include sunset plan (if temporary)
   - Set review date

---

## Review and Update Cycle

### Periodic Review

**Frequency:** Annual

**Scope:**
- Provider classifications
- Location options
- LOB alignments
- Cost thresholds
- Governance process

**Ownership:** SARB

### Event-Driven Review

**Triggers:**
- Framework renewal
- Strategic direction change
- Major provider changes
- Regulatory changes
- Significant incidents

**Process:**
1. Trigger identified
2. Impact assessment
3. Policy review
4. SARB approval
5. Communication
6. Update documentation

---

## Related Documents

- `~/.kiro/settings/technical-steering-standards.md` - General technical standards
- `~/.kiro/settings/integration-steering-standards.md` - Integration patterns
- `~/.kiro/settings/security-standards.md` - Security requirements
- `~/.kiro/settings/design-phase-automation.md` - Design process
- Technology DR Guardrail - Disaster recovery requirements

---

## Quick Reference

### Decision Tree

```
1. Is it a standard business function?
   YES → SaaS-first
   NO → Continue

2. What's the Line of Business?
   Asset/Operations → AWS preferred
   Customer → Azure preferred
   Back Office (SAP) → Azure preferred

3. Where is the primary data?
   AWS → AWS preferred
   Azure → Azure preferred
   Mixed → Evaluate volume

4. Can preferred provider meet needs?
   YES → Use preferred provider
   NO → Document exception

5. Location requirement?
   UK → Strategic
   EU-Ireland → Approved
   Other → Requires justification
```

### Provider Selection Matrix

| LOB | Preferred | Alternative | Justification Required |
|-----|-----------|-------------|----------------------|
| Asset | AWS | Azure | Data gravity, integration |
| Operations | AWS | Azure | Data gravity, integration |
| Customer | Azure | AWS | Data gravity, integration |
| Back Office | Azure | AWS | SAP integration |

### Cost Thresholds

- **< $5,000/month:** No detailed estimate required
- **≥ $5,000/month:** Detailed estimate + sustainability assessment
- **≥ $50,000/month:** SARB review required

---

**Document Version:** 1.0  
**Last Updated:** February 23, 2026  
**Based On:** Severn Trent Technology Placement Policy (AMP8, August 2025)  
**Owner:** Architecture Team  
**Next Review:** February 2027
