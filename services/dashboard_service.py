
from repositories.user_repository import UserRepository
from repositories.skill_repository import SkillRepository
from repositories.application_repository import ApplicationRepository
from repositories.bookmark_repository import BookmarkRepository
from repositories.internship_repository import InternshipRepository


class DashboardService:

    def __init__(self):

        self.user_repo = UserRepository()
        self.skill_repo = SkillRepository()
        self.application_repo = ApplicationRepository()
        self.bookmark_repo = BookmarkRepository()
        self.internship_repo = InternshipRepository()

    def get_dashboard(self, user_id):

        # Student profile
        user = self.user_repo.get_user_by_id(user_id)

        if user is None:
            return None

        # Student skills
        skills = self.skill_repo.get_user_skills(user_id)

        # Application history
        applications = self.application_repo.get_user_applications(
            user_id
        )

        # Bookmarked internships
        bookmarks = self.bookmark_repo.get_user_bookmarks(
            user_id
        )

        # Available internships
        internships = self.internship_repo.get_all_internships()

        return {
            "profile": user,
            "skills": skills,
            "applications": applications,
            "bookmarks": bookmarks,
            "total_internships": len(internships),
            "total_skills": len(skills),
            "total_applications": len(applications),
            "total_bookmarks": len(bookmarks)
        }
