
# Internship Radar — Project Architecture

## 1. Overview

Internship Radar follows a layered architecture.

The application separates HTTP request handling, business logic, database access, and presentation.

The same underlying services and repositories are used by both the original command-line application and the FastAPI web application.

## 2. High-Level Architecture

```text
                  STUDENT / ADMIN
                         |
             +-----------+-----------+
             |                       |
        Web Browser              CLI User
             |                       |
       FastAPI Application       main.py
             |                       |
             +-----------+-----------+
                         |
                    Services
                         |
                    Repositories
                         |
                    MySQL Database
```

The web application additionally uses:

- Jinja2 templates for server-rendered HTML.
- Static CSS for styling.
- JavaScript for browser-side interactions.
- SessionMiddleware for session management.

## 3. Application Layers

### 3.1 Presentation Layer

Locations:

- `templates/`
- `static/css/`
- `static/js/`

Responsibilities:

- Render registration and login pages.
- Display the student dashboard.
- Display internship listings and details.
- Display bookmarks and applications.
- Display student profiles.
- Display the Admin dashboard and moderation history.
- Handle browser interactions with JavaScript.

### 3.2 API Layer

Location:

- `api/main.py`
- `api/admin_moderation.py`

Responsibilities:

- Define HTTP routes.
- Process requests and responses.
- Validate request data using Pydantic.
- Manage authentication and authorization.
- Validate CSRF tokens.
- Render Jinja2 templates.
- Coordinate services and repositories.

The Admin moderation router is separated from the main application entry point.

### 3.3 Service Layer

Location:

- `services/`

Responsibilities:

- Implement application business logic.
- Validate student information.
- Handle authentication.
- Calculate skill matches.
- Check basic eligibility.
- Manage bookmarks.
- Manage applications.
- Manage student profiles.
- Enforce authorization rules through the authorization service.

Services are designed to keep business rules separate from HTTP route handlers.

### 3.4 Repository Layer

Location:

- `repositories/`

Responsibilities:

- Execute database queries.
- Insert and retrieve records.
- Update application statuses.
- Manage bookmarks.
- Retrieve internship information.
- Manage internship verification metadata.
- Store and retrieve moderation audit history.

Database operations use parameterized queries.

### 3.5 Database Layer

Location:

- `database/`

Contains:

- MySQL connection management.
- Current database schema.
- Seed-data file.
- Database migration scripts.

### 3.6 Utility and Model Layers

Locations:

- `utils/`
- `models/`

Utilities provide reusable functionality such as password hashing and input validation.

Models represent the application's domain data and related structures.

## 4. Authentication and Authorization Flow

### Student registration

```text
Registration Form
       |
       v
POST /api/auth/register
       |
       v
CSRF Validation
       |
       v
AuthService
       |
       v
Password Hashing
       |
       v
AuthRepository
       |
       v
MySQL users table
```

### Login

```text
Login Form
    |
    v
POST /api/auth/login
    |
    v
CSRF Validation
    |
    v
AuthService
    |
    v
Password Verification
    |
    v
Database-backed User Role
    |
    v
Signed Session Cookie
    |
    v
Role-based Redirect
```

Passwords are stored as PBKDF2-HMAC-SHA256 hashes, not plaintext.

The session stores the authenticated user ID. The current user and role are retrieved from the database rather than trusting a role value supplied by the browser.

### Authorization

The application supports two roles:

- Student
- Admin

Student routes require a Student account.

Admin routes require an Admin account.

Unauthenticated users are redirected to the login page when accessing protected student pages. API authorization checks return appropriate HTTP errors.

## 5. Session and CSRF Protection

The FastAPI application uses Starlette SessionMiddleware.

Session configuration includes:

- Signed session cookies.
- Eight-hour maximum session age.
- HTTP-only cookies (middleware default).
- SameSite=Lax.
- Secure cookies when `APP_ENV=production`.

CSRF tokens are generated and stored in the session.

State-changing API requests validate the token supplied through the `X-CSRF-Token` header.

## 6. Main Student Workflows

### 6.1 Internship discovery

```text
Student Login
     |
     v
Internship Listing Page
     |
     v
Search and Filters
     |
     v
Internship Details
     |
     v
Skill Matching and Eligibility
     |
     +------> Bookmark
     |
     +------> Save Application
```

### 6.2 Skill matching

The MatchingService compares the student's skills with the skills associated with an internship.

