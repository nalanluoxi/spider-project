import json
from postgrest.exceptions import APIError
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from storage.database.supabase_client import get_supabase_client
from graphs.state import FormatContentInput, FormatContentOutput

def format_content_node(state: FormatContentInput, config: RunnableConfig, runtime: Runtime[Context]) -> FormatContentOutput:
    """
    title: 数据格式化存储
    desc: 将清洗后的内容格式化为适合大模型微调的格式，并保存到数据库
    integrations: supabase
    """
    ctx = runtime.context

    # 获取输入
    url = state.url
    title = state.title
    cleaned_content = state.cleaned_content
    original_content = state.original_content
    links = state.links

    try:
        # 获取Supabase客户端
        client = get_supabase_client()

        # 格式化内容为大模型微调格式
        formatted_content = format_for_finetuning(title, cleaned_content, url)

        # 保存到数据库
        content_record = {
            'url': url,
            'title': title,
            'content': original_content,
            'cleaned_content': cleaned_content,
            'formatted_content': formatted_content,
            'status': 'completed'
        }

        try:
            response = client.table('web_content').insert(content_record).execute()
            # 安全地提取content_id
            content_id = 0
            if response.data:
                first_record = response.data[0]
                if isinstance(first_record, dict):
                    content_id = first_record.get('id', 0)
        except APIError as e:
            raise Exception(f"保存内容到数据库失败: {e.message}")

        # 如果有链接，也保存链接到数据库
        if links and isinstance(links, list) and len(links) > 0:
            link_records = []
            for link in links:
                if isinstance(link, dict):
                    link_records.append({
                        'url': link.get('url', ''),
                        'source_url': url,
                        'link_text': str(link.get('text', '')),
                        'title': str(link.get('title', ''))
                    })

            try:
                client.table('web_links').insert(link_records).execute()
            except APIError as e:
                # 链接保存失败不影响主流程，记录日志即可
                print(f"保存链接到数据库失败: {e.message}")

        return FormatContentOutput(
            formatted_content=formatted_content,
            content_id=content_id
        )

    except APIError as e:
        raise Exception(f"数据库操作失败: {e.message}")
    except Exception as e:
        raise Exception(f"格式化并保存内容时出错: {str(e)}")

def format_for_finetuning(title: str, content: str, url: str) -> str:
    """
    将内容格式化为适合大模型微调的格式

    格式示例：
    {
      "instruction": "请总结以下网页内容",
      "input": "标题: xxx\nURL: xxx\n\n内容: xxx",
      "output": ""
    }
    """
    data = {
        "instruction": "请阅读并理解以下网页内容，回答相关问题",
        "input": f"标题: {title}\n来源: {url}\n\n正文内容:\n{content}",
        "output": ""
    }

    return json.dumps(data, ensure_ascii=False, indent=2)
