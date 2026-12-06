# UoP Meeting Booking

A web application for scheduling meetings between professors and students at the University of the Peloponnese, based on the time slots that professors publish.

## Status

Version 0.2.0, milestone M2 in progress. Users can log in, and students can request meetings in published slots. Accepting and declining meetings (US4) and the web pages for meetings are not implemented yet.

## Features

- **Slots:** publish a time slot for a professor, with validation (the end must be after the start, and the location is required), and list all published slots with the professor's name.
- **Login (US16):** students and professors log in with their email and password and receive an access token. Passwords are stored only as Argon2 hashes.
- **Meeting requests (US3):** a logged-in student requests a meeting in a slot. A slot can have at most one active meeting (requested or accepted); this is enforced by the database.
- **My meetings (US5):** each user sees only their own meetings: a student sees the meetings they requested, and a professor sees the meetings in their own slots.

## API

| Method | Path           | Purpose                                      | Login                      |
| ------ | -------------- | -------------------------------------------- | -------------------------- |
| GET    | `/health`      | Checks that the application is running       | No                         |
| POST   | `/auth/login`  | Logs in and returns an access token          | No                         |
| POST   | `/slots`       | Publishes a slot                             | No (see known limitations) |
| GET    | `/slots`       | Lists the published slots                    | No                         |
| POST   | `/meetings`    | Requests a meeting in a slot (students only) | Yes                        |
| GET    | `/meetings/me` | Lists the meetings of the logged-in user     | Yes                        |

## Tech stack

- Python 3.12, FastAPI
- SQLAlchemy (ORM) over SQLite
- PyJWT (access tokens) and pwdlib with Argon2 (password hashing)
- pytest and ruff
- Docker for deployment
- Plain HTML and JavaScript for the web page

## Requirements

- Python 3.12 or later
- Git
- Docker (optional, to run it in a container)

## Installation

```bash
git clone https://github.com/bocoseduardo-dot/uop-meeting-booking
cd uop-meeting-booking
python3.12 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Configuration

| Variable         | Purpose                                                                        | Default                            |
| ---------------- | ------------------------------------------------------------------------------ | ---------------------------------- |
| `DATABASE_URL`   | Database connection URL used by SQLAlchemy                                     | `sqlite:///./meeting_booking.db`   |
| `JWT_SECRET_KEY` | Key used to sign the access tokens                                             | A random key generated at start-up |
| `SEED_PASSWORD`  | Password of the example accounts created by the seed script (development only) | `dev-password`                     |

If `JWT_SECRET_KEY` is not set, a random key is generated each time the server starts, so tokens stop being valid after a restart. This is fine for development; in any real deployment, set it to a long random value:

```bash
export JWT_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
```

Never write secrets (signing keys, passwords, URLs with credentials) in the code or commit them to the repository. Use environment variables or a `.env` file, which is ignored by Git.

The automated tests use their own in-memory database, so they are not affected by `DATABASE_URL` and never modify your data.

## Running

Run all commands from the repository root, with the virtual environment activated.

Create the example accounts, a fictional professor (`professor@example.com`) and a fictional student (`student@example.com`), both with the password `dev-password`:

```bash
python3 -m app.seed
```

Start the server:

```bash
python3 -m uvicorn app.main:app --reload
```

Open:

- Web page: <http://127.0.0.1:8000/>
- API documentation: <http://127.0.0.1:8000/docs>

To try the protected endpoints from `/docs`: call `POST /auth/login` with one of the example accounts, copy the `access_token` from the response, press **Authorize** and paste it. Requests made from `/docs` then include the token.

**After pulling changes to the models**, delete your local `meeting_booking.db` and run the seed again: the tables are created at start-up but not updated, because schema migrations are not set up yet.

## Run with Docker

```bash
docker build -t uop-meeting-booking:0.2.0 .
docker volume create uop-data
docker run -d --name uop-api -p 8000:8000 \
  -v uop-data:/app/data \
  -e DATABASE_URL=sqlite:////app/data/meeting_booking.db \
  -e JWT_SECRET_KEY="$JWT_SECRET_KEY" \
  --restart unless-stopped \
  uop-meeting-booking:0.2.0
```

Set `JWT_SECRET_KEY` in your shell first, as shown in Configuration. Then open <http://localhost:8000>. The data is stored in the `uop-data` volume, so it is kept when the container is replaced. To create the example accounts: `docker exec uop-api python -m app.seed`.

If the volume was created with an earlier version, its tables do not have the new columns. In development, remove it with `docker volume rm uop-data` (this deletes its data) and create it again.

## Tests

```bash
python3 -m pytest -v
ruff check app/ tests/
```

## Project structure

The back end is a modular monolith (D6): the code is organised by domain module, and each module contains its own API, service and data access layers.

```
app/
  shared/     Database configuration, shared dependencies and base errors
  identity/   Students and professors, login, password hashing and tokens
  slots/      Publishing and listing slots
  meetings/   Requesting meetings and listing the user's own meetings
  main.py     Creates the application and includes the routers
  seed.py     Creates example accounts for development
static/       Web page (HTML and JavaScript)
tests/        Automated tests (pytest)
docs/         Project deliverables
```

## Known limitations

- `POST /slots` does not require login yet, and the professor is sent in the request body, so anyone can publish a slot for any professor (D7, V1).
- There is no limit on login attempts (D7, V2).
- Accepting and declining meetings (US4) and the web pages for login and meetings are not implemented yet.
- Schema changes are not migrated: the database must be recreated when the models change.
- Times are stored without a time zone and interpreted as local time in Greece.
- Overlapping slots for the same professor are not detected.

## Documentation

The project deliverables are in `docs/`:

- [D1](docs/D1.md), project vision
- [D2](docs/D2.md), first prototype
- [D3](docs/D3.md), requirements
- [D4](docs/D4.md), architecture (context, containers, components, data flows, interfaces and ADRs)
- [D5](docs/D5.md), deployment design (runtime components, data storage, backups and deployment process)
- [D6](docs/D6.md), architecture trade-off analysis (monolith, modular monolith or microservices)
- [D7](docs/D7.md), security and privacy analysis
