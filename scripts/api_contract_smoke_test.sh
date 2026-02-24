#!/usr/bin/env bash
# API contract smoke test – B2B WhatsApp Campaign Manager (MVP)
# Runs the flows from docs/testing.md §9 (E2E) and §10 (failure cases).
# Usage: from repo root, with backend running (e.g. docker compose up):
#   ./scripts/api_contract_smoke_test.sh
#   BASE_URL=http://localhost:8000 ./scripts/api_contract_smoke_test.sh
# Exit: 0 = all passed, 1 = one or more failed.

set -e
BASE_URL="${BASE_URL:-http://localhost:8000}"
FAILED=0
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

# curl: output body, then on last line the http code
curl_status() {
  local url="$1" method="${2:-GET}" data="$3" token="$4"
  local tmp code
  tmp=$(mktemp)
  if [ -n "$data" ]; then
    if [ -n "$token" ]; then
      code=$(curl -s -w "\n%{http_code}" -X "$method" "$url" -H "Content-Type: application/json" -H "Authorization: Bearer $token" -d "$data" -o "$tmp")
    else
      code=$(curl -s -w "\n%{http_code}" -X "$method" "$url" -H "Content-Type: application/json" -d "$data" -o "$tmp")
    fi
  else
    if [ -n "$token" ]; then
      code=$(curl -s -w "\n%{http_code}" -X "$method" "$url" -H "Authorization: Bearer $token" -o "$tmp")
    else
      code=$(curl -s -w "\n%{http_code}" -X "$method" "$url" -o "$tmp")
    fi
  fi
  cat "$tmp"
  echo ""
  rm -f "$tmp"
  echo "$code"
}

# Extract last line (status code) from output written by curl_status
last_line() { echo "$1" | tail -n 1; }
body_only() { echo "$1" | sed '$d'; }

assert_status() {
  local actual="$1" expected="$2" label="$3"
  if [ "$actual" = "$expected" ]; then
    echo -e "${GREEN}PASS${NC} $label (HTTP $actual)"
  else
    echo -e "${RED}FAIL${NC} $label (expected $expected, got $actual)"
    FAILED=1
  fi
}

assert_json() {
  local body="$1" jq_expr="$2" expected="$3" label="$4"
  if ! command -v jq &>/dev/null; then
    echo "  (skip body check: jq not installed) $label"
    return
  fi
  local actual
  actual=$(echo "$body" | jq -r "$jq_expr" 2>/dev/null || echo "")
  if [ "$actual" = "$expected" ]; then
    echo -e "${GREEN}PASS${NC} $label"
  else
    echo -e "${RED}FAIL${NC} $label (expected '$expected', got '$actual')"
    FAILED=1
  fi
}

echo "=== API contract smoke test (docs/testing.md) ==="
echo "BASE_URL=$BASE_URL"
echo ""

# --- §9.1 Health ---
out=$(curl_status "$BASE_URL/health")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "GET /health"
assert_json "$body" ".status" "ok" "  body.status=ok"

out=$(curl_status "$BASE_URL/health/db")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "GET /health/db"
assert_json "$body" ".database" "connected" "  body.database=connected"

# --- §9.2 Auth ---
out=$(curl_status "$BASE_URL/api/v1/auth/login" "POST" '{"email":"demo@example.com","password":"demo123"}')
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "POST /api/v1/auth/login"
TOKEN=""
if command -v jq &>/dev/null; then
  TOKEN=$(echo "$body" | jq -r '.access_token // empty')
fi
if [ -z "$TOKEN" ]; then
  echo -e "${RED}FAIL${NC} could not get access_token (install jq or check login response)"
  FAILED=1
fi

out=$(curl_status "$BASE_URL/api/v1/auth/me" "GET" "" "$TOKEN")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "GET /api/v1/auth/me"
if command -v jq &>/dev/null; then
  cid=$(echo "$body" | jq -r '.company_id')
  [ -n "$cid" ] && [ "$cid" != "null" ] && echo -e "${GREEN}PASS${NC}   user has company_id" || { echo -e "${RED}FAIL${NC}   user company_id"; FAILED=1; }
fi

# --- §9.3 Company ---
out=$(curl_status "$BASE_URL/api/v1/companies/me" "GET" "" "$TOKEN")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "GET /api/v1/companies/me"
if command -v jq &>/dev/null; then
  name=$(echo "$body" | jq -r '.name')
  [ -n "$name" ] && [ "$name" != "null" ] && echo -e "${GREEN}PASS${NC}   company has name" || { echo -e "${RED}FAIL${NC}   company name missing"; FAILED=1; }
fi

# --- §9.4 Customers ---
out=$(curl_status "$BASE_URL/api/v1/customers" "GET" "" "$TOKEN")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "GET /api/v1/customers"
if command -v jq &>/dev/null; then
  count=$(echo "$body" | jq 'length')
  [ "${count:-0}" -ge 3 ] && echo -e "${GREEN}PASS${NC}   list length >= 3 (seed)" || { echo -e "${RED}FAIL${NC}   list length < 3"; FAILED=1; }
fi

out=$(curl_status "$BASE_URL/api/v1/customers/estimated-recipients" "GET" "" "$TOKEN")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "GET /api/v1/customers/estimated-recipients"
if command -v jq &>/dev/null; then
  count=$(echo "$body" | jq -r '.count')
  [ "${count:-0}" -ge 3 ] && echo -e "${GREEN}PASS${NC}   count >= 3" || { echo -e "${RED}FAIL${NC}   count < 3"; FAILED=1; }
fi

