import httpx
from app.core.config import settings
from app.schemas.review import PRReviewResponse


async def fetch_pr_diff(repo_full_name: str, pr_number: int) -> str:
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}"
    headers = {
        "Authorization": f"Bearer {settings.github_token}",
        "Accept": "application/vnd.github.v3.diff",
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers, follow_redirects=True)
        response.raise_for_status()
        return response.text


def format_review_markdown(review: PRReviewResponse) -> str:
    status_badge = "✅ **Approved**" if review.approved else "🚨 **Changes Requested**"
    lines = [
        f"## 🤖 Autonomous AI PR Review — {status_badge}",
        f"**Summary:** {review.summary}\n",
    ]

    if not review.issues:
        lines.append("🎉 No bugs or security issues found. Clean code!")
    else:
        lines.append("### 🔍 Issues Found:")
        for idx, issue in enumerate(review.issues, 1):
            lines.append(
                f"{idx}. **[{issue.severity.upper()}]** `{issue.file_path}`"
                f"{f' (Line {issue.line_number})' if issue.line_number else ''}\n"
                f"   - **Problem:** {issue.description}\n"
                f"   - **Suggested Fix:** `{issue.suggested_fix}`\n"
            )
    return "\n".join(lines)


async def post_pr_comment(repo_full_name: str, pr_number: int, review: PRReviewResponse) -> None:
    url = f"https://api.github.com/repos/{repo_full_name}/issues/{pr_number}/comments"
    headers = {
        "Authorization": f"Bearer {settings.github_token}",
        "Accept": "application/vnd.github+json",
    }
    body = {"body": format_review_markdown(review)}

    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers, json=body)
        response.raise_for_status()