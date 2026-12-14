from fastapi import APIRouter
from app.schemas.review import PRReviewRequest,Issueitem,PRReviewResponse

router =APIRouter(prefix="/app/v1",tags=[" PR Review"])

@router.post("/review", response_model=PRReviewResponse)

async def review_pull_request( payload:PRReviewRequest):

    issues:list[Issueitem]= []
    if "password" in payload.code_diff.lower() or "api_key" in payload.code_diff.lower():

        issues.append(Issueitem(
            severity="critical",
            file_path="unknown",
            description="Potential hardcoded secret detected in diff.",
            suggested_fix="Move secrets to environment variables (.env).",    
            ))

    return PRReviewResponse(
            repo_name=payload.repo_name,
            pr_number=payload.pr_number,
            summary=f"Scanned diff ({len(payload.code_diff)} chars). Found {len(issues)} issue(s).",
            issues=issues,
            approved=len(issues) == 0,

        )
