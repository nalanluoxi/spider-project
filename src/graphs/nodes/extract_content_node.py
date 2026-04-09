from bs4 import BeautifulSoup
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import ExtractContentInput, ExtractContentOutput

def extract_content_node(state: ExtractContentInput, config: RunnableConfig, runtime: Runtime[Context]) -> ExtractContentOutput:
    """
    title: 正文抽取
    desc: 从HTML中提取正文内容
    integrations: beautifulsoup4
    """
    ctx = runtime.context

    # 获取输入
    html_content = state.html_content

    try:
        # 解析HTML
        soup = BeautifulSoup(html_content, 'lxml')

        # 移除不需要的标签
        for tag in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'iframe', 'noscript']):
            tag.decompose()

        # 提取主要内容（尝试多种策略）
        main_content = None

        # 策略1: 查找main标签
        main_tag = soup.find('main')
        if main_tag:
            main_content = main_tag

        # 策略2: 查找article标签
        if not main_content:
            article_tag = soup.find('article')
            if article_tag:
                main_content = article_tag

        # 策略3: 查找常见内容区域的div
        if not main_content:
            for class_name in ['content', 'article', 'post', 'main-content', 'entry-content']:
                main_content = soup.find('div', class_=class_name)
                if main_content:
                    break

        # 如果都没找到，使用body
        if not main_content:
            main_content = soup.find('body')

        # 提取原始文本
        if main_content:
            original_text = main_content.get_text(separator='\n', strip=False)
        else:
            original_text = ""

        return ExtractContentOutput(
            original_content=original_text
        )

    except Exception as e:
        raise Exception(f"抽取正文内容时出错: {str(e)}")
