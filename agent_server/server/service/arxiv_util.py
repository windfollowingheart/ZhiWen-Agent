import aiohttp
import asyncio

import xml.etree.ElementTree as ET
from datetime import datetime
from model.model import SearchArxivResponseItem
from typing import List


class ArxivAPI:
    BASE_URL = "http://export.arxiv.org/api/query"

    def __init__(self):
        self.ns = {"atom": "http://www.w3.org/2005/Atom"}

    async def search(
        self, query, start=10, max_results=100
    ) -> List[SearchArxivResponseItem]:
        """
        向arXiv API发送搜索请求

        参数:
            query (str): 搜索查询字符串，例如 "all:electron"
            start (int): 开始索引，用于分页
            max_results (int): 最大返回结果数
        """
        params = {
            "search_query": query,
            "start": start,
            "max_results": max_results,
            "sortBy": "lastUpdatedDate",
            "sortOrder": "descending",
        }
        print(f"搜索arXiv, query: {query}, start: {start}, max_results: {max_results}")

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.BASE_URL, params=params) as response:
                    response.raise_for_status()  # 检查请求是否成功
                    xml_data = await response.text()
                    return self.parse_response(xml_data)
        except aiohttp.ClientError as e:
            print(f"API请求错误: {e}")
            return []

    def parse_response(self, xml_data) -> List[SearchArxivResponseItem]:
        """解析API返回的XML数据"""
        root = ET.fromstring(xml_data)
        entries = root.findall("atom:entry", self.ns)

        results: List[SearchArxivResponseItem] = []
        for entry in entries:
            result = SearchArxivResponseItem(
                id="",
                title="",
                summary="",
                published=datetime.now(),
                updated=datetime.now(),
                authors=[],
                links=[],
                doi="",
            )
            result.id = entry.find("atom:id", self.ns).text
            result.title = (
                entry.find("atom:title", self.ns).text.strip().replace("\n", " ")
            )
            result.summary = (
                entry.find("atom:summary", self.ns).text.strip().replace("\n", " ")
            )
            result.published = self._parse_date(
                entry.find("atom:published", self.ns).text
            )
            result.updated = self._parse_date(entry.find("atom:updated", self.ns).text)
            result.authors = [
                author.find("atom:name", self.ns).text
                for author in entry.findall("atom:author", self.ns)
            ]
            result.links = [
                link.attrib["href"] for link in entry.findall("atom:link", self.ns)
            ]
            result.doi = self._extract_doi(entry)
            results.append(result)

        return results

    def _parse_date(self, date_str):
        """将ISO格式的日期字符串转换为datetime对象"""
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))

    def _extract_doi(self, entry: ET.Element):
        """从条目中提取DOI信息"""
        for link in entry.findall("atom:link", self.ns):
            if link.attrib.get("title") == "doi":
                return link.attrib["href"].split("/")[-1]
        return None


async def main():
    api = ArxivAPI()

    # 搜索包含"electron"的论文
    papers = await api.search(query="all:electron", max_results=5)

    # 打印搜索结果
    for i, paper in enumerate(papers, 1):
        print(f"论文 #{i}:")
        print(f"  标题: {paper.title}")
        print(f"  作者: {', '.join(paper.authors)}")
        print(f"  发表日期: {paper.published.strftime('%Y-%m-%d')}")
        print(f"  链接: {paper.id}")
        if paper.doi:
            print(f"  DOI: {paper.doi}")
        print(f"  摘要: {paper.summary[:100]}...")  # 显示摘要前100个字符
        print("-" * 50)


# 使用示例
if __name__ == "__main__":
    asyncio.run(main())
