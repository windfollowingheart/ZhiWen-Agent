from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse, HTMLResponse
from pydantic import Json
from model.model import (
    ChatStreamRequest,
    ChatStreamItemResponse,
    Step,
)
import asyncio
import json
from service.agent import AgentService
from service.lightrag import LightRAGService

app = FastAPI()

agent_service = AgentService()
lightrag_service = LightRAGService()


# @app.get("/")
# def read_root():
#     path = "/home/ubu/codexxx/LightRAG/examples/knowledge_graph.html"
#     content = ""
#     with open(path, "r") as f:
#         content = f.read()
#     return HTMLResponse(content=content, media_type="text/html")


@app.get("/graph/complete")
async def read_root():
    html_content = await lightrag_service.graph_all()
    return HTMLResponse(content=html_content, media_type="text/html")


@app.post("/user/login")
def login():
    return JSONResponse(status_code=200, content={"message": "Login successful"})


# 定义生成器
async def register_generator1():
    result = ChatStreamItemResponse(
        id=f"id_",
    )
    yield f"data: {json.dumps(result.model_dump())}\n\n"
    result.steps.append(
        Step(
            id="step_1",
            title="Step 1",
            status="loading",
            content="",
        ),
    )
    for i in range(1000):
        result.steps[-1].content += f"text_{i} "
        result.steps[-1].status = "loading"
        yield f"data: {json.dumps(result.model_dump())}\n\n"
        await asyncio.sleep(0.01)
    result.steps[-1].status = "success"
    yield f"data: {json.dumps(result.model_dump())}\n\n"
    # await asyncio.sleep(1)
    result.steps.append(
        Step(
            id="step_2",
            title="Step 2",
            status="loading",
            content="",
        ),
    )
    yield f"data: {json.dumps(result.model_dump())}\n\n"
    for i in range(1000):

        result.steps[-1].content += f"text_{i}"
        result.steps[-1].status = "loading"
        yield f"data: {json.dumps(result.model_dump())}\n\n"
        # await asyncio.sleep(0.1)
    result.steps[-1].status = "success"
    yield f"data: {json.dumps(result.model_dump())}\n\n"
    await asyncio.sleep(1)

    result.steps.append(
        Step(
            id="step_3",
            title="Step 3",
            status="loading",
            content="",
        ),
    )
    yield f"data: {json.dumps(result.model_dump())}\n\n"
    for i in range(100):
        result.id = f"id_{i}"
        result.steps[-1].content += f"text_{i} "
        result.steps[-1].status = "loading"
        yield f"data: {json.dumps(result.model_dump())}\n\n"
        # await asyncio.sleep(0.1)
    result.steps[-1].status = "error"
    yield f"data: {json.dumps(result.model_dump())}\n\n"
    await asyncio.sleep(1)

    for i in range(100):
        result.content += f"textcc_{i} "
        yield f"data: {json.dumps(result.model_dump())}\n\n"
        await asyncio.sleep(0.1)


@app.post("/chat/stream")
async def register(request: ChatStreamRequest):
    query = request.query
    return StreamingResponse(
        agent_service.generate(query), status_code=200, media_type="text/event-stream"
    )


@app.post("/file/upload")
async def upload_file(file: UploadFile = File(...)):
    resp = await lightrag_service.upload(file)

    return JSONResponse(status_code=200, content={"track_id": resp.track_id})


@app.get("/file/status/{track_id}")
async def upload_file_status(track_id: str):
    status = await lightrag_service.get_status(track_id)

    return JSONResponse(status_code=200, content={"status": status})


@app.get("/file/list")
async def document_list():
    resp = await lightrag_service.get_document_list()

    return JSONResponse(status_code=200, content=resp.model_dump())


@app.get("/graph/node/list")
async def graph_node_list():
    resp = await lightrag_service.graph_node_list()

    return JSONResponse(status_code=200, content=resp[:10])


@app.get("/graph/popular")
async def graph_popular():
    resp = await lightrag_service.get_popular_subgraphs()

    return JSONResponse(status_code=200, content=resp)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8017)
