from typing import List, Dict, Optional
from pydantic import BaseModel, Field

class GraphInput(BaseModel):
    """工作流输入"""
    url: str = Field(..., description="要抓取的网页URL")
    max_depth: int = Field(default=1, description="最大抓取深度，默认为1")
    follow_links: bool = Field(default=False, description="是否跟踪链接进行递归抓取，默认为False")

class GraphOutput(BaseModel):
    """工作流输出"""
    total_links: int = Field(..., description="提取的链接总数")
    total_content: int = Field(..., description="处理的网页内容总数")
    status: str = Field(..., description="执行状态：success/failed")
    message: str = Field(default="", description="执行结果消息")

class GlobalState(BaseModel):
    """全局状态定义"""
    url: str = Field(..., description="当前处理的URL")
    html_content: str = Field(default="", description="抓取的HTML内容")
    title: str = Field(default="", description="网页标题")
    links: List[Dict] = Field(default=[], description="提取的链接列表")
    links_count: int = Field(default=0, description="链接数量")
    cleaned_content: str = Field(default="", description="清洗后的内容")
    original_content: str = Field(default="", description="原始内容")
    formatted_content: str = Field(default="", description="格式化后的内容")
    content_id: int = Field(default=0, description="保存到数据库的内容ID")
    content_data: Dict = Field(default={}, description="处理后的内容数据")
    total_links_count: int = Field(default=0, description="链接总数")
    total_content_count: int = Field(default=0, description="内容总数")
    # 用于最终输出的字段
    total_links: int = Field(default=0, description="提取的链接总数")
    total_content: int = Field(default=0, description="处理的网页内容总数")
    status: str = Field(default="pending", description="执行状态")
    message: str = Field(default="", description="执行结果消息")

# ========== 网页抓取节点 ==========
class WebCrawlInput(BaseModel):
    """网页抓取节点输入"""
    url: str = Field(..., description="要抓取的网页URL")

class WebCrawlOutput(BaseModel):
    """网页抓取节点输出"""
    html_content: str = Field(..., description="抓取到的HTML内容")
    title: str = Field(default="", description="网页标题")
    url: str = Field(..., description="实际访问的URL")

# ========== 链接提取节点 ==========
class ExtractLinksInput(BaseModel):
    """链接提取节点输入"""
    html_content: str = Field(..., description="HTML内容")
    url: str = Field(..., description="来源URL")

class ExtractLinksOutput(BaseModel):
    """链接提取节点输出"""
    links: List[Dict] = Field(..., description="提取的链接列表，每个链接包含url、text、title等信息")
    links_count: int = Field(..., description="提取的链接数量")

# ========== 正文抽取节点 ==========
class ExtractContentInput(BaseModel):
    """正文抽取节点输入"""
    html_content: str = Field(..., description="HTML内容")
    url: str = Field(..., description="页面URL")
    title: str = Field(default="", description="页面标题")

class ExtractContentOutput(BaseModel):
    """正文抽取节点输出"""
    original_content: str = Field(..., description="提取的原始正文内容")

# ========== 数据清洗节点 ==========
class CleanContentInput(BaseModel):
    """数据清洗节点输入"""
    original_content: str = Field(..., description="原始正文内容")

class CleanContentOutput(BaseModel):
    """数据清洗节点输出"""
    cleaned_content: str = Field(..., description="清洗后的正文内容")

# ========== 数据格式化存储节点 ==========
class FormatContentInput(BaseModel):
    """数据格式化节点输入"""
    url: str = Field(..., description="页面URL")
    title: str = Field(default="", description="页面标题")
    cleaned_content: str = Field(..., description="清洗后的内容")
    original_content: str = Field(..., description="原始内容")
    links: List[Dict] = Field(default=[], description="该页面的链接列表（可选）")

class FormatContentOutput(BaseModel):
    """数据格式化节点输出"""
    formatted_content: str = Field(..., description="格式化后的内容，适用于大模型微调")
    content_id: int = Field(default=0, description="保存到数据库的内容ID")

# ========== 汇总输出节点 ==========
class AggregateOutputInput(BaseModel):
    """汇总输出节点输入"""
    url: str = Field(..., description="当前处理的URL")
    html_content: str = Field(default="", description="抓取的HTML内容")
    title: str = Field(default="", description="网页标题")
    links: List[Dict] = Field(default=[], description="提取的链接列表")
    links_count: int = Field(default=0, description="链接数量")
    cleaned_content: str = Field(default="", description="清洗后的内容")
    original_content: str = Field(default="", description="原始内容")
    formatted_content: str = Field(default="", description="格式化后的内容")
    content_id: int = Field(default=0, description="保存到数据库的内容ID")

class AggregateOutputOutput(BaseModel):
    """汇总输出节点输出"""
    url: str = Field(..., description="当前处理的URL")
    total_links: int = Field(..., description="提取的链接总数")
    total_content: int = Field(..., description="处理的网页内容总数")
    status: str = Field(..., description="执行状态：success/failed")
    message: str = Field(default="", description="执行结果消息")
