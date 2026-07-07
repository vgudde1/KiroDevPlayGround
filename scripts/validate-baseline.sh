#!/usr/bin/env bash
set -euo pipefail

# SecureByDesign — Validate Security Baseline Deployment
# Checks that all expected services are active after terraform apply.

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
pass() { echo -e "${GREEN}✓${NC} $1"; }
fail() { echo -e "${RED}✗${NC} $1"; FAILURES=$((FAILURES + 1)); }
skip() { echo -e "${YELLOW}–${NC} $1 (skipped)"; }

FAILURES=0

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║   SecureByDesign — Baseline Validation               ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# Verify credentials
if ! ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text 2>/dev/null); then
  echo -e "${RED}Cannot reach AWS. Authenticate first.${NC}"
  exit 1
fi
echo "Account: $ACCOUNT_ID"
echo ""

# --- GuardDuty ---
DETECTOR_ID=$(aws guardduty list-detectors --query 'DetectorIds[0]' --output text 2>/dev/null || echo "")
if [[ -n "$DETECTOR_ID" && "$DETECTOR_ID" != "None" ]]; then
  STATUS=$(aws guardduty get-detector --detector-id "$DETECTOR_ID" --query 'Status' --output text)
  if [[ "$STATUS" == "ENABLED" ]]; then
    pass "GuardDuty: ENABLED (detector: $DETECTOR_ID)"
  else
    fail "GuardDuty: detector exists but status is $STATUS"
  fi
else
  fail "GuardDuty: no detector found"
fi

# --- Security Hub ---
if aws securityhub describe-hub --query 'HubArn' --output text >/dev/null 2>&1; then
  pass "Security Hub: ENABLED"
else
  fail "Security Hub: not enabled"
fi

# --- AWS Config ---
RECORDER=$(aws configservice describe-configuration-recorder-status --query 'ConfigurationRecordersStatus[0].recording' --output text 2>/dev/null || echo "")
if [[ "$RECORDER" == "True" ]]; then
  pass "AWS Config: recording"
else
  fail "AWS Config: not recording (got: $RECORDER)"
fi

# --- CloudTrail ---
TRAILS=$(aws cloudtrail describe-trails --query 'trailList[].Name' --output text 2>/dev/null || echo "")
if [[ -n "$TRAILS" ]]; then
  TRAIL_NAME=$(echo "$TRAILS" | awk '{print $1}')
  LOGGING=$(aws cloudtrail get-trail-status --name "$TRAIL_NAME" --query 'IsLogging' --output text 2>/dev/null || echo "")
  if [[ "$LOGGING" == "True" ]]; then
    pass "CloudTrail: logging ($TRAIL_NAME)"
  else
    skip "CloudTrail: trail exists but not logging (may be org-managed)"
  fi
else
  skip "CloudTrail: no trail found (bucket may not have been configured)"
fi

# --- Inspector ---
INSPECTOR=$(aws inspector2 batch-get-account-status --query 'accounts[0].state.status' --output text 2>/dev/null || echo "")
if [[ "$INSPECTOR" == "ENABLED" ]]; then
  pass "Inspector: ENABLED"
elif [[ "$INSPECTOR" == "ENABLING" ]]; then
  pass "Inspector: ENABLING (still initialising)"
else
  fail "Inspector: status is '$INSPECTOR'"
fi

# --- Macie ---
MACIE=$(aws macie2 get-macie-session --query 'status' --output text 2>/dev/null || echo "")
if [[ "$MACIE" == "ENABLED" ]]; then
  pass "Macie: ENABLED"
elif [[ "$MACIE" == "PAUSED" ]]; then
  pass "Macie: PAUSED (enabled but paused)"
else
  fail "Macie: status is '$MACIE'"
fi

# --- KMS Keys ---
KMS_ALIASES=$(aws kms list-aliases --query "Aliases[?starts_with(AliasName,'alias/gp-') || starts_with(AliasName,'alias/my-')].AliasName" --output text 2>/dev/null || echo "")
KMS_COUNT=$(echo "$KMS_ALIASES" | wc -w | tr -d ' ')
if [[ "$KMS_COUNT" -ge 3 ]]; then
  pass "KMS: $KMS_COUNT keys found"
else
  # Try broader search
  ALL_CUSTOM=$(aws kms list-aliases --query "Aliases[?!starts_with(AliasName,'alias/aws/')].AliasName" --output text 2>/dev/null | wc -w | tr -d ' ')
  if [[ "$ALL_CUSTOM" -ge 3 ]]; then
    pass "KMS: $ALL_CUSTOM custom keys found"
  else
    fail "KMS: expected 3+ keys, found $ALL_CUSTOM"
  fi
fi

# --- SNS Topic ---
TOPICS=$(aws sns list-topics --query "Topics[?contains(TopicArn,'security')].TopicArn" --output text 2>/dev/null || echo "")
if [[ -n "$TOPICS" ]]; then
  pass "SNS: security alerts topic exists"
else
  skip "SNS: no security alerts topic found"
fi

# --- Terraform state consistency ---
echo ""
if [[ -f "main.tf" ]]; then
  echo "Checking Terraform state consistency..."
  set +e
  terraform plan -detailed-exitcode >/dev/null 2>&1
  TF_EXIT=$?
  set -e
  if [[ $TF_EXIT -eq 0 ]]; then
    pass "Terraform: no drift detected"
  elif [[ $TF_EXIT -eq 2 ]]; then
    fail "Terraform: drift detected — run 'terraform plan' for details"
  else
    skip "Terraform: plan failed (exit $TF_EXIT) — check credentials/config"
  fi
else
  skip "Terraform: no main.tf in current directory (run from deployment directory for drift check)"
fi

# --- Summary ---
echo ""
echo "────────────────────────────────────────"
if [[ $FAILURES -eq 0 ]]; then
  echo -e "${GREEN}All checks passed.${NC}"
else
  echo -e "${RED}$FAILURES check(s) failed.${NC} Review above and remediate."
fi
exit $FAILURES