# --- §9.5 Campaign (create, get, launch, poll for completed, logs) ---
out=$(curl_status "$BASE_URL/api/v1/campaigns" "POST" '{"name":"Smoke Campaign","template_name":"campaign_offer","template_variables":{"1":"customer_name","2":"Hi"},"media_url":null,"audience_segmentation":null}' "$TOKEN")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "201" "POST /api/v1/campaigns (create draft)"
CAMPAIGN_ID=""
if command -v jq &>/dev/null; then
  CAMPAIGN_ID=$(echo "$body" | jq -r '.id // empty')
  status=$(echo "$body" | jq -r '.status')
  [ "$status" = "DRAFT" ] && echo -e "${GREEN}PASS${NC}   created campaign status=DRAFT" || { echo -e "${RED}FAIL${NC}   status != DRAFT"; FAILED=1; }
fi
if [ -z "$CAMPAIGN_ID" ]; then
  CAMPAIGN_ID=1
  echo "  (using campaign id 1 as fallback)"
fi

out=$(curl_status "$BASE_URL/api/v1/campaigns/$CAMPAIGN_ID" "GET" "" "$TOKEN")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "GET /api/v1/campaigns/$CAMPAIGN_ID"
assert_json "$body" ".status" "DRAFT" "  campaign status DRAFT before launch"

out=$(curl_status "$BASE_URL/api/v1/campaigns/$CAMPAIGN_ID/launch" "POST" "" "$TOKEN")
code=$(last_line "$out")
assert_status "$code" "202" "POST /api/v1/campaigns/$CAMPAIGN_ID/launch"

# Poll until COMPLETED (background send)
for i in 1 2 3 4 5 6 7 8 9 10; do
  out=$(curl_status "$BASE_URL/api/v1/campaigns/$CAMPAIGN_ID" "GET" "" "$TOKEN")
  body=$(body_only "$out")
  status=""
  if command -v jq &>/dev/null; then status=$(echo "$body" | jq -r '.status'); fi
  if [ "$status" = "COMPLETED" ]; then
    echo -e "${GREEN}PASS${NC} campaign status COMPLETED (after ${i} poll(s))"
    break
  fi
  [ "$i" -eq 10 ] && { echo -e "${RED}FAIL${NC} campaign did not reach COMPLETED in time"; FAILED=1; }
  sleep 2
done

out=$(curl_status "$BASE_URL/api/v1/campaigns/$CAMPAIGN_ID/logs?skip=0&limit=50" "GET" "" "$TOKEN")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "GET /api/v1/campaigns/$CAMPAIGN_ID/logs"
if command -v jq &>/dev/null; then
  log_count=$(echo "$body" | jq 'length')
  [ "${log_count:-0}" -ge 1 ] && echo -e "${GREEN}PASS${NC}   logs length >= 1" || echo "  (no logs yet)"
fi

# --- §9.6 Dashboard ---
out=$(curl_status "$BASE_URL/api/v1/dashboard/kpis" "GET" "" "$TOKEN")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "GET /api/v1/dashboard/kpis"
if command -v jq &>/dev/null; then
  total=$(echo "$body" | jq -r '.total_campaigns_sent')
  contacts=$(echo "$body" | jq -r '.total_contacts')
  [ "${total:-0}" -ge 1 ] && echo -e "${GREEN}PASS${NC}   total_campaigns_sent >= 1" || { echo -e "${RED}FAIL${NC}   total_campaigns_sent < 1"; FAILED=1; }
  [ "${contacts:-0}" -ge 3 ] && echo -e "${GREEN}PASS${NC}   total_contacts >= 3" || { echo -e "${RED}FAIL${NC}   total_contacts < 3"; FAILED=1; }
fi

out=$(curl_status "$BASE_URL/api/v1/dashboard/recent-campaigns" "GET" "" "$TOKEN")
code=$(last_line "$out")
assert_status "$code" "200" "GET /api/v1/dashboard/recent-campaigns"

# --- §9.7 WhatsApp templates ---
out=$(curl_status "$BASE_URL/api/v1/whatsapp/templates" "GET" "" "$TOKEN")
code=$(last_line "$out")
body=$(body_only "$out")
assert_status "$code" "200" "GET /api/v1/whatsapp/templates"
if command -v jq &>/dev/null; then
  len=$(echo "$body" | jq '.templates | length')
  [ "${len:-0}" -ge 1 ] && echo -e "${GREEN}PASS${NC}   templates non-empty" || { echo -e "${RED}FAIL${NC}   templates empty"; FAILED=1; }
fi

# --- §10 Failure cases ---
echo ""
echo "=== Failure cases (§10) ==="

out=$(curl_status "$BASE_URL/api/v1/auth/login" "POST" '{"email":"demo@example.com","password":"wrong"}')
code=$(last_line "$out")
assert_status "$code" "401" "Login wrong password → 401"

out=$(curl_status "$BASE_URL/api/v1/auth/me" "GET" "")
code=$(last_line "$out")
assert_status "$code" "401" "GET /auth/me without token → 401"

out=$(curl_status "$BASE_URL/api/v1/customers/99999" "GET" "" "$TOKEN")
code=$(last_line "$out")
assert_status "$code" "404" "GET /customers/99999 → 404"

# Launch again (already completed) → 400
out=$(curl_status "$BASE_URL/api/v1/campaigns/$CAMPAIGN_ID/launch" "POST" "" "$TOKEN")
code=$(last_line "$out")
assert_status "$code" "400" "POST launch already completed → 400"

echo ""
if [ "$FAILED" -eq 0 ]; then
  echo -e "${GREEN}All API contract checks passed. Backend is ready for frontend integration.${NC}"
  exit 0
else
  echo -e "${RED}One or more checks failed. Fix backend before relying on this contract.${NC}"
  exit 1
fi
