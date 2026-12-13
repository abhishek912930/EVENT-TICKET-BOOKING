# Evently — Event Ticket Booking System

A full-stack Event Ticket Booking System built for the Incubyte TDD Kata assessment.

## Technology
- Backend: Python, FastAPI, SQLAlchemy
- Database: SQLite by default (PostgreSQL can be configured through `DATABASE_URL`)
- Authentication: JWT bearer tokens and hashed passwords
- Frontend: React, Vite, Tailwind-compatible custom responsive CSS
- Testing: pytest, FastAPI TestClient, SQLite in-memory test database

## Features
- User registration and login
- JWT-protected upcoming event list and search
- Admin-only create, update, delete, and add-seats operations
- Ticket booking with seat decrement and booking-time price snapshot
- Booking history and owner-only cancellation with seat restoration
- Validation for unique event codes, whole ticket counts, inventory, and event start time
- Automated backend tests

## Run locally

### Backend
```bash
cd backend
python -m venv venv
# Windows PowerShell:
.env\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Windows; on macOS/Linux use: cp .env.example .env
uvicorn app.main:app --reload
```
API docs: http://localhost:8000/docs

### Frontend
In a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

Optional frontend environment variable: create `frontend/.env` with `VITE_API_URL=http://localhost:8000`.

## Create an admin user
Register a normal user through the UI or `POST /api/auth/register`. Then promote that account manually in the database for local assessment testing:
```bash
cd backend
python -c "from app.database import SessionLocal; from app.models.user import User; db=SessionLocal(); u=db.query(User).filter_by(email='admin@example.com').one(); u.is_admin=True; db.commit(); db.close()"
```
Never expose an admin-promotion endpoint publicly.

## Run tests
```bash
cd backend
pytest -q
```

## API summary
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET /api/events`
- `GET /api/events/search`
- `POST /api/events` (admin)
- `PUT /api/events/{id}` (admin)
- `DELETE /api/events/{id}` (admin)
- `POST /api/events/{id}/add-seats` (admin)
- `POST /api/events/{id}/book`
- `GET /api/bookings/me`
- `POST /api/bookings/{id}/cancel`

## My AI Usage
**This project was prepared with AI assistance.** Replace this paragraph with an accurate first-person account of every AI tool you actually used, the prompts/tasks you gave it, what you accepted or changed, what you tested yourself, and what you learned. Do not claim independent work that you did not do.

The assessment requires the complete, unedited AI chat history for every session used on this assessment inside a root-level `prompts/` directory (or public share links). Do not submit this README placeholder as a substitute for that history. Export/save each actual conversation in its original format, place the files in `prompts/`, and redact credentials, personal information, and local paths only as permitted by the assessment.

## TDD and commit history
The assessment expects evidence of Red-Green-Refactor, especially for backend logic. Keep the test-first commits you make while developing. Do not squash or fabricate commit history. Make sure your first repository commit is dated after you received this assessment.

## Deliverables checklist
- [ ] Public Git repository URL or verified Git bundle
- [ ] Complete README and setup instructions
- [ ] Screenshots of the running application in `screenshots/`
- [ ] Test report generated from your actual local test run
- [ ] Accurate `My AI Usage` disclosure
- [ ] Complete original AI conversation exports in `prompts/`
- [ ] Optional deployed application URL

## Verified implementation notes

- Backend suite: `9 passed` as of the latest local run.
- Frontend production build: successful with Vite.
- JWT logout is implemented by invalidating the client token after an authenticated logout request.
- Booking inventory changes use row locking and atomic conditional updates.
- Cancellation restores seats and rejects repeated or unauthorized cancellation.

## Submission checklist

- [ ] Export complete AI conversation histories into `prompts/`.
- [ ] Add actual application screenshots to `screenshots/`.
- [ ] Initialize or preserve the actual Git repository and commit history.
- [ ] Run tests and attach the real output/report.
- [ ] Replace the default secret key and configure a production database.
- [ ] Configure deployment URLs if submitting a hosted application.

Do not mark these checklist items complete until you perform them personally.

## Security notes
- Change `SECRET_KEY` before deployment.
- Use HTTPS and a production database in deployment.
- Configure CORS to only trusted frontend origins.
- This starter assessment implementation does not include email verification, password reset, rate limiting, payment processing, or production-grade observability.
