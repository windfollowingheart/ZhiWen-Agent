from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from typing import AsyncGenerator
from langchain.messages import AIMessage, AIMessageChunk, AnyMessage, ToolMessage

from model.model import ChatStreamItemResponse, Step
from service.utils import generate_id
from service.tool import *


class AgentService:
    def __init__(self) -> None:
        self.model = init_chat_model(
            model="doubao-1-5-pro-32k-250115",
            model_provider="openai",
            base_url="https://ark.cn-beijing.volces.com/api/v3",
            api_key="2c36bf57-6311-4629-931f-c144d2052c27",
        )
        self.agent = create_agent(
            model=self.model,
            tools=[search_arxiv, get_weather],
        )

    def get_agent(self):
        return self.agent

    async def generate(self, query: str) -> AsyncGenerator[str, None]:
        result = ChatStreamItemResponse(
            id=generate_id(),
        )
        Step(
            id=generate_id(),
            step_type="reasoning",
            title="thinking",
            status="start",
            content="",
        )
        yield f"data: {json.dumps(result.model_dump())}\n\n"

        async for stream_mode, data in self.agent.astream(
            {"messages": [{"role": "user", "content": query}]},
            stream_mode=["messages", "updates", "custom"],
        ):

            if stream_mode == "custom":
                try:
                    tool_ = Tool.model_validate_json(data)
                except Exception as e:
                    print(e)
                    continue
                tool_type = tool_.tool_type
                tool_data = tool_.data
                if tool_type == "tool":
                    status = tool_data.status
                    content = tool_data.content

                    if status == "start":
                        if len(result.steps) > 0:
                            result.steps[-1].status = "success"
                            if result.steps[-1].content.strip() == "":
                                result.steps.pop()
                        result.steps.append(
                            Step(
                                id=generate_id(),
                                step_type="tool",
                                title=tool_data.name,
                                status=status,
                                content=content,
                            )
                        )
                    elif status == "loading":
                        result.steps[-1].status = status
                        result.steps[-1].content = content
                    elif status == "success":
                        result.steps[-1].status = status
                        result.steps[-1].content = content

            if stream_mode == "messages":
                token, metadata = data
                if isinstance(token, AIMessageChunk):
                    a = ""
                    if token.text:
                        a = token.text
                    if len(result.steps) == 0 or result.steps[-1].step_type == "tool":
                        result.steps.append(
                            Step(
                                id=generate_id(),
                                step_type="reasoning",
                                title="thinking",
                                status="start",
                                content=a,
                            )
                        )
                    else:
                        result.steps[-1].status = "loading"
                        result.steps[-1].content += a

            yield f"data: {json.dumps(result.model_dump())}\n\n"

        result.content = result.steps[-1].content
        result.steps.pop()
        # print(result.model_dump())
        yield f"data: {json.dumps(result.model_dump())}\n\n"
