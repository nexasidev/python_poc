# Python + MongoDB POC

FastAPI + Motor demo: document CRUD, validation, indexes, filters, pagination, and aggregation.

## Setup

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

Edit `.env` with your MongoDB URI (local or Atlas).

## Run the API

```bash
uvicorn main:app --reload
```

- Swagger UI: http://localhost:8000/docs
- OpenAPI JSON: http://localhost:8000/openapi.json

## Demo flow (Swagger or script)

1. **POST `/users`** — create a user with `skills` and nested `profile`
2. Try invalid email / negative age → **422** validation
3. Create the same email again → **409** unique index
4. **GET `/users?role=Developer&skill=Python&minAge=25`** — filters
5. **GET `/users?skip=0&limit=5`** — pagination
6. **GET `/users/stats`** — aggregation (count + avg age by role)
7. **GET/PATCH/DELETE `/users/{id}`** — single-document ops

Optional script (API must already be running):

```bash
python api_test.py
```

## Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/users` | Create user |
| GET | `/users` | List + filter + paginate |
| GET | `/users/stats` | Aggregate by role |
| GET | `/users/{id}` | Get one |
| PATCH | `/users/{id}` | Partial update |
| DELETE | `/users/{id}` | Delete |

## Talking points

- **Pydantic** validates request bodies before they hit MongoDB
- **Motor** provides async MongoDB access that fits FastAPI
- **Documents** map naturally to JSON (nested `profile`, `skills` array)
- **Indexes** enforce unique email and speed role filters
- **Aggregation** delivers simple analytics without a separate warehouse
