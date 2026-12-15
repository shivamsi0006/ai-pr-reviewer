from google import genai
from google.genai import types
from app.core.config import settings
from app.schemas.review import PRReviewRequest, PRReviewResponse

client = genai.Client(api_key=settings.gemini_api_key)

SYSTEM_PROMPT = """
You are a Principal Software Engineer & Security Auditor reviewing a Git Pull Request.
Analyze the provided code diff carefully for:
1. Logic bugs, edge cases, and runtime crashes.
2. Security vulnerabilities (hardcoded secrets, SQL injection, XSS, unsafe deserialization).
3. Performance bottlenecks or bad practices.

Be concise, actionable, and provide exact suggested fixes.
If there are high or critical issues, set 'approved' to false. Otherwise true.
"""


async def analyze_pr_with_ai(payload: PRReviewRequest) -> PRReviewResponse:
    user_prompt = f"""
    Repository: {payload.repo_name}
    PR Number: {payload.pr_number}

    Code Diff:
    ```diff
    {payload.code_diff}
    ```
    """

    response = await client.aio.models.generate_content(
        model=settings.gemini_model,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=PRReviewResponse,
            temperature=0.1,  # Low temperature taaki AI consistent aur strict rahe
        ),
    )

    # Gemini response seedha Pydantic object mein parse ho jayega
    return response.parsed