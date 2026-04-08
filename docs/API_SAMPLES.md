# API Samples (curl)

## Register
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"StrongPass123","role":"user"}'
```

## Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"StrongPass123"}'
```

## Create Task
```bash
curl -X POST http://localhost:8000/api/tasks/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Nightly ETL","description":"Run ETL workflow","scheduled_time":"2026-04-05T10:00:00Z","priority":1}'
```

## List Tasks with filtering/search/pagination
```bash
curl "http://localhost:8000/api/tasks/?status=pending&search=ETL&page=1" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

## Trigger Task Immediately
```bash
curl -X POST http://localhost:8000/api/tasks/1/trigger/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```