# ============================================================================
# 网页抓取节点
# ============================================================================
# 功能：抓取指定URL的网页内容，提取HTML和标题
# 特点：支持自动编码检测，解决中文乱码问题
# ============================================================================

# 导入第三方库
import requests  # HTTP请求库，用于发送GET/POST请求
from bs4 import BeautifulSoup  # HTML解析库，用于解析和提取HTML内容
from typing import Optional  # 类型提示工具（可选）
from urllib3.exceptions import InsecureRequestWarning  # SSL警告异常
import warnings  # Python标准警告库
import chardet  # 编码检测库，用于自动识别网页编码

# 导入LangGraph和LangChain相关模块
from langchain_core.runnables import RunnableConfig  # 运行配置
from langgraph.runtime import Runtime  # 运行时
from coze_coding_utils.runtime_ctx.context import Context  # 上下文

# 导入自定义的状态定义
from graphs.state import WebCrawlInput, WebCrawlOutput  # 节点输入输出类型


def web_crawl_node(state: WebCrawlInput, config: RunnableConfig, runtime: Runtime[Context]) -> WebCrawlOutput:
    """
    网页抓取节点主函数

    参数:
        state: 节点输入状态，包含要抓取的URL
        config: 运行配置（LangChain框架自动传入）
        runtime: 运行时对象，包含上下文等信息

    返回:
        WebCrawlOutput: 包含HTML内容、标题、实际URL的输出对象
    """
    # ============================================================================
    # 1. 初始化设置
    # ============================================================================
    ctx = runtime.context  # 获取运行时上下文（用于日志记录等操作）

    # 禁用SSL证书验证警告（仅用于测试环境，生产环境应启用SSL验证）
    warnings.filterwarnings('ignore', category=InsecureRequestWarning)

    # 从输入状态中获取要抓取的URL
    url = state.url

    try:
        # ============================================================================
        # 2. 配置HTTP请求头
        # ============================================================================
        # 模拟真实浏览器访问，防止被网站识别为爬虫而被拦截
        headers = {
            # User-Agent：标识浏览器类型和版本
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            # Accept：声明客户端可以接收的内容类型
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            # Accept-Language：声明客户端支持的语言，优先中文
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        }

        # ============================================================================
        # 3. 发送HTTP GET请求
        # ============================================================================
        # 参数说明：
        #   - url: 目标网址
        #   - headers: 请求头
        #   - timeout=30: 超时时间30秒
        #   - verify=False: 跳过SSL证书验证（测试环境）
        response = requests.get(url, headers=headers, timeout=30, verify=False)

        # 检查HTTP状态码，如果是4xx（客户端错误）或5xx（服务器错误）则抛出异常
        response.raise_for_status()

        # ============================================================================
        # 4. 编码检测（核心逻辑）- 解决中文乱码的关键
        # ============================================================================
        # 说明：很多中文网站使用GBK、GB2312等编码，如果错误解码会出现乱码
        # 这里采用三层检测机制，确保编码识别正确

        # 【第一层检测】优先从响应头获取编码
        encoding = response.encoding

        # 如果响应头没有编码或者使用默认的ISO-8859-1编码（常导致中文乱码）
        if encoding is None or encoding.lower() == 'iso-8859-1':
            # 【第二层检测】尝试从Content-Type头中提取charset
            # 示例：Content-Type: text/html; charset=utf-8
            content_type = response.headers.get('content-type', '')
            if 'charset=' in content_type:
                # 提取charset值（如utf-8、gbk等）
                charset = content_type.split('charset=')[-1].split(';')[0].strip()
                encoding = charset
            else:
                # 【第三层检测】使用chardet库自动检测编码
                # chardet通过分析字节流特征来判断编码类型
                detected = chardet.detect(response.content)
                encoding = detected.get('encoding', 'utf-8')  # 如果检测失败，默认使用utf-8

        # 兜底处理：确保编码不为空
        if not encoding:
            encoding = 'utf-8'

        # ============================================================================
        # 5. 手动解码字节流
        # ============================================================================
        # 关键点：使用response.content（原始字节）而非response.text（已解码字符串）
        # 因为response.text可能使用了错误的编码，导致乱码
        # errors='ignore'：遇到无法解码的字节时忽略，避免程序崩溃
        html_content = response.content.decode(encoding, errors='ignore')

        # ============================================================================
        # 6. 解析HTML提取标题
        # ============================================================================
        # 使用BeautifulSoup解析HTML，lxml解析器速度快且容错性好
        soup = BeautifulSoup(html_content, 'lxml')

        # 查找<title>标签（网页标题）
        title_tag = soup.find('title')

        # 提取标题文本并去除首尾空格
        title = title_tag.get_text().strip() if title_tag else ""

        # ============================================================================
        # 7. 返回结果
        # ============================================================================
        # 返回包含HTML、标题、实际URL的输出对象
        return WebCrawlOutput(
            html_content=html_content,  # 完整的HTML源码（已正确解码）
            title=title,                 # 网页标题
            url=response.url            # 实际访问的URL（可能经过重定向）
        )

    # ============================================================================
    # 8. 异常处理
    # ============================================================================
    except requests.RequestException as e:
        # 捕获requests库相关的异常（如连接超时、DNS解析失败等）
        raise Exception(f"网页抓取失败: {str(e)}")

    except Exception as e:
        # 捕获其他所有异常（如解析错误、编码错误等）
        raise Exception(f"处理网页内容时出错: {str(e)}")
