
import os
import secrets
import hmac
from pathlib import Path
from html import escape

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware

from services.auth_service import AuthService
from services.authorization_service import AuthorizationService
from services.dashboard_service import DashboardService
from services.matching_service import MatchingService
from services.eligibility_service import EligibilityService
from services.bookmark_service import BookmarkService
from services.application_service import ApplicationService
from services.profile_service import ProfileService

from repositories.user_repository import UserRepository
from repositories.internship_repository import InternshipRepository

from api.admin_moderation import create_admin_moderation_router

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

SESSION_SECRET = os.getenv("SESSION_SECRET")

if not SESSION_SECRET:
    raise RuntimeError("SESSION_SECRET is missing from .env")

APP_ENV = os.getenv("APP_ENV", "development").lower()


app = FastAPI(
    title="Internship Radar",
    description="A student-focused internship discovery platform.",
    version="1.0.0"
)


app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    session_cookie="internship_radar_session",
    max_age=60 * 60 * 8,
    same_site="lax",
    https_only=APP_ENV == "production"
)


app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


templates = Jinja2Templates(directory=TEMPLATES_DIR)


auth_service = AuthService()
dashboard_service = DashboardService()
matching_service = MatchingService()
eligibility_service = EligibilityService()
bookmark_service = BookmarkService()
application_service = ApplicationService()
profile_service = ProfileService()

user_repository = UserRepository()
internship_repository = InternshipRepository()

authorization_service = AuthorizationService(user_repository)


class RegisterRequest(BaseModel):
    full_name: str
    email: str
    password: str
    degree: str
    graduation_year: int


class LoginRequest(BaseModel):
    email: str
    password: str


class ApplicationStatusRequest(BaseModel):
    status: str


class ApplicationNotesRequest(BaseModel):
    notes: str


class ProfileUpdateRequest(BaseModel):
    full_name: str
    degree: str
    graduation_year: int


class SkillAddRequest(BaseModel):
    skill_id: int
    proficiency: str


class SkillUpdateRequest(BaseModel):
    proficiency: str


# --------------------------------------------------
# SECURITY AND AUTHORIZATION
# --------------------------------------------------

def create_csrf_token(request: Request):
    token = secrets.token_urlsafe(32)
    request.session["csrf_token"] = token
    return token


def verify_csrf_token(request: Request, submitted_token: str):
    expected_token = request.session.get("csrf_token")

    if not expected_token or not submitted_token:
        raise HTTPException(
            status_code=403,
            detail="Invalid or missing security token."
        )

    if not hmac.compare_digest(expected_token, submitted_token):
        raise HTTPException(
            status_code=403,
            detail="Invalid or missing security token."
        )


def get_current_user(request: Request):
    """
    Fetch the authenticated user and current role from the database.

    The role is deliberately not trusted from the session.
    """

    user_id = request.session.get("user_id")

    if user_id is None:
        return None

    user = authorization_service.get_current_user(user_id)

    if user is None:
        request.session.clear()

    return user


def get_current_student(request: Request):
    user = get_current_user(request)

    if not authorization_service.is_student(user):
        return None

    return user


def require_student(request: Request):
    user = get_current_user(request)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Please log in to continue."
        )

    if not authorization_service.is_student(user):
        raise HTTPException(
            status_code=403,
            detail="Student access only."
        )

    return user


def require_admin(request: Request):
    user = get_current_user(request)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Please log in to continue."
        )

    if not authorization_service.is_admin(user):
        raise HTTPException(
            status_code=403,
            detail="Administrator access required."
        )

    return user


def get_student_page_access(request: Request):
    """
    Used by student HTML pages.

    Returns a Student dictionary when access is allowed.
    Otherwise returns a redirect response.
    """

    user = get_current_user(request)

    if user is None:
        return RedirectResponse("/login", status_code=303)

    if not authorization_service.is_student(user):
        return RedirectResponse("/admin", status_code=303)

    return user


