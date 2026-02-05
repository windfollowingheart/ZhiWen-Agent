import aiohttp
import asyncio

from datetime import datetime
from model.model import SearchArxivResponseItem
from typing import List
from fastapi import File, UploadFile
from pydantic import BaseModel


class LightRAGUploadFileRequest(BaseModel):
    file: UploadFile


class LightRAGUploadFileResponse(BaseModel):
    status: str
    message: str
    track_id: str


class LightRAGDocument(BaseModel):
    status: str
    file_name: str
    track_id: str


class LightRAGDocListResponse(BaseModel):
    documents: List[LightRAGDocument]


class Node(BaseModel):
    id: str


class Edge(BaseModel):
    id: str
    source: str
    target: str


class LightRAGService:
    BASE_URL = "http://127.0.0.1:9621"

    async def upload(self, file: UploadFile) -> LightRAGUploadFileResponse:

        try:
            file_content = await file.read()  # 读取二进制内容
            file_name = file.filename  # 原文件名
            file_type = file.content_type  # 原文件类型（如image/jpeg）
            await file.close()  # 读取后关闭文件流，释放资源

            files = {
                "file": (
                    file_name,
                    file_content,
                    file_type,
                )
            }
            # print(data)
            # return None
            form_data = aiohttp.FormData()
            # 封装文件：add_field(字段名, 二进制内容, 文件名, 内容类型)
            form_data.add_field(
                "file",  # 目标接口的表单文件字段名，和之前保持一致
                file_content,
                filename=file_name,
                content_type=file_type,
            )
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.BASE_URL}/documents/upload", data=form_data
                ) as response:
                    response.raise_for_status()  # 检查请求是否成功
                    resp = LightRAGUploadFileResponse.model_validate(
                        await response.json()
                    )
                    return resp
        except aiohttp.ClientError as e:
            print(f"API请求错误: {e}")
            return LightRAGUploadFileResponse(
                status="error", message=str(e), track_id=""
            )

    async def get_status(self, track_id: str) -> str:

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.BASE_URL}/documents/track_status/{track_id}"
                ) as response:
                    response.raise_for_status()  # 检查请求是否成功
                    status = (await response.json())["documents"][0]["status"]
                    return status
        except aiohttp.ClientError as e:
            print(f"API请求错误: {e}")
            return "error"

    async def get_document_list(self) -> LightRAGDocListResponse:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.BASE_URL}/documents") as response:
                    response.raise_for_status()  # 检查请求是否成功
                    resp = await response.json()
                    processing = []
                    processed = []
                    res = []
                    if "statuses" in resp and "processing" in resp["statuses"]:
                        processing = resp["statuses"]["processing"]
                    if "processed" in resp["statuses"]:
                        processed = resp["statuses"]["processed"]
                    for item in processing:
                        res.append(
                            LightRAGDocument(
                                status=item["status"],
                                file_name=item["file_path"],
                                track_id=item["track_id"],
                            )
                        )
                    for item in processed:
                        res.append(
                            LightRAGDocument(
                                status=item["status"],
                                file_name=item["file_path"],
                                track_id=item["track_id"],
                            )
                        )
                    return LightRAGDocListResponse(documents=res)
        except aiohttp.ClientError as e:
            print(f"API请求错误: {e}")
            return LightRAGDocListResponse(documents=[])

    async def graph_node_list(self) -> List[dict]:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.BASE_URL}/graph/label/list") as response:
                    response.raise_for_status()  # 检查请求是否成功
                    resp = await response.json()
                    res = [Node(id=label).model_dump() for label in resp]
                    return res
        except aiohttp.ClientError as e:
            print(f"API请求错误: {e}")
            return []

    async def graph_all(self) -> str:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.BASE_URL}/graph/all") as response:
                    response.raise_for_status()  # 检查请求是否成功
                    resp = await response.text()
                    return resp
        except aiohttp.ClientError as e:
            print(f"API请求错误: {e}")
            return ""

    async def graph_popular_nodes(self) -> List[str]:
        LIMIT = 10
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.BASE_URL}/graph/label/popular?limit={LIMIT}"
                ) as response:
                    response.raise_for_status()  # 检查请求是否成功
                    resp = await response.json()
                    return resp
        except aiohttp.ClientError as e:
            print(f"API请求错误: {e}")
            return ""

    async def graph_node_subgraph(self, node_id: str) -> List[dict]:
        MAX_DEPTH = 3
        MAX_NODES = 100
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.BASE_URL}/graphs?label={node_id}&max_depth={MAX_DEPTH}&max_nodes={MAX_NODES}"
                ) as response:
                    response.raise_for_status()  # 检查请求是否成功
                    resp = await response.json()
                    return resp
        except aiohttp.ClientError as e:
            print(f"API请求错误: {e}")
            return ""

    async def get_popular_subgraphs(self) -> dict:
        try:
            node_ids = await self.graph_popular_nodes()
            nodes = []
            edges = []
            for node_id in node_ids:
                subgraph = await self.graph_node_subgraph(node_id)
                nodes.extend(subgraph["nodes"])
                edges.extend(subgraph["edges"])

            nodes = [Node(id=node["id"]) for node in nodes]
            edges = [
                Edge(id=edge["id"], source=edge["source"], target=edge["target"])
                for edge in edges
            ]
            # 去重复
            nodes = remove_duplicate_nodes(nodes)
            edges = remove_duplicate_edges(edges)
            # 转换为字典
            nodes = [node.model_dump() for node in nodes]
            edges = [edge.model_dump() for edge in edges]
            res = {
                "nodes": nodes,
                "edges": edges,
            }
            return res

        except aiohttp.ClientError as e:
            print(f"API请求错误: {e}")
            return ""


def remove_duplicate_edges(edges: List[Edge]) -> List[Edge]:
    seen_edge_ids = set()
    # 初始化空列表，用于存储去重后的唯一Edge对象
    unique_edges = []

    # 遍历所有原始edge对象
    for edge in edges:
        # 取当前edge的唯一id（核心：按id去重，确保edge.id存在）
        current_edge_id = edge.id
        # 如果该id从未出现过，就保留这个edge对象
        if current_edge_id not in seen_edge_ids:
            seen_edge_ids.add(current_edge_id)  # 记录id，防止后续重复
            unique_edges.append(edge)  # 加入去重列表

    # 替换原有edges为去重后的列表
    return unique_edges


def remove_duplicate_nodes(nodes: List[Node]) -> List[Node]:
    seen_node_ids = set()
    # 初始化空列表，用于存储去重后的唯一Node对象
    unique_nodes = []

    # 遍历所有原始node对象
    for node in nodes:
        # 取当前node的唯一id（核心：按id去重，确保node.id存在）
        current_node_id = node.id
        # 如果该id从未出现过，就保留这个node对象
        if current_node_id not in seen_node_ids:
            seen_node_ids.add(current_node_id)  # 记录id，防止后续重复
            unique_nodes.append(node)  # 加入去重列表

    # 替换原有nodes为去重后的列表
    return unique_nodes
