from fastapi import APIRouter,HTTPException
from app.schemas.review import PRReviewRequest,Issueitem,PRReviewResponse
from app.services.ai_reviewer import analyze_pr_with_ai

router =APIRouter(prefix="/app/v1",tags=[" PR Review"])

@router.post("/review", response_model=PRReviewResponse)
async def review_pull_request(payload: PRReviewRequest):
    try:
        review_result = await analyze_pr_with_ai(payload)
        return review_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Review failed: {str(e)}")