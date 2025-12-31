from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
from graph import app_graph

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    context: Optional[Dict[str, Any]] = None


@app.post("/query")
def run_query(data: QueryRequest):
    result = app_graph.invoke({
        "query": data.query,
        "context": data.context
    })

    return {
        "response": result["response"]
    }
