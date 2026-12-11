# Event Ticket Booking System

Full-stack app for browsing, booking and managing events.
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

Open http://localhost:5173. API docs: http://127.0.0.1:8000/docs

## Tests

Run `pytest` inside `backend`. Results: [test-report.txt](test-report.txt)

## Screenshots

![Login](docs/screenshots/login.png)
![Events](docs/screenshots/events.png)
![My Bookings](docs/screenshots/bookings.png)
![Admin](docs/screenshots/admin.png)

## Design decisions

- List and search show upcoming events only.
- Events with bookings cannot be deleted.
- Prices are whole rupees; times are stored in UTC.
- Seat reduction uses a conditional update to prevent overselling.

## Known limitations

- Editing an event overwrites the seat count, so a booking made while
  the form is open could be lost from that count.
- No frontend tests or concurrent-booking test.
- Without a SECRET_KEY variable, logins reset when the server restarts.

## My AI Usage

**Tool:** Claude 

**How I used it:** Claude planned the steps and help to write backend
code, tests and React screens, and helped me debug. I set up the project,
added the code, ran the tests and made the commits.

**Reflection:** 