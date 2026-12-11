
from getpass import getpass

from cli.display import Display
from cli.profile_menu import ProfileMenu

from services.auth_service import AuthService
from services.dashboard_service import DashboardService
from services.matching_service import MatchingService
from services.application_service import ApplicationService
from services.bookmark_service import BookmarkService
from services.profile_service import ProfileService
from services.eligibility_service import EligibilityService

from repositories.internship_repository import InternshipRepository

from utils.input_validator import InputValidator


# ==========================================
# AUTHENTICATION MENU
# ==========================================

def display_auth_menu():

    print("\n===================================")
    print("         INTERNSHIP RADAR")
    print("===================================")
    print("1. Student Registration")
    print("2. Student Login")
    print("3. Exit")
    print("===================================")


def register_student(auth_service):

    print("\n========== STUDENT REGISTRATION ==========")

    full_name = InputValidator.get_non_empty_text(
        "Enter your full name: "
    )

    email = InputValidator.get_non_empty_text(
        "Enter your email: "
    )

    password = getpass("Create password: ")
    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    degree = InputValidator.get_non_empty_text(
        "Enter your degree: "
    )

    graduation_year = InputValidator.get_positive_integer(
        "Enter graduation year: "
    )

    result = auth_service.register_student(
        full_name,
        email,
        password,
        degree,
        graduation_year
    )

    print("\n" + result["message"])

    if result["success"]:
        print("Generated User ID:", result["user_id"])
        print("You can now log in using your email and password.")


def login_student(auth_service):

    print("\n========== STUDENT LOGIN ==========")

    email = InputValidator.get_non_empty_text(
        "Enter your email: "
    )

    password = getpass("Enter your password: ")

    result = auth_service.login(email, password)

    if result["success"]:

        user = result["user"]

        print("\n" + result["message"])
        print("Welcome,", user["full_name"])

        return user

    print("\n" + result["message"])
    return None


# ==========================================
# INPUT HELPERS
# ==========================================

def get_internship_id():

    return InputValidator.get_positive_integer(
        "Enter internship ID: "
    )


# ==========================================
# PROFILE MANAGEMENT
# ==========================================

def manage_profile(profile_service, user_id):

    while True:

        ProfileMenu.display()
        choice = input("Enter your choice: ").strip()

        # 1. View Profile
        if choice == "1":

            profile = profile_service.get_profile(user_id)

            if profile:

                print("\n========== MY PROFILE ==========")
                print("Name:", profile["full_name"])
                print("Email:", profile["email"])
                print("Degree:", profile["degree"])
                print("Graduation Year:", profile["graduation_year"])

            else:
                print("Profile not found.")

        # 2. View Skills
        elif choice == "2":

            skills = profile_service.get_skills(user_id)

            print("\n========== MY SKILLS ==========")

            if not skills:
                print("No skills added yet.")
                continue

            for skill in skills:

                print(
                    f'{skill["skill_id"]}. '
                    f'{skill["skill_name"]} - '
                    f'{skill["proficiency"]}'
                )

        # 3. Add Skill
        elif choice == "3":

            available_skills = profile_service.get_available_skills()

            print("\n========== AVAILABLE SKILLS ==========")

            if not available_skills:
                print("No skills available.")
                continue

            for skill in available_skills:
                print(f'{skill["skill_id"]}. {skill["skill_name"]}')

            skill_id = InputValidator.get_positive_integer(
                "Enter skill ID: "
            )

            print("\n1. Beginner")
            print("2. Intermediate")
            print("3. Advanced")

            levels = {
                "1": "Beginner",
                "2": "Intermediate",
                "3": "Advanced"
            }

            level_choice = input("Choose proficiency: ").strip()
            proficiency = levels.get(level_choice)

            if proficiency is None:
                print("Invalid proficiency.")
                continue

            result = profile_service.add_skill(
                user_id, skill_id, proficiency
            )

            if result:
                print("Skill added successfully!")
            else:
                print("Could not add skill. It may already exist.")

        # 4. Update Skill
        elif choice == "4":

            skills = profile_service.get_skills(user_id)

            if not skills:
                print("You have no skills to update.")
                continue

            print("\n========== MY SKILLS ==========")

            for skill in skills:

                print(
                    f'{skill["skill_id"]}. '
                    f'{skill["skill_name"]} - '
                    f'{skill["proficiency"]}'
                )

            skill_id = InputValidator.get_positive_integer(
                "Enter skill ID to update: "
            )

            print("\n1. Beginner")
            print("2. Intermediate")
            print("3. Advanced")

            levels = {
                "1": "Beginner",
                "2": "Intermediate",
                "3": "Advanced"
            }

            level_choice = input("Choose new proficiency: ").strip()
            proficiency = levels.get(level_choice)

            if proficiency is None:
                print("Invalid proficiency.")
                continue

            result = profile_service.update_skill(
                user_id, skill_id, proficiency
            )

            if result:
                print("Proficiency updated successfully!")
            else:
                print("Skill not found or update failed.")

        # 5. Remove Skill
        elif choice == "5":

            skills = profile_service.get_skills(user_id)

            if not skills:
                print("You have no skills to remove.")
                continue

            print("\n========== MY SKILLS ==========")

            for skill in skills:

                print(
                    f'{skill["skill_id"]}. '
                    f'{skill["skill_name"]} - '
                    f'{skill["proficiency"]}'
                )

            skill_id = InputValidator.get_positive_integer(
                "Enter skill ID to remove: "
            )

            result = profile_service.remove_skill(
                user_id, skill_id
            )

            if result:
                print("Skill removed successfully!")
            else:
                print("Skill not found or removal failed.")

        # 6. Back
        elif choice == "6":
            break

        else:
            print("Invalid choice. Please try again.")


