
-- Step 70A: Internship authenticity and verification metadata

ALTER TABLE internships
    ADD COLUMN listing_status ENUM(
        'Demo',
        'Unverified',
        'Verified',
        'Expired'
    ) NOT NULL DEFAULT 'Unverified',

    ADD COLUMN source_type VARCHAR(50) NULL,

    ADD COLUMN source_url VARCHAR(1000) NULL,

    ADD COLUMN verified_at DATETIME NULL,

    ADD COLUMN expires_at DATE NULL;

-- All existing listings in this project are fictional demo records.
-- Do not accidentally present them as genuine vacancies.

UPDATE internships
SET
    listing_status = 'Demo',
    source_type = 'Demo Data',
    source_url = NULL,
    verified_at = NULL,
    expires_at = NULL;