def get_authenticated_redirect(request: Request):
    """
    Redirect an authenticated user to the correct dashboard.
    """

    user = get_current_user(request)

    if user is None:
        return None

    if authorization_service.is_admin(user):
        return RedirectResponse("/admin", status_code=303)

    return RedirectResponse("/dashboard", status_code=303)


# --------------------------------------------------
# PUBLIC PAGES
# --------------------------------------------------

@app.get("/")
def home(request: Request):
    redirect = get_authenticated_redirect(request)

    if redirect is not None:
        return redirect

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "platform_name": "Internship Radar",
            "tagline": "Discover internships. Build your future."
        }
    )


@app.get("/register")
def registration_page(request: Request):
    redirect = get_authenticated_redirect(request)

    if redirect is not None:
        return redirect

    csrf_token = create_csrf_token(request)

    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"csrf_token": csrf_token}
    )


@app.get("/login")
def login_page(request: Request):
    redirect = get_authenticated_redirect(request)

    if redirect is not None:
        return redirect

    csrf_token = create_csrf_token(request)

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"csrf_token": csrf_token}
    )


# --------------------------------------------------
# AUTHENTICATION API
# --------------------------------------------------

@app.post("/api/auth/register")
def register_student(payload: RegisterRequest, request: Request):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    result = auth_service.register_student(
        full_name=payload.full_name,
        email=payload.email,
        password=payload.password,
        degree=payload.degree,
        graduation_year=payload.graduation_year
    )

    if not result["success"]:
        message = result["message"]

        if "database" in message.lower():
            raise HTTPException(status_code=503, detail=message)

        if "already exists" in message.lower():
            raise HTTPException(status_code=409, detail=message)

        raise HTTPException(status_code=400, detail=message)

    return {
        "success": True,
        "message": result["message"],
        "user_id": result["user_id"]
    }


@app.post("/api/auth/login")
def login_student(payload: LoginRequest, request: Request):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    result = auth_service.login(
        email=payload.email,
        password=payload.password
    )

    if not result["success"]:
        message = result["message"]

        if "database" in message.lower():
            raise HTTPException(status_code=503, detail=message)

        raise HTTPException(status_code=401, detail=message)

    user = result["user"]
    role = user.get("role", "Student")

    if role not in AuthorizationService.VALID_ROLES:
        raise HTTPException(
            status_code=403,
            detail="This account has an invalid role."
        )

    request.session.clear()
    request.session["user_id"] = user["user_id"]
    request.session["csrf_token"] = secrets.token_urlsafe(32)

    return {
        "success": True,
        "message": result["message"],
        "user": user,
        "redirect_url": (
            "/admin" if role == "Admin" else "/dashboard"
        )
    }


@app.get("/api/auth/me")
def current_user(request: Request):
    user = get_current_user(request)

    if user is None:
        return {"authenticated": False}

    return {
        "authenticated": True,
        "user": user
    }


@app.post("/api/auth/logout")
def logout_student(request: Request):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    request.session.clear()

    return {
        "success": True,
        "message": "Logged out successfully."
    }


# --------------------------------------------------
# STEP 73: ADMIN DASHBOARD
# --------------------------------------------------

@app.get("/admin")
def admin_dashboard(
    request: Request,
    status: str = "",
    search: str = ""
):
    admin = require_admin(request)

    status = status.strip()
    search = search.strip()

    valid_statuses = {
        "",
        "Verified",
        "Unverified",
        "Demo",
        "Expired"
    }

    if status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid internship status filter."
        )

    if len(search) > 100:
        raise HTTPException(
            status_code=400,
            detail="Search cannot exceed 100 characters."
        )

    stats = internship_repository.get_admin_dashboard_stats()

    if stats is None:
        raise HTTPException(
            status_code=503,
            detail="Unable to load Admin Dashboard statistics."
        )

    internships = internship_repository.get_admin_internships(
        status=status or None,
        search=search or None
    )

    if internships is None:
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve internship listings."
        )

    csrf_token = create_csrf_token(request)

    return templates.TemplateResponse(
        request=request,
        name="admin_dashboard.html",
        context={
            "admin": admin,
            "stats": stats,
            "internships": internships,
            "selected_status": status,
            "search": search,
            "csrf_token": csrf_token
        }
    )


