
from datetime import date


class EligibilityService:

    def check_eligibility(self, user, internship):

        reasons = []

        graduation_year = user.get("graduation_year")

        if graduation_year is None:
            reasons.append("Graduation year is missing.")

        deadline = internship.get("application_deadline")

        if deadline is not None and deadline < date.today():
            reasons.append("Application deadline has passed.")

        is_eligible = len(reasons) == 0

        return {
            "is_eligible": is_eligible,
            "reasons": reasons
        }
