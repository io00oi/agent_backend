# AI Agent 数据库查询系统

这是一个基于AI的智能数据库查询系统，能够理解用户的自然语言问题，自动查询数据库并给出分析结果。

## 功能特点

- 🤖 **智能理解**：使用大语言模型理解用户的自然语言查询
- 🔧 **自动工具调用**：Agent能够自动选择和使用合适的工具（OpenAI Function Calling）
- 📊 **数据分析**：自动生成SQL查询并分析数据
- 🚀 **FastAPI后端**：高性能的异步API接口
- 💾 **示例数据库**：内置销售数据示例，可立即测试
- ⚡ **轻量级**：不依赖LangChain，直接使用OpenAI原生API

## 系统架构

```
用户提问 → FastAPI → AI Agent → Function Calling → 工具执行 → 数据库查询 → 结果分析 → 返回答案
```

### 核心组件

1. **Agent核心** (`agent.py`)：基于OpenAI Function Calling的AI Agent，负责理解问题和协调工具
2. **工具集** (`tools.py`)：
   - `query_database`：执行SQL查询
   - `get_database_schema`：获取数据库结构
   - `get_current_date`：获取当前日期信息
3. **数据库** (`database.py`)：SQLAlchemy模型和示例数据
4. **API服务** (`main.py`)：FastAPI应用和REST API端点

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
# OpenAI API配置
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_BASE=https://api.openai.com/v1

# 数据库配置（可选，默认使用SQLite）
DATABASE_URL=sqlite:///./sales.db

# 应用配置（可选）
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=True
```

**重要**：您需要设置自己的OpenAI API Key才能使用系统。如果使用国内API服务，也可以修改`OPENAI_API_BASE`。

### 3. 使用启动脚本（推荐）

```bash
# Linux/Mac
chmod +x start.sh
./start.sh

# 或者手动启动
python database.py  # 初始化数据库
python main.py      # 启动服务
```

### 4. 访问系统

服务启动后，访问：
- API文档：http://localhost:8000/docs
- 根路径：http://localhost:8000

## API使用示例

### 查询接口

**POST** `/api/query`

请求示例：

```bash
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "本季度的销售业绩怎么样？"
  }'
```

响应示例：

```json
{
  "success": true,
  "answer": "本季度的销售业绩非常不错...",
  "question": "本季度的销售业绩怎么样？",
  "error": null
}
```

### 使用Python测试

```python
# 运行测试脚本
python test_api.py

# 或者直接使用Agent（不通过API）
python example_usage.py
```

### 健康检查

**GET** `/api/health`

```bash
curl http://localhost:8000/api/health
```

### 获取示例问题

**GET** `/api/examples`

```bash
curl http://localhost:8000/api/examples
```

## 示例问题

系统可以回答各种关于销售数据的问题，例如：

- "本季度的销售业绩怎么样？"
- "最畅销的5个产品是什么？"
- "华东地区的销售情况如何？"
- "本月有多少新订单？"
- "哪个客户的购买金额最高？"
- "平板电脑的销量如何？"
- "本年度的总销售额是多少？"
- "订单的平均金额是多少？"
- "哪些产品的利润率最高？"
- "最近30天的销售趋势怎么样？"

## 数据库结构

### customers（客户表）
- `id`：主键
- `name`：客户姓名
- `email`：邮箱
- `phone`：电话
- `region`：地区

### products（产品表）
- `id`：主键
- `name`：产品名称
- `category`：产品类别
- `price`：售价
- `cost`：成本

### orders（订单表）
- `id`：主键
- `customer_id`：客户ID
- `order_date`：订单日期
- `status`：订单状态（completed/pending/cancelled）
- `total_amount`：订单总额

### order_items（订单项表）
- `id`：主键
- `order_id`：订单ID
- `product_id`：产品ID
- `quantity`：数量
- `unit_price`：单价
- `subtotal`：小计

## 工作原理

1. **接收问题**：用户通过API提交自然语言问题
2. **Agent处理**：AI Agent（使用OpenAI的GPT模型）分析问题
3. **Function Calling**：模型决定需要调用哪些工具（函数）
4. **工具执行**：系统执行相应的工具函数：
   - 获取当前日期（用于计算时间范围）
   - 查看数据库结构（理解数据组织）
   - 执行SQL查询（获取数据）
5. **迭代处理**：Agent可能多次调用工具，直到获取足够信息
6. **生成回答**：用中文生成清晰、专业的回答

## 技术亮点

### 为什么不使用LangChain？

1. **更轻量级**：减少依赖，安装更快
2. **更可控**：直接使用OpenAI API，逻辑更清晰
3. **更高效**：减少中间层，性能更好
4. **更易维护**：代码更简洁，易于理解和修改

### OpenAI Function Calling

系统使用OpenAI的原生Function Calling功能：
- 模型自动决定何时调用工具
- 自动生成工具参数
- 支持多轮工具调用
- 结果自然融合到对话中

## 自定义和扩展

### 添加新工具

在 `tools.py` 中添加新的工具方法：

```python
@staticmethod
def my_custom_tool(param: str) -> str:
    """自定义工具功能"""
    # 实现逻辑
    return json.dumps({"result": "success"}, ensure_ascii=False)