The result includes:

- Match percentage.
- Matched skills.
- Missing skills.

This is a rule-based skill matching feature. It is not currently an advanced machine-learning recommendation system.

### 6.3 Eligibility checking

The EligibilityService performs basic eligibility checks using the information currently available to the platform.

It does not independently verify every employer requirement or guarantee that an applicant will be accepted.

### 6.4 Application tracking

Students can save internship applications and maintain their progress using these statuses:

- Saved
- Applied
- Interview
- Rejected
- Selected

Students can also update application notes.

### 6.5 Profile management

Students can update their profile information and manage their skills and proficiency levels.

## 7. Admin Workflow

The Admin dashboard provides:

- Internship statistics.
- Internship search.
- Listing-status filters.
- Listing moderation controls.
- Source and expiry information.
- Moderation history.

### Moderation workflow

```text
Admin Login
    |
    v
Admin Dashboard
    |
    v
Select Internship
    |
    v
Review Source and Vacancy
    |
    v
Submit Moderation Request
    |
    v
Admin Authorization + CSRF
    |
    v
Validation
    |
    v
Database Transaction
    |
    +------> Update Internship
    |
    +------> Insert Audit Log
    |
    v
Commit Transaction
```

The moderation repository updates the internship and records its audit history within a database transaction.

If an operation fails, the transaction is rolled back.

The audit log records the previous and new moderation values and the Admin responsible for the change.

Admin confirmation is not equivalent to independent verification by an external authority.

## 8. Main API Routes

The application includes the following route groups.

### Authentication

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Home page |
| GET | `/register` | Registration page |
| GET | `/login` | Login page |
| POST | `/api/auth/register` | Register account |
| POST | `/api/auth/login` | Authenticate account |
| GET | `/api/auth/me` | Current user information |
| POST | `/api/auth/logout` | Log out |

### Student pages

| Method | Route | Purpose |
|---|---|---|
| GET | `/dashboard` | Student dashboard |
| GET | `/internships` | Internship discovery |
| GET | `/internships/{internship_id}` | Internship details |
| GET | `/bookmarks` | Saved bookmarks |
| GET | `/applications` | Application tracker |
| GET | `/profile` | Student profile |

### Student API operations

| Method | Route | Purpose |
|---|---|---|
| POST | `/api/bookmarks/{internship_id}/add` | Add bookmark |
| POST | `/api/bookmarks/{internship_id}/remove` | Remove bookmark |
| POST | `/api/applications/{internship_id}/save` | Save application |
| POST | `/api/applications/{internship_id}/status` | Update application status |
| POST | `/api/applications/{internship_id}/notes` | Update application notes |
| POST | `/api/profile/update` | Update profile |
| POST | `/api/profile/skills/add` | Add skill |
| POST | `/api/profile/skills/update` | Update skill proficiency |
| POST | `/api/profile/skills/remove` | Remove skill |

### Admin

| Method | Route | Purpose |
|---|---|---|
| GET | `/admin` | Admin dashboard |
| POST | `/api/admin/internships/{internship_id}/verification` | Moderate listing |
| GET | `/api/admin/moderation-history` | Retrieve audit history |

### Health

| Method | Route | Purpose |
|---|---|---|
| GET | `/health` | Application health endpoint |

## 9. Configuration and Startup

Configuration is loaded from `.env` through python-dotenv.

Required database variables:

- `DB_HOST`
- `DB_USER`
- `DB_PASSWORD`
- `DB_NAME`

The FastAPI application additionally requires:

- `SESSION_SECRET`

The web server is started using:

```powershell
uvicorn api.main:app --reload
```

The original CLI is started using:

```powershell
python main.py
```

## 10. Testing

The project uses Python's unittest framework.

Run all tests:

```powershell
python -m unittest discover -s tests -v
```

Compile application source:

```powershell
python -m compileall api services repositories tests
```

The tests cover areas including authentication, authorization, Admin moderation, audit logging, and other application services and repositories.

## 11. Current Architecture Limitations

The current architecture is an MVP foundation.

The following capabilities are not yet implemented as complete production systems:

- Automated genuine internship ingestion.
- External employer integrations.
- Independent vacancy verification.
- Advanced ML-based recommendations.
- Resume parsing and semantic matching.
- Production deployment and monitoring.
- Full production security hardening.

These capabilities are planned for later development phases.