from typing import Literal
from pydantic import BaseModel,Field

class PRReviewRequest(BaseModel):
    repo_name:str =Field(...,examples=(["shivam/payment-service"]))
    pr_number:int=Field(...,gt=0,examples=([42]))
    code_diff: str =Field(..., min_length=10 ,description="Git diff string of the PR")


class Issueitem(BaseModel):
    severity: Literal["Low","medium","high","critical"]
    file_path:str
    line_number:int | None= None
    description:str
    suggested_fix:str

class PRReviewResponse(BaseModel):
    repo_name:str
    pr_number:int
    summary:str
    issues:list[Issueitem]
    approved:bool