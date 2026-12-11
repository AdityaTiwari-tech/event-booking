# Event Ticket Booking System

Full-stack app to browse, search, book and manage events.
Built with FastAPI, SQLAlchemy, SQLite, React and Tailwind.

## Run locally (Windows PowerShell)

Needs Python 3.11 and Node.js 22.

Backend:

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python create_admin.py
uvicorn app.main:app --reload
```

Frontend (second terminal):

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Tests

Run `pytest` inside `backend`. Results: [test-report.txt](test-report.txt)

## Screenshots

![Register](docs/screenshots/register.png)
![Login](docs/screenshots/login.png)
![Events](docs/screenshots/events.png)
![My Bookings](docs/screenshots/bookings.png)
![Admin](docs/screenshots/admin.png)

## Design decisions and limitations

- List and search show upcoming events only.
- Events with bookings cannot be deleted.
- Editing an event overwrites its seat count, which can lose a concurrent booking.
- No frontend tests or concurrent-booking test.
- Without a SECRET_KEY variable, logins reset when the server restarts.

## My AI Usage

**Tool:** Claude

**How I used it:** Claude planned the steps, wrote most of the code and tests,
and helped me debug. I set up the project, added the code, ran it and committed.

**Reflection:** AI helped me move quickly from the requirements to a working
application, especially with project setup, tests and React screens. Working
test-first showed me how a failing test defines the behaviour before the code
exists. It was not automatic: a misplaced helper function stopped the app from
loading, and one refactor was committed without removing the duplicated checks,
even though all tests passed. This taught me to read errors and diffs, not only
test results. Since AI wrote most of the code, I need to review it carefully and
be able to explain it myself.

