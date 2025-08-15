from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str
    top_n: int = 5
