from langchain.tools import tool, ToolRuntime
import time
import json
from model.model import *
from service.arxiv_util import ArxivAPI


@tool("web_search")  # Custom name
def search(query: str, runtime: ToolRuntime) -> str:
    """Search the web for information."""
    print(f"Search query: {query}")

    writer = runtime.stream_writer

    data = Tool(
        tool_type="tool",
        data=ToolData(status="start", name="get_weather", content=""),
    )
    writer(data.model_dump_json())

    text = f"Results for: {query}"
    result = []
    for i in text:
        data.data.content += i
        data.data.status = "loading"
        result.append(i)
        writer(data.model_dump_json())
        time.sleep(0.1)

    data.data.status = "success"
    # data.data.content = ""
    writer(data.model_dump_json())

    return "".join(result)


@tool
def get_weather(city: str, runtime: ToolRuntime) -> str:
    """Get weather for a given city."""
    print(f"Get weather for city: {city}")

    writer = runtime.stream_writer

    # Stream custom updates as the tool executes
    data = Tool(
        tool_type="tool",
        data=ToolData(status="start", name="get_weather", content=""),
    )
    writer(data.model_dump_json())

    text = f"It's always sunny in {city}!"
    result = []
    for i in text:
        data.data.content += i
        data.data.status = "loading"
        result.append(i)
        writer(data.model_dump_json())
        time.sleep(0.1)

    data.data.status = "success"
    # data.data.content = ""
    writer(data.model_dump_json())

    return "".join(result)


@tool("arxiv_search")
async def search_arxiv(req: SearchArxivRequest, runtime: ToolRuntime) -> str:
    """Search arXiv papers."""

    print(f"Search query: {req.query} num: {req.num}")

    writer = runtime.stream_writer

    data = Tool(
        tool_type="tool",
        data=ToolData(status="start", name="arxiv_search", content=""),
    )
    writer(data.model_dump_json())

    data.data.status = "loading"
    writer(data.model_dump_json())

    arxiv_api = ArxivAPI()
    results = await arxiv_api.search(req.query, 0, req.num)
    resp = SearchArxivResponse(items=results)

    data.data.status = "success"
    data.data.content = resp.model_dump_json()
    writer(data.model_dump_json())

    # return resp.model_dump_json()
    return f"检索到{len(results)}篇论文"
