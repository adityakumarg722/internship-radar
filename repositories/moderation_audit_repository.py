
from database.connection import get_connection


class ModerationAuditRepository:

    def update_listing_verification_with_audit(
        self,
        internship_id,
        admin_user_id,
        status,
        source_type=None,
        source_url=None,
        expires_at=None
    ):
        valid_statuses = {
            "Verified",
            "Unverified",
            "Demo",
            "Expired"
        }

        if status not in valid_statuses:
            return False

        if status == "Demo":
            source_type = None
            source_url = None
            expires_at = None

        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                """
                SELECT
                    listing_status,
                    source_type,
                    source_url,
                    expires_at
                FROM internships
                WHERE internship_id = %s
                FOR UPDATE
                """,
                (internship_id,)
            )

            previous = cursor.fetchone()

            if previous is None:
                connection.rollback()
                return False

            previous_status = previous["listing_status"]
            previous_source_type = previous["source_type"]
            previous_source_url = previous["source_url"]
            previous_expires_at = previous["expires_at"]

            if status == "Verified":
                cursor.execute(
                    """
                    UPDATE internships
                    SET
                        listing_status = %s,
                        source_type = %s,
                        source_url = %s,
                        verified_at = CURRENT_TIMESTAMP,
                        expires_at = %s
                    WHERE internship_id = %s
                    """,
                    (
                        status,
                        source_type,
                        source_url,
                        expires_at,
                        internship_id
                    )
                )

            elif status == "Demo":
                cursor.execute(
                    """
                    UPDATE internships
                    SET
                        listing_status = %s,
                        source_type = NULL,
                        source_url = NULL,
                        verified_at = NULL,
                        expires_at = NULL
                    WHERE internship_id = %s
                    """,
                    (status, internship_id)
                )

            else:
                cursor.execute(
                    """
                    UPDATE internships
                    SET
                        listing_status = %s,
                        source_type = %s,
                        source_url = %s,
                        verified_at = NULL,
                        expires_at = %s
                    WHERE internship_id = %s
                    """,
                    (
                        status,
                        source_type,
                        source_url,
                        expires_at,
                        internship_id
                    )
                )

            cursor.execute(
                """
                INSERT INTO internship_moderation_logs (
                    internship_id,
                    admin_user_id,
                    previous_status,
                    new_status,
                    previous_source_type,
                    new_source_type,
                    previous_source_url,
                    new_source_url,
                    previous_expires_at,
                    new_expires_at
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s
                )
                """,
                (
                    internship_id,
                    admin_user_id,
                    previous_status,
                    status,
                    previous_source_type,
                    source_type,
                    previous_source_url,
                    source_url,
                    previous_expires_at,
                    expires_at
                )
            )

            connection.commit()
            return True

        except Exception as error:
            connection.rollback()
            print(
                "Error updating internship and audit log:",
                error
            )
            return False

        finally:
            if cursor:
                cursor.close()

            connection.close()

    def get_moderation_history(
        self,
        internship_id=None,
        limit=100
    ):
        """
        Retrieve read-only moderation history.

        Returns:
            list: Audit records.
            None: Database connection or query failure.
        """

        if not isinstance(limit, int) or not 1 <= limit <= 200:
            return None

        if internship_id is not None:
            if not isinstance(internship_id, int) or internship_id <= 0:
                return None

        connection = get_connection()

        if connection is None:
            return None

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    logs.log_id,
                    logs.internship_id,
                    logs.admin_user_id,
                    logs.previous_status,
                    logs.new_status,
                    logs.previous_source_type,
                    logs.new_source_type,
                    logs.previous_source_url,
                    logs.new_source_url,
                    logs.previous_expires_at,
                    logs.new_expires_at,
                    logs.changed_at,

                    i.role AS internship_role,
                    c.company_name,
                    u.full_name AS admin_name

                FROM internship_moderation_logs logs

                JOIN internships i
                    ON logs.internship_id = i.internship_id

                JOIN companies c
                    ON i.company_id = c.company_id

                JOIN users u
                    ON logs.admin_user_id = u.user_id
            """

            params = []

            if internship_id is not None:
                query += " WHERE logs.internship_id = %s"
                params.append(internship_id)

            query += """
                ORDER BY
                    logs.changed_at DESC,
                    logs.log_id DESC
                LIMIT %s
            """

            params.append(limit)

            cursor.execute(query, tuple(params))

            return cursor.fetchall()

        except Exception as error:
            print("Error retrieving moderation history:", error)
            return None

        finally:
            if cursor:
                cursor.close()

            connection.close()
