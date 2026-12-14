
ALTER TABLE users
ADD COLUMN role ENUM('Student', 'Admin')
NOT NULL DEFAULT 'Student';

UPDATE users
SET role = 'Student'
WHERE role IS NULL;