```

然后在 `get_tools_schema()` 中注册：

```python
{
    "type": "function",
    "function": {
        "name": "my_custom_tool",
        "description": "工具描述",
        "parameters": {
            "type": "object",
            "properties": {
                "param": {
                    "type": "string",
                    "description": "参数描述"
                }
            },
            "required": ["param"]
        }
    }
}
```

别忘了在 `TOOL_FUNCTIONS` 中添加映射：

```python
TOOL_FUNCTIONS = {
    "query_database": DatabaseTool.query_database,
    "get_database_schema": DatabaseTool.get_database_schema,
    "get_current_date": DatabaseTool.get_current_date,
    "my_custom_tool": DatabaseTool.my_custom_tool  # 新工具
}
```

### 使用其他数据库

修改 `.env` 文件中的 `DATABASE_URL`：

```bash
# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost/dbname

# MySQL
DATABASE_URL=mysql+pymysql://user:password@localhost/dbname
```

### 切换LLM模型

在 `.env` 文件中修改：

```bash
OPENAI_MODEL=gpt-4  # 使用GPT-4
OPENAI_MODEL=gpt-4-turbo  # 使用GPT-4 Turbo
```

## 项目结构

```
agent_fs/
├── agent.py              # Agent核心逻辑
├── tools.py              # 工具定义和执行
├── database.py           # 数据库模型和初始化
├── config.py             # 配置管理
├── main.py               # FastAPI应用
├── requirements.txt      # Python依赖
├── .gitignore           # Git忽略文件
├── README.md            # 项目文档
├── start.sh             # 启动脚本
├── test_api.py          # API测试脚本
└── example_usage.py     # 使用示例
```

## 注意事项

- 系统只支持SELECT查询，不会修改数据库
- 需要有效的OpenAI API Key
- 示例数据库使用SQLite，生产环境建议使用PostgreSQL或MySQL
- Agent调用API会产生费用，请注意控制使用量
- 默认最大迭代次数为10次，可在代码中调整

## 技术栈

- **FastAPI**：现代化的Python Web框架
- **OpenAI API**：大语言模型和Function Calling
- **SQLAlchemy**：ORM和数据库工具
- **Pydantic**：数据验证
- **Uvicorn**：ASGI服务器

## 性能优化建议

1. **数据库索引**：为常查询字段添加索引
2. **连接池**：配置数据库连接池
3. **缓存**：对频繁查询的结果进行缓存
4. **异步**：使用异步数据库驱动（如asyncpg）
5. **限流**：添加API请求限流

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 更新日志

### v1.0.0
- 初始版本
- 基于OpenAI Function Calling
- 不依赖LangChain
- 支持销售数据查询分析
