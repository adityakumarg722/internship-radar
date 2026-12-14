
# Internship Radar — Database Design

## 1. Overview

Internship Radar uses MySQL as its relational database.

The database stores:

- Student and Admin accounts.
- Skills and proficiency levels.
- Companies.
- Internship listings.
- Internship skill requirements.
- Student applications.
- Bookmarks.
- Internship moderation history.

The current schema is defined in:

`database/schema.sql`

Database changes for existing installations are maintained in:

`database/migrations/`

## 2. Entity Relationship Overview

```text
                  USERS
                    |
          +---------+---------+
          |                   |
          v                   v
      USER_SKILLS         APPLICATIONS
          |                   |
          v                   v
        SKILLS            INTERNSHIPS
                              |
                    +---------+---------+
                    |                   |
                    v                   v
             INTERNSHIP_SKILLS       COMPANIES
                    |
                    v
                  SKILLS

USERS -------- BOOKMARKS -------- INTERNSHIPS

USERS -------- MODERATION_LOGS --- INTERNSHIPS
```

## 3. Database Tables

The current schema defines eight core tables. The moderation audit migration adds a ninth table.

### 3.1 users

Stores student and Admin account information.

| Column | Type | Description |
|---|---|---|
| user_id | INT | Primary key |
| full_name | VARCHAR(100) | User's full name |
| email | VARCHAR(150) | Unique email |
| password_hash | VARCHAR(255) | Hashed password |
| role | ENUM | Student or Admin |
| degree | VARCHAR(100) | Educational degree |
| graduation_year | YEAR | Graduation year |
| created_at | TIMESTAMP | Account creation time |

Important constraints:

- `user_id` is the primary key.
- `email` is unique.
- `role` defaults to `Student`.
- `password_hash` is nullable to support existing accounts that require password setup.

### 3.2 skills

Stores the platform's available skills.

| Column | Type | Description |
|---|---|---|
| skill_id | INT | Primary key |
| skill_name | VARCHAR(100) | Unique skill name |
| created_at | TIMESTAMP | Creation time |

### 3.3 user_skills

Connects users with their skills.

| Column | Type | Description |
|---|---|---|
| user_id | INT | Foreign key to users |
| skill_id | INT | Foreign key to skills |
| proficiency | ENUM | Beginner, Intermediate, Advanced |

Primary key:

`(user_id, skill_id)`

This table implements the many-to-many relationship between users and skills.

Deleting a user or skill cascades to its associated user skill records.

### 3.4 companies

Stores company information.

| Column | Type | Description |
|---|---|---|
| company_id | INT | Primary key |
| company_name | VARCHAR(150) | Unique company name |
| website | VARCHAR(255) | Company website |
| created_at | TIMESTAMP | Creation time |

### 3.5 internships

Stores internship listing information and authenticity metadata.

| Column | Type | Description |
|---|---|---|
| internship_id | INT | Primary key |
| company_id | INT | Foreign key to companies |
| role | VARCHAR(150) | Internship role |
| description | TEXT | Description |
| location | VARCHAR(150) | Location |
| work_mode | ENUM | Remote, On-site, Hybrid |
| stipend | DECIMAL(10,2) | Stipend |
| duration_months | INT | Duration |
| experience_required | INT | Required experience |
| application_deadline | DATE | Application deadline |
| application_url | VARCHAR(500) | Application URL |
| listing_status | ENUM | Demo, Unverified, Verified, Expired |
| source_type | VARCHAR(50) | Source category |
| source_url | VARCHAR(1000) | Source URL |
| verified_at | DATETIME | Verification timestamp |
| expires_at | DATE | Listing expiry date |
| created_at | TIMESTAMP | Record creation time |

The `company_id` column references `companies.company_id`.

Listing status meanings:

| Status | Meaning |
|---|---|
| Demo | Demonstration data |
| Unverified | Not yet verified |
| Verified | Admin-confirmed listing |
| Expired | Expired or marked expired |

The repository also checks verification metadata and expiry when calculating the displayed listing status.

A Verified status is an administrative record, not independent proof that an employer's vacancy remains active.

### 3.6 internship_skills

Connects internships with required or preferred skills.

| Column | Type | Description |
|---|---|---|
| internship_id | INT | Foreign key to internships |
| skill_id | INT | Foreign key to skills |
| importance | ENUM | Required or Preferred |

Primary key:

`(internship_id, skill_id)`

This table implements the many-to-many relationship between internships and skills.

Deleting an internship or skill cascades to its associated skill records.

### 3.7 applications

Stores student internship applications and tracking information.

| Column | Type | Description |
|---|---|---|
| application_id | INT | Primary key |
| user_id | INT | Foreign key to users |
| internship_id | INT | Foreign key to internships |
| status | ENUM | Application status |
| applied_at | TIMESTAMP | Record creation time |
| notes | TEXT | Student notes |

Supported statuses:

- Saved
- Applied
- Interview
- Rejected
- Selected

Important constraints:

`UNIQUE(user_id, internship_id)`

This prevents a student from creating duplicate application records for the same internship.

Deleting a user or internship cascades to its associated application records.

### 3.8 bookmarks

Stores internships bookmarked by students.

| Column | Type | Description |
|---|---|---|
| user_id | INT | Foreign key to users |
| internship_id | INT | Foreign key to internships |
| bookmarked_at | TIMESTAMP | Bookmark time |

Primary key:

`(user_id, internship_id)`

This prevents duplicate bookmarks for the same student and internship.

Deleting a user or internship cascades to its associated bookmarks.

### 3.9 internship_moderation_logs

Stores the history of Admin listing moderation actions.

Created by:

`database/migrations/step75_moderation_audit_log.sql`

| Column | Type | Description |
|---|---|---|
| log_id | BIGINT | Primary key |
| internship_id | INT | Foreign key to internships |
| admin_user_id | INT | Foreign key to users |
| previous_status | ENUM | Previous listing status |
| new_status | ENUM | New listing status |
| previous_source_type | VARCHAR(50) | Previous source type |
| new_source_type | VARCHAR(50) | New source type |
| previous_source_url | VARCHAR(1000) | Previous source URL |
| new_source_url | VARCHAR(1000) | New source URL |
| previous_expires_at | DATE | Previous expiry |
| new_expires_at | DATE | New expiry |
| changed_at | TIMESTAMP | Time of moderation |

Important constraints:

- `log_id` is the primary key.
- `internship_id` references `internships`.
- `admin_user_id` references `users`.
- Deleting an internship cascades to its moderation logs.
- Deleting an Admin account referenced by a moderation log is restricted.

Indexes are defined for:

- `internship_id`
- `admin_user_id`
- `changed_at`

The audit repository records the internship update and its moderation log in a single transaction.

## 4. Relationships

| Relationship | Type | Implementation |
|---|---|---|
| Users to user_skills | One-to-many | `user_skills.user_id` |
| Skills to user_skills | One-to-many | `user_skills.skill_id` |
| Companies to internships | One-to-many | `internships.company_id` |
| Internships to internship_skills | One-to-many | `internship_skills.internship_id` |
| Skills to internship_skills | One-to-many | `internship_skills.skill_id` |
| Users to applications | One-to-many | `applications.user_id` |
| Internships to applications | One-to-many | `applications.internship_id` |
| Users to bookmarks | One-to-many | `bookmarks.user_id` |
| Internships to bookmarks | One-to-many | `bookmarks.internship_id` |
| Users to moderation logs | One-to-many | `internship_moderation_logs.admin_user_id` |
| Internships to moderation logs | One-to-many | `internship_moderation_logs.internship_id` |

## 5. Database Migrations

Migration files are stored in:

`database/migrations/`

### Step 70 — Internship verification metadata

File:

`step70_internship_verification.sql`

Adds:

- listing_status
- source_type
- source_url
- verified_at
- expires_at

Existing listings are explicitly marked as Demo records.

### Step 71 — Admin roles

File:

`step71_admin_roles.sql`

Adds the Student/Admin role column to the users table.

Existing accounts are assigned the Student role by default.

### Step 75 — Moderation audit log

File:

`step75_moderation_audit_log.sql`

Creates the `internship_moderation_logs` table.

This table records changes to internship verification status, source information, and expiry information.

## 6. Fresh Installation vs Existing Database

### Fresh installation

Use the current `database/schema.sql` to create the core tables.

Then execute:

`database/migrations/step75_moderation_audit_log.sql`

The current schema already includes the changes introduced by Steps 70 and 71. Therefore, do not run those two migrations again on a fresh database created from the current schema.

### Existing database

For an older database that does not yet contain the corresponding changes, apply:

1. Step 70
2. Step 71
3. Step 75

Check the database before applying migrations. Never run an already-applied `ALTER TABLE` migration again.

## 7. Seed Data

The current `database/seed_data.sql` file is empty.

A fresh database therefore does not automatically contain sample companies, skills, users, or internship listings.

Development data should be inserted separately.

All fictional demonstration listings must remain clearly marked as `Demo`.

## 8. Data Integrity

The database uses:

- Primary keys.
- Foreign keys.
- Unique constraints.
- ENUM constraints.
- Composite primary keys.
- Cascading deletes where appropriate.
- Restricted deletion for Admin accounts referenced by moderation logs.

The application repositories use parameterized SQL queries for database operations.

## 9. Future Database Improvements

Potential future improvements include:

- Dedicated employer accounts.
- Internship source and ingestion records.
- External source synchronization history.
- Vacancy verification evidence.
- Listing update timestamps.
- Application status history.
- Notification records.
- Resume and recommendation metadata.
- Additional database indexes based on query performance.

These are future enhancements and are not part of the current schema.