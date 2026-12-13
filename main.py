from fastapi import FastAPI

app= FastAPI(title=" Autonomus Pr Reviewer" ,version="0.1.0")

@app.get("/health")
def health_check():
    return{
        "Status": "OK","message":"PR Reviewer service is running"
        }
 