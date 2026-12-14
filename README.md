
# Internship Radar

A student-focused internship discovery and application management platform built with Python, FastAPI, MySQL, HTML, CSS, and JavaScript.

Internship Radar helps students manage their profiles, discover internship listings, compare required skills with their own skills, check basic eligibility, bookmark opportunities, and track applications.

The project also includes an Admin dashboard for internship listing moderation and an audit history of moderation actions.

## Project Goals

Internship Radar has two main goals:

- **Engineering portfolio:** Demonstrate backend development, database design, authentication, authorization, API development, testing, and full-stack integration.
- **Student usefulness:** Provide a structured platform for discovering internship opportunities and managing applications, with clear listing authenticity information.

## Features

### Student features

- Student registration and login.
- Password hashing using PBKDF2-HMAC-SHA256.
- Session-based authentication.
- Student dashboard.
- Internship browsing and filtering.
- Internship detail pages.
- Skill-based internship match percentage.
- Matched and missing skill information.
- Basic eligibility checks.
- Bookmark management.
- Application tracking.
- Application status updates:
  - Saved
  - Applied
  - Interview
  - Rejected
  - Selected
- Application notes.
- Profile management.
- Skill management and proficiency updates.

### Admin features

- Separate Student and Admin roles.
- Database-backed role authorization.
- Admin dashboard with internship statistics.
- Internship search and status filters.
- Listing moderation:
  - Demo
  - Unverified
  - Verified
  - Expired
- Source information and expiry metadata.
- Vacancy confirmation during verification.
- Moderation audit log.
- Moderation history filtering.

### Security foundations

- Password hashing.
- Signed session cookies.
- CSRF protection for state-changing web requests.
- Server-side user and role checks.
- Parameterized database queries.
- Student/Admin route authorization.
- Admin moderation audit transactions.
- Environment-based configuration.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend framework | FastAPI |
| Database | MySQL |
| Database connector | mysql-connector-python |
| Frontend | HTML, CSS, JavaScript |
| Templates | Jinja2 |
| Authentication | SessionMiddleware |
| Password hashing | PBKDF2-HMAC-SHA256 |
| Data validation | Pydantic |
| Environment configuration | python-dotenv |
| ASGI server | Uvicorn |
| Testing | Python unittest |

## Project Structure

```text
internship-radar/
│
├── api/
│   ├── main.py
│   └── admin_moderation.py
│
├── cli/
│
├── database/
│   ├── connection.py
│   ├── schema.sql
│   ├── seed_data.sql
│   └── migrations/
│
├── docs/
│   ├── database_design.md
│   └── project_architecture.md
│
├── models/
│
├── repositories/
│
├── scripts/
│   └── setup_admin_password.py
│
├── services/
│
├── static/
│   ├── css/
│   └── js/
│
├── templates/
│
├── tests/
│
├── utils/
│
├── config.py
├── main.py
├── requirements.txt
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```powershell
git clone https://github.com/adityakumarg722/internship-radar.git

cd internship-radar
```

### 2. Create a virtual environment

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use an appropriate execution policy for your environment or activate the virtual environment through another terminal.

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Create the MySQL database

Create a database named:

```sql
CREATE DATABASE internship_radar;
```

### 5. Configure environment variables

Create a `.env` file in the project root.

Add the following configuration, replacing the database placeholders with your own local MySQL settings:

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=internship_radar

SESSION_SECRET=replace_with_a_secure_random_secret

APP_ENV=development
```

Generate a secure session secret using:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copy the generated value into `SESSION_SECRET`.

**Important:**

- Never commit `.env` to GitHub.
- Never share database passwords or session secrets.
- `.env` is included in `.gitignore`.

### 6. Initialize the database

For a fresh installation, execute:

1. `database/schema.sql`
2. `database/migrations/step75_moderation_audit_log.sql`

The current schema already contains the Student/Admin role and internship verification columns. The Step 75 migration creates the moderation audit log table, which is not included in the current `schema.sql`.

You can execute these SQL files through MySQL Workbench.

**Important:** Do not run the Step 70 or Step 71 migrations on a fresh database created from the current schema. Those changes are already included in that schema.

For an older database, apply the migrations in this order:

1. `step70_internship_verification.sql`
2. `step71_admin_roles.sql`
3. `step75_moderation_audit_log.sql`

Only run a migration if its changes have not already been applied. Do not execute an `ALTER TABLE` migration twice.

### 7. Seed data

`database/seed_data.sql` is currently empty.

Therefore, a fresh installation does not automatically receive internship listings or sample student accounts. Add suitable test data separately when setting up a development database.

Do not represent fictional demonstration listings as genuine vacancies.

## Running the Application

### Web application

From the project root, with the virtual environment activated:

```powershell
uvicorn api.main:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

The application also provides:

```text
http://127.0.0.1:8000/health
```

### Original CLI application

The original command-line application remains available separately:

```powershell
python main.py
```

The CLI and FastAPI web application share the project's services, repositories, and database.

## Admin Account Setup

First, register a normal account through the application.

Promote the account to Admin using a database administrator account:

```sql
UPDATE users
SET role = 'Admin'
WHERE email = 'your_registered_email';
```

Then, if the account does not already have a password hash, run:

```powershell
python scripts/setup_admin_password.py
```

Follow the interactive prompts.

The script checks the account's Admin role and configures a password only when the account does not already have one.

Never commit or share account credentials.

## Testing

Run the complete test suite:

```powershell
python -m unittest discover -s tests -v
```

Compile the project source:

```powershell
python -m compileall api services repositories tests
```

Check installed dependencies:

```powershell
python -m pip check
```

The project has previously passed a 75-test suite. Run the commands above again after making changes to verify the current state.

## Internship Authenticity

Internship Radar distinguishes between four listing statuses:

| Status | Meaning |
|---|---|
| Demo | Demonstration or fictional data |
| Unverified | Listing has not completed verification |
| Verified | An Admin has confirmed the vacancy and recorded its source information |
| Expired | Listing has expired or has been marked expired |

The current seed data file is empty. Existing development records should not be assumed to be real job openings.

**Important verification limitation:** Admin confirmation and source URL validation are not independent proof that a vacancy is genuine. Verification requires checking the original vacancy and its availability. A company careers homepage alone is not sufficient evidence of an active internship opening.

## Documentation

Additional technical documentation:

- [Project Architecture](docs/project_architecture.md)
- [Database Design](docs/database_design.md)

## Current Development Status

The first development phase focuses on:

- Core student workflows.
- Authentication and authorization.
- Internship discovery and matching.
- Eligibility checking.
- Bookmarks and application tracking.
- Student profile and skill management.
- Admin dashboard and moderation.
- Moderation audit history.
- Security and reliability testing.

Future development phases will focus on:

- Phase 1.5: Full application UI/UX refinement.
- Phase 2: Genuine internship data sources and ingestion.
- Phase 3: Improved intelligent matching.
- Later phases: Advanced AI capabilities, production deployment, and real-user feedback.

These future capabilities should not be considered implemented until they are actually completed.

## License

No open-source license has been specified yet.