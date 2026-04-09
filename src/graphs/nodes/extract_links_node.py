import re
from typing import List, Dict
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import ExtractLinksInput, ExtractLinksOutput

def extract_links_node(state: ExtractLinksInput, config: RunnableConfig, runtime: Runtime[Context]) -> ExtractLinksOutput:
    """
    title: 链接提取
    desc: 从HTML内容中提取所有链接，过滤并格式化
    integrations: beautifulsoup4
    """
    ctx = runtime.context

    # 获取输入
    html_content = state.html_content
    url = state.url

    try:
        # 解析HTML
        soup = BeautifulSoup(html_content, 'lxml')
        links_data: List[Dict] = []

        # 查找所有链接
        for link in soup.find_all('a', href=True):
            href = str(link['href']).strip()
            if not href or href.startswith(('javascript:', 'mailto:', 'tel:', '#')):
                continue

            # 解析链接文本
            link_text = link.get_text().strip() if link.get_text() else ""

            # 解析链接标题
            link_title = str(link.get('title', '')).strip() if link.get('title') else ""

            # 转换为绝对URL
            absolute_url = urljoin(url, href)

            # 验证URL格式
            parsed = urlparse(absolute_url)
            if not parsed.scheme or not parsed.netloc:
                continue

            links_data.append({
                'url': absolute_url,
                'text': link_text,
                'title': link_title
            })

        return ExtractLinksOutput(
            links=links_data,
            links_count=len(links_data)
        )

    except Exception as e:
        raise Exception(f"提取链接时出错: {str(e)}")
