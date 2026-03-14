# Finance App — Multi-User Compound Interest Tracker

A FastAPI + SQLite backend that lets multiple users register, log in,
and save their compound interest investment scenarios.

## Project Structure

```
finance-app/
└── backend/
    ├── main.py          ← API routes (auth + scenarios)
    ├── models.py        ← SQLAlchemy ORM models (User, Scenario)
    ├── schemas.py       ← Pydantic request/response schemas
    ├── database.py      ← SQLite engine + session
    └── requirements.txt
```

## Setup & Run

```bash
cd backend

# 1. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
uvicorn main:app --reload
```

Server runs at: http://localhost:8000
Auto docs at:   http://localhost:8000/docs

## API Endpoints

| Method | Path                                 | Description              |
|--------|--------------------------------------|--------------------------|
| POST   | /auth/register                       | Register a new user      |
| POST   | /auth/login                          | Login + get scenarios    |
| GET    | /users/{user_id}                     | Get user profile         |
| GET    | /users/{user_id}/scenarios           | List saved scenarios     |
| POST   | /users/{user_id}/scenarios           | Save a new scenario      |
| DELETE | /users/{user_id}/scenarios/{id}      | Delete a scenario        |

## Example Requests

### Register
```json
POST /auth/register
{
  "username": "abi",
  "email": "abi@example.com",
  "password": "secret123"
}
```

### Save a Scenario
```json
POST /users/1/scenarios
{
  "name": "Retirement Fund",
  "principal": 100000,
  "rate": 8.0,
  "years": 20,
  "frequency": 12
}
```

## Database
SQLite file is auto-created as `finance.db` in the backend folder on first run.
No setup required — just run the server and the tables are created automatically.