# --------------------------------------------------
# STUDENT DASHBOARD
# --------------------------------------------------

@app.get("/dashboard")
def student_dashboard(request: Request):
    student = get_student_page_access(request)

    if isinstance(student, RedirectResponse):
        return student

    dashboard = dashboard_service.get_dashboard(student["user_id"])

    if dashboard is None:
        raise HTTPException(
            status_code=503,
            detail="Unable to load your dashboard."
        )

    csrf_token = create_csrf_token(request)

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "student": student,
            "dashboard": dashboard,
            "csrf_token": csrf_token
        }
    )


# --------------------------------------------------
# INTERNSHIP DISCOVERY
# --------------------------------------------------

@app.get("/internships")
def browse_internships(
    request: Request,
    role: str = "",
    company: str = "",
    location: str = "",
    work_mode: str = ""
):
    student = get_student_page_access(request)

    if isinstance(student, RedirectResponse):
        return student

    role = role.strip()
    company = company.strip()
    location = location.strip()
    work_mode = work_mode.strip()

    if role or company or location or work_mode:
        internships = internship_repository.search_internships(
            role=role or None,
            company=company or None,
            location=location or None,
            work_mode=work_mode or None
        )
    else:
        internships = internship_repository.get_all_internships()

    return templates.TemplateResponse(
        request=request,
        name="internships.html",
        context={
            "student": student,
            "internships": internships,
            "role": role,
            "company": company,
            "location": location,
            "work_mode": work_mode
        }
    )


@app.get("/internships/{internship_id}")
def internship_details(
    internship_id: int,
    request: Request
):
    student = get_student_page_access(request)

    if isinstance(student, RedirectResponse):
        return student

    internship = internship_repository.get_internship_by_id(
        internship_id
    )

    if internship is None:
        raise HTTPException(
            status_code=404,
            detail="Internship not found."
        )

    internship_skills = internship_repository.get_internship_skills(
        internship_id
    )

    match_result = matching_service.calculate_match(
        student["user_id"],
        internship_id
    )

    if match_result is None:
        raise HTTPException(
            status_code=503,
            detail="Unable to calculate your skill match."
        )

    eligibility_result = eligibility_service.check_eligibility(
        student,
        internship
    )

    student_bookmarks = bookmark_service.get_bookmarks(
        student["user_id"]
    )

    is_bookmarked = any(
        item["internship_id"] == internship_id
        for item in student_bookmarks
    )

    student_applications = application_service.get_application_tracker(
        student["user_id"]
    )

    is_in_applications = any(
        item["internship_id"] == internship_id
        for item in student_applications
    )

    csrf_token = create_csrf_token(request)

    return templates.TemplateResponse(
        request=request,
        name="internship_detail.html",
        context={
            "student": student,
            "internship": internship,
            "internship_skills": internship_skills,
            "match": match_result,
            "eligibility": eligibility_result,
            "is_bookmarked": is_bookmarked,
            "is_in_applications": is_in_applications,
            "csrf_token": csrf_token
        }
    )


# --------------------------------------------------
# BOOKMARKS
# --------------------------------------------------

@app.get("/bookmarks")
def student_bookmarks(request: Request):
    student = get_student_page_access(request)

    if isinstance(student, RedirectResponse):
        return student

    bookmarks = bookmark_service.get_bookmarks(
        student["user_id"]
    )

    csrf_token = create_csrf_token(request)

    return templates.TemplateResponse(
        request=request,
        name="bookmarks.html",
        context={
            "student": student,
            "bookmarks": bookmarks,
            "csrf_token": csrf_token
        }
    )


