# Week 6 curl evidence

Run on 2026-12-21 08:19 against http://localhost:8000. Tokens are hidden as <token>.

### 1. Health check (open) - expect 200
```
$ curl http://localhost:8000/health
{"service":"afyaplus-platform","version":"1.0.0","status":"ok"}
HTTP 200
```

### 2. Login with wrong password - expect 401
```
$ curl -X POST http://localhost:8000/token -H Content-Type: application/json -d {"username":"nurse.wanjiru","password":"wrongpass"}
{"detail":"Wrong username or password"}
HTTP 401
```

### 3. Triage with no token - expect 401
```
$ curl -X POST http://localhost:8000/triage -H Content-Type: application/json -d {"message":"My child has a fever"}
{"detail":"Missing token. Log in at /token first."}
HTTP 401
```

### 4. Triage with a fake token - expect 401
```
$ curl -X POST http://localhost:8000/triage -H Content-Type: application/json -H Authorization: Bearer <token> -d {"message":"My child has a fever"}
{"detail":"Token is invalid or expired."}
HTTP 401
```

### 5. Triage as receptionist - expect 403 (role not allowed)
```
$ curl -X POST http://localhost:8000/triage -H Content-Type: application/json -H Authorization: Bearer <token> -d {"message":"My child has a fever"}
{"detail":"Role 'receptionist' is not allowed here. Allowed: nurse, doctor, admin"}
HTTP 403
```

### 6. Triage with bad input (message too short, age 300) - expect 422
```
$ curl -X POST http://localhost:8000/triage -H Content-Type: application/json -H Authorization: Bearer <token> -d {"message":"hi","patient_age":300}
{"detail":[{"type":"string_too_short","loc":["body","message"],"msg":"String should have at least 5 characters","input":"hi","ctx":{"min_length":5}},{"type":"less_than_equal","loc":["body","patient_age"],"msg":"Input should be less than or equal to 120","input":300,"ctx":{"le":120}}]}
HTTP 422
```

### 7. Triage as nurse, emergency case - expect 200
```
$ curl -X POST http://localhost:8000/triage -H Content-Type: application/json -H Authorization: Bearer <token> -H X-Request-ID: demo-triage-01 -d {"message":"My father collapsed and has chest pain, he cannot breathe","patient_age":62}
{"priority":"EMERGENCY","reason":"Message mentions a danger sign.","next_step":"Call 999 or 112 now or go to the nearest emergency department.","disclaimer":"AfyaPlus gives non-diagnostic guidance only; a qualified health provider makes all clinical decisions.","model":"stub-keywords","request_id":"demo-triage-01"}
HTTP 200
```

### 8. Triage in Kiswahili - expect 200
```
$ curl -X POST http://localhost:8000/triage -H Content-Type: application/json -H Authorization: Bearer <token> -d {"message":"Mtoto wangu ana homa kali na anatapika","patient_age":3,"language":"sw"}
{"priority":"URGENT","reason":"Symptoms need a clinician today.","next_step":"Book a same-day visit or call the clinic.","disclaimer":"AfyaPlus gives non-diagnostic guidance only; a qualified health provider makes all clinical decisions.","model":"stub-keywords","request_id":"36318dae32fd"}
HTTP 200
```

### 9. Agent question as receptionist - expect 200
```
$ curl -X POST http://localhost:8000/agent -H Content-Type: application/json -H Authorization: Bearer <token> -H X-Request-ID: demo-agent-01 -d {"question":"Which clinic in Nairobi offers dental care and does it accept SHA?"}
{"answer":"AfyaPlus Westlands offers dental. Phone 0700 111 222, open Mon-Fri 08:00-17:00, Sat 08:00-13:00, and it accepts SHA.","tools_used":["find_clinics","get_clinic"],"model":"stub-rules","request_id":"demo-agent-01"}
HTTP 200
```

### 10. Admin stats as nurse - expect 403
```
$ curl http://localhost:8000/admin/stats -H Authorization: Bearer <token>
{"detail":"Role 'nurse' is not allowed here. Allowed: admin"}
HTTP 403
```

### 11. Admin stats as admin - expect 200
```
$ curl http://localhost:8000/admin/stats -H Authorization: Bearer <token>
{"triage_calls":2,"agent_calls":1,"version":"1.0.0"}
HTTP 200
```

