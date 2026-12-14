
from datetime import date
from urllib.parse import urlparse

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from repositories.moderation_audit_repository import (
    ModerationAuditRepository
)


class AdminListingModerationRequest(BaseModel):
    status: str
    source_type: str | None = Field(default=None, max_length=100)
    source_url: str | None = Field(default=None, max_length=1000)
    expires_at: date | None = None
    vacancy_confirmed: bool = False


def create_admin_moderation_router(
    internship_repository,
    require_admin,
    verify_csrf_token,
    moderation_repository=None
):
    router = APIRouter()

    if moderation_repository is None:
        moderation_repository = ModerationAuditRepository()

    valid_statuses = {
        "Verified",
        "Unverified",
        "Demo",
        "Expired"
    }

    @router.post(
        "/api/admin/internships/{internship_id}/verification"
    )
    def moderate_internship(
        internship_id: int,
        payload: AdminListingModerationRequest,
        request: Request
    ):
        verify_csrf_token(
            request,
            request.headers.get("X-CSRF-Token", "")
        )

        admin = require_admin(request)

        if payload.status not in valid_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid internship listing status."
            )

        source_type = (
            payload.source_type.strip()
            if payload.source_type
            else None
        )

        source_url = (
            payload.source_url.strip()
            if payload.source_url
            else None
        )

        if payload.status == "Verified":

            if not payload.vacancy_confirmed:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Confirm that the specific internship "
                        "vacancy has been reviewed before verification."
                    )
                )

            if not source_type or not source_url:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Source type and source URL are required "
                        "for verified listings."
                    )
                )

        if source_url:
            try:
                parsed_url = urlparse(source_url)

                if (
                    parsed_url.scheme not in {"http", "https"}
                    or not parsed_url.hostname
                    or parsed_url.username is not None
                    or parsed_url.password is not None
                ):
                    raise ValueError("Invalid source URL.")

            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Enter a valid HTTP or HTTPS source URL."
                )

        if (
            payload.status == "Verified"
            and payload.expires_at is not None
            and payload.expires_at <= date.today()
        ):
            raise HTTPException(
                status_code=400,
                detail="A verified listing must have a future expiry date."
            )

        internship = internship_repository.get_internship_by_id(
            internship_id
        )

        if internship is None:
            raise HTTPException(
                status_code=404,
                detail="Internship not found."
            )

        success = (
            moderation_repository.update_listing_verification_with_audit(
                internship_id=internship_id,
                admin_user_id=admin["user_id"],
                status=payload.status,
                source_type=source_type,
                source_url=source_url,
                expires_at=payload.expires_at
            )
        )

        if not success:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Unable to update internship listing "
                    "or record its moderation history."
                )
            )

        return {
            "success": True,
            "message": (
                "Internship listing updated and audit log recorded."
            ),
            "internship_id": internship_id,
            "status": payload.status,
            "updated_by": admin["user_id"]
        }

    @router.get("/api/admin/moderation-history")
    def get_moderation_history(
        request: Request,
        internship_id: int | None = None,
        limit: int = 100
    ):
        require_admin(request)

        if internship_id is not None and internship_id <= 0:
            raise HTTPException(
                status_code=400,
                detail="Internship ID must be a positive integer."
            )

        if not 1 <= limit <= 200:
            raise HTTPException(
                status_code=400,
                detail="History limit must be between 1 and 200."
            )

        history = moderation_repository.get_moderation_history(
            internship_id=internship_id,
            limit=limit
        )

        if history is None:
            raise HTTPException(
                status_code=503,
                detail="Unable to retrieve moderation history."
            )

        return {
            "success": True,
            "count": len(history),
            "history": history
        }

    return router