@app.post("/api/bookmarks/{internship_id}/add")
def add_bookmark(internship_id: int, request: Request):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    student = require_student(request)

    internship = internship_repository.get_internship_by_id(
        internship_id
    )

    if internship is None:
        raise HTTPException(
            status_code=404,
            detail="Internship not found."
        )

    success = bookmark_service.bookmark_internship(
        student["user_id"],
        internship_id
    )

    if not success:
        raise HTTPException(
            status_code=409,
            detail="Bookmark could not be added. It may already exist."
        )

    return {
        "success": True,
        "message": "Internship bookmarked successfully."
    }


@app.post("/api/bookmarks/{internship_id}/remove")
def remove_bookmark(internship_id: int, request: Request):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    student = require_student(request)

    success = bookmark_service.remove_bookmark(
        student["user_id"],
        internship_id
    )

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Bookmark not found or could not be removed."
        )

    return {
        "success": True,
        "message": "Bookmark removed successfully."
    }


# --------------------------------------------------
# APPLICATION TRACKER
# --------------------------------------------------

@app.post("/api/applications/{internship_id}/save")
def save_application(internship_id: int, request: Request):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    student = require_student(request)

    internship = internship_repository.get_internship_by_id(
        internship_id
    )

    if internship is None:
        raise HTTPException(
            status_code=404,
            detail="Internship not found."
        )

    existing_applications = application_service.get_application_tracker(
        student["user_id"]
    )

    already_saved = any(
        item["internship_id"] == internship_id
        for item in existing_applications
    )

    if already_saved:
        raise HTTPException(
            status_code=409,
            detail="This internship is already in your applications."
        )

    application_id = application_service.save_application(
        student["user_id"],
        internship_id
    )

    if application_id is None:
        raise HTTPException(
            status_code=503,
            detail="Unable to save this application. Please try again."
        )

    return {
        "success": True,
        "message": "Internship saved to your applications.",
        "application_id": application_id
    }


@app.get("/applications")
def student_applications(request: Request):
    student = get_student_page_access(request)

    if isinstance(student, RedirectResponse):
        return student

    applications = application_service.get_application_tracker(
        student["user_id"]
    )

    csrf_token = create_csrf_token(request)

    return templates.TemplateResponse(
        request=request,
        name="applications.html",
        context={
            "student": student,
            "applications": applications,
            "csrf_token": csrf_token
        }
    )


@app.post("/api/applications/{internship_id}/status")
def update_application_status(
    internship_id: int,
    payload: ApplicationStatusRequest,
    request: Request
):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    student = require_student(request)

    if payload.status not in ApplicationService.VALID_STATUSES:
        raise HTTPException(
            status_code=400,
            detail="Invalid application status."
        )

    existing_applications = application_service.get_application_tracker(
        student["user_id"]
    )

    application_exists = any(
        item["internship_id"] == internship_id
        for item in existing_applications
    )

    if not application_exists:
        raise HTTPException(
            status_code=404,
            detail="Application not found."
        )

    success = application_service.update_application_status(
        student["user_id"],
        internship_id,
        payload.status
    )

    if not success:
        raise HTTPException(
            status_code=503,
            detail="Unable to update application status."
        )

    return {
        "success": True,
        "message": "Application status updated.",
        "status": payload.status
    }


@app.post("/api/applications/{internship_id}/notes")
def update_application_notes(
    internship_id: int,
    payload: ApplicationNotesRequest,
    request: Request
):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    student = require_student(request)

    notes = payload.notes.strip()

    if len(notes) > 2000:
        raise HTTPException(
            status_code=400,
            detail="Notes cannot exceed 2000 characters."
        )

    existing_applications = application_service.get_application_tracker(
        student["user_id"]
    )

    application_exists = any(
        item["internship_id"] == internship_id
        for item in existing_applications
    )

    if not application_exists:
        raise HTTPException(
            status_code=404,
            detail="Application not found."
        )

    success = application_service.update_application_notes(
        student["user_id"],
        internship_id,
        notes or None
    )

    if not success:
        raise HTTPException(
            status_code=503,
            detail="Unable to update application notes."
        )

    return {
        "success": True,
        "message": "Application notes saved."
    }


# --------------------------------------------------
# STUDENT PROFILE AND SKILLS
# --------------------------------------------------

