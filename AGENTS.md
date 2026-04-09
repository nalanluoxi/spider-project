## 项目概述
- **名称**: 网页抓取与数据处理工作流
- **功能**: 自动抓取网页内容，提取链接和正文，清洗格式化数据，并保存到数据库供大模型微调使用

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| web_crawl | `nodes/web_crawl_node.py` | task | 抓取指定URL的网页内容 | - | - |
| extract_links | `nodes/extract_links_node.py` | task | 从HTML中提取所有链接 | - | - |
| extract_content | `nodes/extract_content_node.py` | task | 从HTML中提取正文内容 | - | - |
| clean_content | `nodes/clean_content_node.py` | task | 清洗正文内容，去除无效换行、符号、表情包 | - | - |
| format_content | `nodes/format_content_node.py` | task | 格式化内容并保存到数据库 | - | - |
| aggregate_output | `nodes/aggregate_output_node.py` | task | 汇总执行结果，设置最终输出 | - | - |

**类型说明**: task(task节点) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

### 工作流结构
```
开始 → web_crawl → [extract_links, extract_content] → clean_content → format_content → aggregate_output → 结束
```

**说明**:
- web_crawl节点并行触发extract_links和extract_content两个节点
- extract_content节点输出后进入clean_content节点进行数据清洗
- clean_content节点清洗完成后进入format_content节点
- extract_links和format_content都完成后，进入aggregate_output节点
- aggregate_output节点汇总最终结果后结束

### 数据库表结构
| 表名 | 功能 | 主要字段 |
|-----|------|---------|
| web_links | 存储提取的链接 | id, url, source_url, link_text, title, created_at |
| web_content | 存储处理后的网页内容 | id, url, title, content, cleaned_content, formatted_content, status, created_at, updated_at |

### 技能使用
- 节点`web_crawl`使用技能requests、beautifulsoup4
- 节点`extract_links`使用技能beautifulsoup4
- 节点`extract_content`使用技能beautifulsoup4
- 节点`clean_content`使用技能emoji
- 节点`format_content`使用技能supabase（数据库存储）

### 工作流输入参数
| 参数名 | 类型 | 必填 | 描述 | 示例 |
|-------|------|------|------|------|
| url | string | 是 | 要抓取的网页URL | "https://example.com" |
| max_depth | int | 否 | 最大抓取深度，默认为1 | 1 |
| follow_links | bool | 否 | 是否跟踪链接进行递归抓取，默认为False | false |

### 工作流输出参数
| 参数名 | 类型 | 描述 | 示例 |
|-------|------|------|------|
| total_links | int | 提取的链接总数 | 1 |
| total_content | int | 处理的网页内容总数 | 1 |
| status | string | 执行状态（success/failed） | "success" |
| message | string | 执行结果消息 | "成功处理网页：https://example.com/，提取了1个链接" |

### 使用说明
1. 准备好要抓取的网页URL
2. 调用工作流，传入url参数
3. 工作流会自动抓取、提取、清洗、格式化并保存数据
4. 最终输出抓取统计信息
5. 数据会保存到web_links和web_content表中，可用于大模型微调

### 注意事项
- 当前版本仅支持单页抓取，暂未实现递归抓取功能
- 抓取时会跳过SSL证书验证（仅用于测试环境）
- 链接提取会过滤掉javascript、mailto、tel等无效链接
- 内容抽取会尝试多种策略定位正文区域
