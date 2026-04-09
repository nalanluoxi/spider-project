from langgraph.graph import StateGraph, END
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    FormatContentInput
)
from graphs.nodes.web_crawl_node import web_crawl_node
from graphs.nodes.extract_links_node import extract_links_node
from graphs.nodes.extract_content_node import extract_content_node
from graphs.nodes.clean_content_node import clean_content_node
from graphs.nodes.format_content_node import format_content_node
from graphs.nodes.aggregate_output_node import aggregate_output_node

# 创建状态图，指定输入输出
builder = StateGraph(GlobalState, input_schema=GraphInput, output_schema=GraphOutput)

# 添加节点
builder.add_node("web_crawl", web_crawl_node)
builder.add_node("extract_links", extract_links_node)
builder.add_node("extract_content", extract_content_node)
builder.add_node("clean_content", clean_content_node)
builder.add_node("format_content", format_content_node)
builder.add_node("aggregate_output", aggregate_output_node)

# 设置入口点
builder.set_entry_point("web_crawl")

# 添加边
# 网页抓取后，并行执行链接提取和内容抽取
builder.add_edge("web_crawl", "extract_links")
builder.add_edge("web_crawl", "extract_content")

# 内容抽取后，清洗数据
builder.add_edge("extract_content", "clean_content")

# 数据清洗后，进行格式化和存储
builder.add_edge("clean_content", "format_content")

# 链接提取和格式化内容都完成后，汇总输出
builder.add_edge(["extract_links", "format_content"], "aggregate_output")

# 汇总输出后结束
builder.add_edge("aggregate_output", END)

# 编译图
main_graph = builder.compile()
