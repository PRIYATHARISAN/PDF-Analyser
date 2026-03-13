from pydantic import BaseModel


class QuestionRequest(BaseModel):
    question: str


class SourceInfo(BaseModel):
    chunk: str
    page: int
    relevance: float


class AnswerResponse(BaseModel):
    answer: str
    sources: list[SourceInfo]


class UploadResponse(BaseModel):
    status: str
    message: str
    pages: int
    chunks: int


class HealthResponse(BaseModel):
    status: str
    models_loaded: bool
