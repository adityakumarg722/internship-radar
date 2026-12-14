
CREATE TABLE internship_moderation_logs (
    log_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    internship_id INT NOT NULL,
    admin_user_id INT NOT NULL,

    previous_status ENUM(
        'Demo',
        'Unverified',
        'Verified',
        'Expired'
    ) NOT NULL,

    new_status ENUM(
        'Demo',
        'Unverified',
        'Verified',
        'Expired'
    ) NOT NULL,

    previous_source_type VARCHAR(50) NULL,
    new_source_type VARCHAR(50) NULL,

    previous_source_url VARCHAR(1000) NULL,
    new_source_url VARCHAR(1000) NULL,

    previous_expires_at DATE NULL,
    new_expires_at DATE NULL,

    changed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_moderation_log_internship
        FOREIGN KEY (internship_id)
        REFERENCES internships(internship_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_moderation_log_admin
        FOREIGN KEY (admin_user_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    INDEX idx_moderation_internship (internship_id),
    INDEX idx_moderation_admin (admin_user_id),
    INDEX idx_moderation_changed_at (changed_at)
);