# ==========================================
# ADVANCED INTERNSHIP SEARCH
# ==========================================

def search_internships(internship_repo):

    print("\n========== INTERNSHIP SEARCH ==========")

    role = InputValidator.get_optional_text(
        "Enter job role (leave blank to skip): "
    )

    company = InputValidator.get_optional_text(
        "Enter company name (leave blank to skip): "
    )

    location = InputValidator.get_optional_text(
        "Enter location (leave blank to skip): "
    )

    print("\nWork Mode:")
    print("1. Remote")
    print("2. On-site")
    print("3. Hybrid")
    print("4. Any")

    mode_options = {
        "1": "Remote",
        "2": "On-site",
        "3": "Hybrid",
        "4": None
    }

    mode_choice = input("Choose work mode: ").strip()

    if mode_choice not in mode_options:
        print("Invalid work mode selection.")
        return

    work_mode = mode_options[mode_choice]

    internships = internship_repo.search_internships(
        role=role,
        company=company,
        location=location,
        work_mode=work_mode
    )

    Display.show_internships(internships)


# ==========================================
# AUTHENTICATED STUDENT APPLICATION
# ==========================================

def student_application(user):

    user_id = user["user_id"]

    dashboard_service = DashboardService()
    matching_service = MatchingService()
    application_service = ApplicationService()
    bookmark_service = BookmarkService()
    profile_service = ProfileService()
    eligibility_service = EligibilityService()

    internship_repo = InternshipRepository()

    while True:

        print("\n===================================")
        print("         INTERNSHIP RADAR")
        print("===================================")
        print("1. Student Dashboard")
        print("2. Browse Internships")
        print("3. Search Internships")
        print("4. Check Skill Match")
        print("5. My Applications")
        print("6. My Bookmarks")
        print("7. Manage My Profile & Skills")
        print("8. Save Internship to Applications")
        print("9. Update Application Status")
        print("10. Bookmark Internship")
        print("11. Remove Bookmark")
        print("12. Check Internship Eligibility")
        print("13. Logout")
        print("14. Exit")
        print("===================================")

        choice = input("Enter your choice: ").strip()

        # 1. Student Dashboard
        if choice == "1":

            dashboard = dashboard_service.get_dashboard(user_id)

            if dashboard is None:
                print("Student not found.")
                continue

            profile = dashboard["profile"]

            print("\n========== STUDENT DASHBOARD ==========")
            print("Welcome:", profile["full_name"])
            print("Skills:", dashboard["total_skills"])
            print("Total Internships:", dashboard["total_internships"])
            print("Applications:", dashboard["total_applications"])
            print("Bookmarks:", dashboard["total_bookmarks"])

        # 2. Browse Internships
        elif choice == "2":

            internships = internship_repo.get_all_internships()
            Display.show_internships(internships)

        # 3. Advanced Internship Search
        elif choice == "3":

            search_internships(internship_repo)

        # 4. Check Skill Match
        elif choice == "4":

            internship_id = get_internship_id()

            result = matching_service.calculate_match(
                user_id, internship_id
            )

            print("\n========== SKILL MATCH ==========")
            print("Match Score:", result["match_score"], "%")
            print("Matched Skills:", result["matched_skills"])
            print("Missing Skills:", result["missing_skills"])

        # 5. My Applications
        elif choice == "5":

            applications = application_service.get_application_tracker(
                user_id
            )

            Display.show_applications(applications)

        # 6. My Bookmarks
        elif choice == "6":

            bookmarks = bookmark_service.get_bookmarks(user_id)
            Display.show_bookmarks(bookmarks)

        # 7. Manage Profile and Skills
        elif choice == "7":

            manage_profile(profile_service, user_id)

        # 8. Save Internship to Applications
        elif choice == "8":

            internship_id = get_internship_id()

            notes = InputValidator.get_optional_text(
                "Optional notes: "
            )

            result = application_service.save_application(
                user_id, internship_id, notes
            )

            if result:
                print("Internship saved to your application tracker!")
            else:
                print("Could not save. It may already be in your tracker.")

        # 9. Update Application Status
        elif choice == "9":

            internship_id = get_internship_id()

            print("\n1. Saved")
            print("2. Applied")
            print("3. Interview")
            print("4. Rejected")
            print("5. Selected")

            statuses = {
                "1": "Saved",
                "2": "Applied",
                "3": "Interview",
                "4": "Rejected",
                "5": "Selected"
            }

            status_choice = input("Choose new status: ").strip()
            new_status = statuses.get(status_choice)

            if new_status is None:
                print("Invalid status selection.")
                continue

            result = application_service.update_application_status(
                user_id, internship_id, new_status
            )

            if result:
                print("Application status updated successfully!")
            else:
                print("No matching application found.")

        # 10. Bookmark Internship
        elif choice == "10":

            internship_id = get_internship_id()

            result = bookmark_service.bookmark_internship(
                user_id, internship_id
            )

            if result:
                print("Internship bookmarked successfully!")
            else:
                print("Could not bookmark. It may already be bookmarked.")

        # 11. Remove Bookmark
        elif choice == "11":

            internship_id = get_internship_id()

            result = bookmark_service.remove_bookmark(
                user_id, internship_id
            )

            if result:
                print("Bookmark removed successfully!")
            else:
                print("Bookmark not found.")

        # 12. Check Internship Eligibility
        elif choice == "12":

            internship_id = get_internship_id()

            current_user = profile_service.get_profile(user_id)

            internship = internship_repo.get_internship_by_id(
                internship_id
            )

            if current_user is None:
                print("Student profile not found.")
                continue

            if internship is None:
                print("Internship not found.")
                continue

            result = eligibility_service.check_eligibility(
                current_user, internship
            )

            print("\n========== ELIGIBILITY RESULT ==========")

            if result["is_eligible"]:
                print("You meet the basic eligibility checks!")
            else:
                print("You do not meet the basic eligibility checks.")

            if result["reasons"]:

                print("\nReasons:")

                for reason in result["reasons"]:
                    print("-", reason)

        # 13. Logout
        elif choice == "13":

            print("\nYou have been logged out successfully!")
            return "logout"

        # 14. Exit
        elif choice == "14":

            print("\nThank you for using Internship Radar!")
            return "exit"

        else:

            print("Invalid choice. Please try again.")


# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    auth_service = AuthService()

    while True:

        display_auth_menu()

        choice = input("Enter your choice: ").strip()

        # 1. Registration
        if choice == "1":

            register_student(auth_service)

        # 2. Login
        elif choice == "2":

            user = login_student(auth_service)

            if user is None:
                continue

            session_result = student_application(user)

            if session_result == "exit":
                break

        # 3. Exit
        elif choice == "3":

            print("\nThank you for using Internship Radar!")
            break

        else:

            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
