from pydantic import BaseModel
from datetime import datetime
from typing import List


class ChatStreamRequest(BaseModel):
    query: str


class Step(BaseModel):
    id: str
    step_type: str
    title: str
    status: str
    content: str


class ChatStreamItemResponse(BaseModel):
    id: str
    steps: list[Step] = []
    content: str = ""


class ToolData(BaseModel):
    status: str
    name: str
    content: str


class Tool(BaseModel):
    tool_type: str
    data: ToolData


class SearchArxivRequest(BaseModel):
    query: str
    num: int = 3


class SearchArxivResponseItem(BaseModel):
    id: str
    title: str
    summary: str
    published: datetime
    updated: datetime
    authors: List[str]
    links: List[str]
    doi: str


class SearchArxivResponse(BaseModel):
    items: List[SearchArxivResponseItem]



