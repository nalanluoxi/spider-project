from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import AggregateOutputInput, AggregateOutputOutput

def aggregate_output_node(state: AggregateOutputInput, config: RunnableConfig, runtime: Runtime[Context]) -> AggregateOutputOutput:
    """
    title: 汇总输出
    desc: 汇总工作流执行结果，设置最终输出字段
    """
    ctx = runtime.context

    # 设置最终输出
    return AggregateOutputOutput(
        url=state.url,
        total_links=state.links_count,
        total_content=1 if state.content_id > 0 else 0,
        status="success",
        message=f"成功处理网页：{state.url}，提取了{state.links_count}个链接"
    )
