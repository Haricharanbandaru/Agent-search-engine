
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.services.open_service import open_page
from app.services.inspect_service import inspect_page
from app.services.search_service import search_web

load_dotenv()

app = FastAPI(
    title="Agent Search Engine",
    description="A search engine designed for AI agents.",
    version="1.0.0"
)


class FindRequest(BaseModel):
    query: str = Field(min_length=2, max_length=500)
    max_results: int = Field(default=5, ge=1, le=10)
    search_depth: str = "advanced"

class InspectRequest(BaseModel):
    url: str

class OpenRequest(BaseModel):
    url: str
    query: str = ""
    max_chars: int = 5000

@app.get("/")
def home():
    return {
        "message": "Agent Search Engine is running!"
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "tavily_api_key_configured": bool(
            os.getenv("TAVILY_API_KEY")
        )
    }


@app.post("/find")
def find(request: FindRequest):
    if request.search_depth not in ["basic", "advanced"]:
        raise HTTPException(
            status_code=400,
            detail="search_depth must be basic or advanced"
        )

    try:
        result = search_web(
            query=request.query,
            max_results=request.max_results,
            search_depth=request.search_depth
        )

        return {
            "status": "success",
            "data": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Search service failed: {str(error)}"
        )

@app.post("/inspect")
def inspect(request: InspectRequest):
    try:
        result = inspect_page(request.url)

        return {
            "status": "success",
            "data": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Inspection failed: {str(error)}"
        )

@app.post("/open")
def open_endpoint(request: OpenRequest):
    if not 100 <= request.max_chars <= 10000:
        raise HTTPException(
            status_code=400,
            detail="max_chars must be between 100 and 10000"
        )

    try:
        result = open_page(
            url=request.url,
            query=request.query,
            max_chars=request.max_chars
        )

        return {
            "status": "success",
            "data": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Page extraction failed: {str(error)}"
        )