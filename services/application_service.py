from repositories.application_repository import ApplicationRepository


class ApplicationService:

    VALID_STATUSES = {
        "Saved",
        "Applied",
        "Interview",
        "Rejected",
        "Selected"
    }

    def __init__(self):
        self.application_repo = ApplicationRepository()

    def save_application(self, user_id, internship_id, notes=None):
        return self.application_repo.add_application(
            user_id,
            internship_id,
            status="Saved",
            notes=notes
        )

    def update_application_status(
        self,
        user_id,
        internship_id,
        status
    ):
        if status not in self.VALID_STATUSES:
            print("Invalid application status.")
            return False

        return self.application_repo.update_status(
            user_id,
            internship_id,
            status
        )

    def update_application_notes(
        self,
        user_id,
        internship_id,
        notes
    ):
        if notes is not None and len(notes) > 2000:
            return False

        return self.application_repo.update_notes(
            user_id,
            internship_id,
            notes
        )

    def get_application_tracker(self, user_id):
        return self.application_repo.get_user_applications(user_id)