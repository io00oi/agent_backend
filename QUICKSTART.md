# 快速开始指南

## 5分钟上手

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

依赖包很少，只需要：
- fastapi
- uvicorn
- pydantic
- sqlalchemy
- openai
- python-dotenv

### 2. 配置API Key

创建 `.env` 文件：

```bash
OPENAI_API_KEY=sk-your-api-key-here
```

就这么简单！其他配置都有默认值。

### 3. 初始化数据库

```bash
python database.py
```

会创建示例数据库，包含客户、产品、订单等数据。

### 4. 启动服务

```bash
python main.py
```

访问 http://localhost:8000/docs 查看API文档。

### 5. 测试查询

#### 方法1：使用API文档

打开 http://localhost:8000/docs，找到 `/api/query` 接口，点击 "Try it out"，输入：

```json
{
  "question": "本季度的销售业绩怎么样？"
}
```

#### 方法2：使用curl

```bash
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "本季度的销售业绩怎么样？"}'
```

#### 方法3：运行测试脚本

```bash
python test_api.py
```

#### 方法4：直接使用Agent（不通过API）

```bash
python example_usage.py
```

## 核心优势

### 为什么选择这个系统？

1. **不依赖LangChain**：更轻量、更快速、更易理解
2. **原生Function Calling**：直接使用OpenAI的Function Calling功能
3. **即开即用**：内置示例数据，无需额外配置
4. **生产就绪**：FastAPI + OpenAI，稳定可靠

### 系统如何工作？

```
用户：本季度的销售业绩怎么样？
  ↓
Agent：我需要知道当前日期
  ↓
调用：get_current_date()
  ↓
Agent：现在是2025年10月，本季度是Q4，开始日期是2025-10-01
  ↓
Agent：构造SQL查询季度销售数据
  ↓
调用：query_database("SELECT SUM(total_amount) FROM orders WHERE order_date >= '2025-10-01' AND status='completed'")
  ↓
Agent：根据查询结果分析并回答
  ↓
返回：本季度（2025年第4季度）的销售业绩为XXX元...
```

## 常见问题

### Q: 需要哪个OpenAI模型？

A: 默认使用 `gpt-3.5-turbo`，也支持 `gpt-4`。在 `.env` 中设置：
```bash
OPENAI_MODEL=gpt-4
```

### Q: 可以使用国内的API服务吗？

A: 可以！在 `.env` 中设置：
```bash
OPENAI_API_BASE=https://your-api-service.com/v1
```

### Q: 如何使用自己的数据库？

A: 修改 `database.py` 中的模型定义，或者在 `.env` 中配置其他数据库：
```bash
DATABASE_URL=postgresql://user:password@localhost/mydb
```

### Q: Agent会修改我的数据吗？

A: 不会！系统只允许SELECT查询，任何修改操作都会被拒绝。

### Q: 消耗多少token？

A: 单个简单查询通常消耗500-2000 tokens，复杂查询可能需要3000-5000 tokens。

## 进阶使用

### 添加自定义工具

编辑 `tools.py`，添加新的工具函数：

```python
@staticmethod
def calculate_profit(product_id: int) -> str:
    """计算产品利润"""
    # 你的逻辑
    return json.dumps({"profit": 1000}, ensure_ascii=False)
```

然后在 `get_tools_schema()` 中注册这个工具。

### 自定义提示词

编辑 `agent.py` 中的 `system_prompt`，调整Agent的行为。

### 扩展数据模型

编辑 `database.py`，添加新的表和关系。

## 部署建议

### 开发环境

```bash
python main.py
```

### 生产环境

```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

或使用Docker：

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 获取帮助

- 查看完整文档：`README.md`
- 查看示例代码：`example_usage.py`
- 测试API：`test_api.py`

开始构建你的AI Agent吧！🚀

