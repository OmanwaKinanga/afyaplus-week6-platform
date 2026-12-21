#!/usr/bin/env bash
# Calls every route with good and bad requests and saves the output as evidence.
# Start the API first (docker run ... or uvicorn), then: bash scripts/curl_evidence.sh
URL=${URL:-http://localhost:8000}
PASS=${DEMO_PASSWORD:-afya-demo-2024}
OUT=docs/evidence/curl_evidence.md

get_token() {
  curl -s -X POST $URL/token -H 'Content-Type: application/json' \
    -d "{\"username\":\"$1\",\"password\":\"$PASS\"}" | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])'
}

run() {
  # $1 = title, rest = curl args
  local title=$1; shift
  echo "### $title" >> $OUT
  echo '```' >> $OUT
  echo "\$ curl $*" | sed -E 's/Bearer [A-Za-z0-9._-]+/Bearer <token>/' >> $OUT
  curl -s -w '\nHTTP %{http_code}\n' "$@" >> $OUT
  echo '```' >> $OUT
  echo >> $OUT
}

NURSE=$(get_token nurse.wanjiru)
RECEP=$(get_token reception.amina)
ADMIN=$(get_token admin.kamau)
J='Content-Type: application/json'

echo "# Week 6 curl evidence" > $OUT
echo "" >> $OUT
echo "Run on $(date '+%Y-%m-%d %H:%M') against $URL. Tokens are hidden as <token>." >> $OUT
echo "" >> $OUT
run "1. Health check (open) - expect 200" $URL/health
run "2. Login with wrong password - expect 401" -X POST $URL/token -H "$J" -d '{"username":"nurse.wanjiru","password":"wrongpass"}'
run "3. Triage with no token - expect 401" -X POST $URL/triage -H "$J" -d '{"message":"My child has a fever"}'
run "4. Triage with a fake token - expect 401" -X POST $URL/triage -H "$J" -H "Authorization: Bearer abc.def.ghi" -d '{"message":"My child has a fever"}'
run "5. Triage as receptionist - expect 403 (role not allowed)" -X POST $URL/triage -H "$J" -H "Authorization: Bearer $RECEP" -d '{"message":"My child has a fever"}'
run "6. Triage with bad input (message too short, age 300) - expect 422" -X POST $URL/triage -H "$J" -H "Authorization: Bearer $NURSE" -d '{"message":"hi","patient_age":300}'
run "7. Triage as nurse, emergency case - expect 200" -X POST $URL/triage -H "$J" -H "Authorization: Bearer $NURSE" -H "X-Request-ID: demo-triage-01" -d '{"message":"My father collapsed and has chest pain, he cannot breathe","patient_age":62}'
run "8. Triage in Kiswahili - expect 200" -X POST $URL/triage -H "$J" -H "Authorization: Bearer $NURSE" -d '{"message":"Mtoto wangu ana homa kali na anatapika","patient_age":3,"language":"sw"}'
run "9. Agent question as receptionist - expect 200" -X POST $URL/agent -H "$J" -H "Authorization: Bearer $RECEP" -H "X-Request-ID: demo-agent-01" -d '{"question":"Which clinic in Nairobi offers dental care and does it accept SHA?"}'
run "10. Admin stats as nurse - expect 403" $URL/admin/stats -H "Authorization: Bearer $NURSE"
run "11. Admin stats as admin - expect 200" $URL/admin/stats -H "Authorization: Bearer $ADMIN"
echo "saved $OUT"