@app.get("/profile")
def student_profile(request: Request):
    student = get_student_page_access(request)

    if isinstance(student, RedirectResponse):
        return student

    user_skills = profile_service.get_skills(
        student["user_id"]
    )

    available_skills = profile_service.get_available_skills()

    csrf_token = create_csrf_token(request)

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "student": student,
            "user_skills": user_skills,
            "available_skills": available_skills,
            "csrf_token": csrf_token
        }
    )


@app.post("/api/profile/update")
def update_student_profile(
    payload: ProfileUpdateRequest,
    request: Request
):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    student = require_student(request)

    if not payload.full_name.strip():
        raise HTTPException(
            status_code=400,
            detail="Full name cannot be empty."
        )

    if not payload.degree.strip():
        raise HTTPException(
            status_code=400,
            detail="Degree cannot be empty."
        )

    if payload.graduation_year < 2000 or payload.graduation_year > 2100:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid graduation year."
        )

    success = profile_service.update_profile(
        student["user_id"],
        payload.full_name,
        payload.degree,
        payload.graduation_year
    )

    if not success:
        raise HTTPException(
            status_code=503,
            detail="Unable to update your profile."
        )

    return {
        "success": True,
        "message": "Profile updated successfully."
    }


@app.post("/api/profile/skills/add")
def add_profile_skill(
    payload: SkillAddRequest,
    request: Request
):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    student = require_student(request)

    available_skills = profile_service.get_available_skills()

    valid_skill_ids = {
        skill["skill_id"]
        for skill in available_skills
    }

    if payload.skill_id not in valid_skill_ids:
        raise HTTPException(
            status_code=404,
            detail="Selected skill does not exist."
        )

    if payload.proficiency not in ProfileService.VALID_PROFICIENCIES:
        raise HTTPException(
            status_code=400,
            detail="Invalid proficiency level."
        )

    success = profile_service.add_skill(
        student["user_id"],
        payload.skill_id,
        payload.proficiency
    )

    if not success:
        raise HTTPException(
            status_code=409,
            detail="Skill could not be added. It may already exist."
        )

    return {
        "success": True,
        "message": "Skill added successfully."
    }


@app.post("/api/profile/skills/{skill_id}/update")
def update_profile_skill(
    skill_id: int,
    payload: SkillUpdateRequest,
    request: Request
):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    student = require_student(request)

    if payload.proficiency not in ProfileService.VALID_PROFICIENCIES:
        raise HTTPException(
            status_code=400,
            detail="Invalid proficiency level."
        )

    user_skills = profile_service.get_skills(
        student["user_id"]
    )

    owns_skill = any(
        skill["skill_id"] == skill_id
        for skill in user_skills
    )

    if not owns_skill:
        raise HTTPException(
            status_code=404,
            detail="Skill not found in your profile."
        )

    success = profile_service.update_skill(
        student["user_id"],
        skill_id,
        payload.proficiency
    )

    if not success:
        raise HTTPException(
            status_code=503,
            detail="Unable to update skill proficiency."
        )

    return {
        "success": True,
        "message": "Skill proficiency updated."
    }


@app.post("/api/profile/skills/{skill_id}/remove")
def remove_profile_skill(
    skill_id: int,
    request: Request
):
    verify_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", "")
    )

    student = require_student(request)

    user_skills = profile_service.get_skills(
        student["user_id"]
    )

    owns_skill = any(
        skill["skill_id"] == skill_id
        for skill in user_skills
    )

    if not owns_skill:
        raise HTTPException(
            status_code=404,
            detail="Skill not found in your profile."
        )

    success = profile_service.remove_skill(
        student["user_id"],
        skill_id
    )

    if not success:
        raise HTTPException(
            status_code=503,
            detail="Unable to remove skill."
        )

    return {
        "success": True,
        "message": "Skill removed successfully."
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Internship Radar"
    }

app.include_router(
    create_admin_moderation_router(
        internship_repository=internship_repository,
        require_admin=require_admin,
        verify_csrf_token=verify_csrf_token
    )
)