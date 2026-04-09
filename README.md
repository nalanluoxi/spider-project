# 网页抓取与数据处理工作流

## 📍 项目位置

**当前工作区**：`/workspace/projects`

这是一个本地的Git仓库，包含完整的网页抓取、数据清洗、格式化存储工作流代码。

## 📥 如何访问代码

### 方式1：直接访问本地文件系统

```bash
# 进入项目目录
cd /workspace/projects

# 查看项目结构
ls -la

# 查看核心文件
cat AGENTS.md           # 项目文档和节点清单
cat requirements.txt    # 项目依赖
```

### 方式2：查看工作流代码

```bash
# 查看工作流编排
cat src/graphs/graph.py

# 查看节点实现
cat src/graphs/nodes/web_crawl_node.py        # 网页抓取
cat src/graphs/nodes/extract_content_node.py   # 正文提取
cat src/graphs/nodes/clean_content_node.py     # 数据清洗
cat src/graphs/nodes/extract_links_node.py     # 链接提取
cat src/graphs/nodes/format_content_node.py    # 格式化存储
cat src/graphs/nodes/aggregate_output_node.py  # 结果汇总
```

### 方式3：使用Git命令

```bash
# 查看Git状态
cd /workspace/projects
git status

# 查看提交历史
git log --oneline

# 查看最近的修改
git diff HEAD~1
```

## 📦 项目结构

```
/workspace/projects/
├── src/
│   ├── graphs/
│   │   ├── nodes/              # 工作流节点实现
│   │   │   ├── web_crawl_node.py
│   │   │   ├── extract_content_node.py
│   │   │   ├── clean_content_node.py
│   │   │   ├── extract_links_node.py
│   │   │   ├── format_content_node.py
│   │   │   └── aggregate_output_node.py
│   │   ├── graph.py            # 工作流编排
│   │   ├── state.py            # 状态定义
│   │   └── loop_graph.py       # 子图（循环）
│   ├── storage/
│   │   ├── database/           # 数据库相关
│   │   │   ├── supabase_client.py
│   │   │   └── shared/model.py
│   │   └── s3/                 # 对象存储
│   └── utils/                  # 工具函数
├── AGENTS.md                   # 项目文档
├── README.md                   # 本文件
├── requirements.txt            # 项目依赖
├── pyproject.toml              # 项目配置
└── scripts/                    # 脚本文件
```

## 🚀 如何运行

### 本地运行工作流

```bash
# 进入项目目录
cd /workspace/projects

# 运行整个工作流
bash scripts/local_run.sh -m flow

# 运行单个节点
bash scripts/local_run.sh -m node -n web_crawl_node
```

### 启动HTTP服务

```bash
# 启动HTTP服务（端口5000）
bash scripts/http_run.sh -m http -p 5000
```

## 📋 工作流节点说明

| 节点名 | 功能描述 | 文件位置 |
|-------|---------|---------|
| web_crawl | 网页抓取，支持自动编码检测 | `src/graphs/nodes/web_crawl_node.py` |
| extract_content | 正文提取，使用多种策略定位正文区域 | `src/graphs/nodes/extract_content_node.py` |
| clean_content | 数据清洗，移除表情包、无效符号、多余空行 | `src/graphs/nodes/clean_content_node.py` |
| extract_links | 链接提取，过滤无效链接 | `src/graphs/nodes/extract_links_node.py` |
| format_content | 格式化存储，保存到数据库 | `src/graphs/nodes/format_content_node.py` |
| aggregate_output | 结果汇总，输出统计信息 | `src/graphs/nodes/aggregate_output_node.py` |

## 🔧 环境要求

- Python 3.8+
- uv 包管理器（已安装）
- PostgreSQL 数据库（已配置）
- Supabase 客户端

## 📦 安装依赖

```bash
cd /workspace/projects

# 使用uv安装依赖
uv sync

# 或使用requirements.txt
uv pip install -r requirements.txt
```

## 🧪 测试工作流

```bash
# 测试工作流
cd /workspace/projects
python -m pytest tests/

# 或使用test_run工具
python -c "
from graphs.graph import main_graph
result = main_graph.invoke({'url': 'https://example.com'})
print(result)
"
```

## 📊 数据库结构

### web_content 表
存储处理后的网页内容：
- `id`: 主键
- `url`: 网页URL
- `title`: 网页标题
- `content`: 原始内容
- `cleaned_content`: 清洗后内容
- `formatted_content`: 格式化内容
- `created_at`: 创建时间

### web_links 表
存储提取的链接：
- `id`: 主键
- `url`: 链接URL
- `source_url`: 来源URL
- `link_text`: 链接文本
- `title`: 链接标题
- `created_at`: 创建时间

## 📝 开发说明

### 添加新节点

1. 在 `src/graphs/nodes/` 创建新节点文件
2. 在 `src/graphs/state.py` 定义输入输出状态
3. 在 `src/graphs/graph.py` 添加节点和边
4. 更新 `AGENTS.md` 文档

### 修改现有节点

1. 直接修改节点文件（如 `web_crawl_node.py`）
2. 更新相关状态定义（如需）
3. 测试修改后的功能
4. 提交代码（`git commit`）

## 🎯 核心特性

✅ **自动编码检测**：三层检测机制，完美解决中文乱码问题
✅ **数据清洗**：自动移除表情包、无效符号、多余空行
✅ **智能提取**：多种策略定位正文区域
✅ **并行处理**：链接提取和内容提取并行执行
✅ **格式化存储**：生成适合大模型微调的数据格式

## 📞 技术支持

查看详细文档：`cat AGENTS.md`

查看源码注释：所有节点文件都有详细注释
