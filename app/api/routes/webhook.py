import hashlib
import hmac
from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Request
from app.core.config import settings
from app.schemas.review import PRReviewRequest
from app.services.ai_reviewer import analyze_pr_with_ai
from app.services.github_service import fetch_pr_diff, post_pr_comment

router = APIRouter(prefix="/api/v1/webhooks", tags=["Webhooks"])


def verify_github_signature(payload_body: bytes, signature_header: str | None) -> bool:
    if not signature_header:
        return False
    hash_object = hmac.new(
        settings.github_webhook_secret.encode("utf-8"),
        msg=payload_body,
        digestmod=hashlib.sha256,
    )
    expected_signature = "sha256=" + hash_object.hexdigest()
    return hmac.compare_digest(expected_signature, signature_header)


async def process_pr_review_task(repo_name: str, pr_number: int) -> None:
    try:
        diff_text = await fetch_pr_diff(repo_name, pr_number)
        if not diff_text.strip():
            return

        pr_request = PRReviewRequest(
            repo_name=repo_name,
            pr_number=pr_number,
            code_diff=diff_text[:15000],
        )
        review_result = await analyze_pr_with_ai(pr_request)
        await post_pr_comment(repo_name, pr_number, review_result)
        print(f"✅ Review posted successfully on {repo_name}#{pr_number}")
    except Exception as e:
        print(f"❌ Background PR review failed for {repo_name}#{pr_number}: {e}")


@router.post("/github", status_code=202)
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_github_event: str | None = Header(default=None),
    x_hub_signature_256: str | None = Header(default=None),
):
    raw_body = await request.body()

    if not verify_github_signature(raw_body, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    if x_github_event != "pull_request":
        return {"status": "ignored", "reason": f"Event '{x_github_event}' is not handled"}

    payload = await request.json()
    action = payload.get("action")

    if action not in {"opened", "synchronize", "reopened"}:
        return {"status": "ignored", "reason": f"PR action '{action}' ignored"}

    repo_name = payload["repository"]["full_name"]
    pr_number = payload["pull_request"]["number"]

    background_tasks.add_task(process_pr_review_task, repo_name, pr_number)
    return {"status": "accepted", "message": f"Review queued for {repo_name}#{pr_number}"}