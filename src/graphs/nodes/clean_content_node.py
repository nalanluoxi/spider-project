import re
import emoji
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import CleanContentInput, CleanContentOutput

def clean_content_node(state: CleanContentInput, config: RunnableConfig, runtime: Runtime[Context]) -> CleanContentOutput:
    """
    title: 数据清洗
    desc: 清洗正文内容，去除无效换行、符号、表情包等
    integrations: emoji
    """
    ctx = runtime.context

    # 获取输入
    original_content = state.original_content

    try:
        # 执行数据清洗
        cleaned_content = clean_text(original_content)

        return CleanContentOutput(
            cleaned_content=cleaned_content
        )

    except Exception as e:
        raise Exception(f"清洗数据时出错: {str(e)}")


def clean_text(text: str) -> str:
    """
    清洗和格式化文本内容

    清洗项：
    1. 移除表情包
    2. 移除无效符号
    3. 移除多余空行
    4. 清理HTML实体
    5. 标准化空白字符
    """
    if not text:
        return ""

    # 1. 移除表情包（使用emoji库）
    text = emoji.replace_emoji(text, replace='')

    # 2. 移除无效符号（保留中文、英文、数字、常用标点）
    # 使用更简单的方法：先移除明显的无效字符
    # 移除所有控制字符（除了换行符）
    text = ''.join(char for char in text if char >= ' ' or char == '\n')

    # 移除一些特殊的无效符号（根据需要可以扩展这个列表）
    invalid_chars = ['\xa0', '\x0b', '\x0c', '\r', '\x85', '\u2028', '\u2029']
    for char in invalid_chars:
        text = text.replace(char, '')

    # 3. 清理HTML实体
    html_entities = {
        '&nbsp;': ' ',
        '&lt;': '<',
        '&gt;': '>',
        '&amp;': '&',
        '&quot;': '"',
        '&apos;': "'",
        '&copy;': '',
        '&reg;': '',
        '&trade;': '',
    }

    for entity, replacement in html_entities.items():
        text = text.replace(entity, replacement)

    # 4. 移除多余空行（3个及以上连续换行替换为2个）
    text = re.sub(r'\n{3,}', '\n\n', text)

    # 5. 移除行首行尾空格
    lines = []
    for line in text.split('\n'):
        stripped = line.strip()
        if stripped:  # 保留非空行
            lines.append(stripped)

    # 6. 重新组合，用单个换行符连接
    cleaned_text = '\n'.join(lines)

    # 7. 移除多余的空格（多个空格替换为单个）
    cleaned_text = re.sub(r' {2,}', ' ', cleaned_text)

    # 8. 移除制表符等特殊空白字符
    cleaned_text = cleaned_text.replace('\t', ' ')
    cleaned_text = cleaned_text.replace('\r', '')

    return cleaned_text.strip()
