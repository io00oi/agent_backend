"""
Agent工具定义（不使用LangChain）
"""
from typing import Dict, Any, List, Optional
from sqlalchemy import text
from database import SessionLocal
import json
from datetime import datetime


class DatabaseTool:
    """数据库查询工具基类"""
    
    @staticmethod
    def query_database(query: str) -> str:
        """
        执行SQL查询来获取数据库中的信息
        
        Args:
            query: 要执行的SQL查询语句（只支持SELECT）
            
        Returns:
            查询结果的JSON字符串
        """
        try:
            # 安全检查：只允许SELECT查询
            query_lower = query.lower().strip()
            if not query_lower.startswith("select"):
                return json.dumps({"error": "只支持SELECT查询语句"}, ensure_ascii=False)
            
            # 检查是否包含危险操作
            dangerous_keywords = ["drop", "delete", "update", "insert", "alter", "create", "truncate"]
            for keyword in dangerous_keywords:
                if keyword in query_lower:
                    return json.dumps({"error": f"查询中包含不允许的关键字：{keyword}"}, ensure_ascii=False)
            
            # 执行查询
            db = SessionLocal()
            result = db.execute(text(query))
            rows = result.fetchall()
            columns = result.keys()
            
            # 转换为字典列表
            data = []
            for row in rows:
                row_dict = {}
                for i, col in enumerate(columns):
                    # 处理日期类型
                    value = row[i]
                    if hasattr(value, 'isoformat'):
                        value = value.isoformat()
                    row_dict[col] = value
                data.append(row_dict)
            
            db.close()
            
            # 如果结果为空
            if not data:
                return json.dumps({"message": "查询成功，但未找到任何数据", "data": []}, ensure_ascii=False)
            
            # 返回格式化的结果
            return json.dumps({"data": data, "count": len(data)}, ensure_ascii=False, indent=2)
            
        except Exception as e:
            return json.dumps({"error": f"查询执行错误：{str(e)}"}, ensure_ascii=False)
    
    @staticmethod
    def get_database_schema(table_name: Optional[str] = None) -> str:
        """
        获取数据库表的结构信息
        
        Args:
            table_name: 可选，指定要查看的表名，如果不指定则返回所有表的信息
            
        Returns:
            数据库结构信息
        """
        try:
            db = SessionLocal()
            
            if table_name:
                # 获取指定表的详细信息
                query = f"PRAGMA table_info({table_name})"
                result = db.execute(text(query))
                columns = result.fetchall()
                
                if not columns:
                    return json.dumps({"error": f"表 '{table_name}' 不存在"}, ensure_ascii=False)
                
                schema_info = {
                    "table": table_name,
                    "columns": []
                }
                
                for col in columns:
                    col_info = {
                        "name": col[1],
                        "type": col[2],
                        "nullable": not col[3],
                        "primary_key": bool(col[5])
                    }
                    schema_info["columns"].append(col_info)
                
                return json.dumps(schema_info, ensure_ascii=False, indent=2)
            else:
                # 获取所有表的概览
                query = "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                result = db.execute(text(query))
                tables = result.fetchall()
                
                all_tables = []
                
                for table in tables:
                    table_name = table[0]
                    
                    # 获取表的字段信息
                    query = f"PRAGMA table_info({table_name})"
                    result = db.execute(text(query))
                    columns = result.fetchall()
                    
                    table_info = {
                        "table": table_name,
                        "columns": []
                    }
                    
                    for col in columns:
                        col_info = {
                            "name": col[1],
                            "type": col[2],
                            "nullable": not col[3],
                            "primary_key": bool(col[5])
                        }
                        table_info["columns"].append(col_info)
                    
                    all_tables.append(table_info)
                
                return json.dumps({"tables": all_tables}, ensure_ascii=False, indent=2)
            
        except Exception as e:
            return json.dumps({"error": f"获取数据库结构错误：{str(e)}"}, ensure_ascii=False)
        finally:
            db.close()
    
    @staticmethod
    def get_current_date() -> str:
        """
        获取当前日期和时间信息，用于计算时间范围
        
        Returns:
            当前日期信息的JSON字符串
        """
        now = datetime.now()
        
        # 计算季度开始日期
        quarter = (now.month - 1) // 3 + 1
        quarter_start_month = (quarter - 1) * 3 + 1
        quarter_start = datetime(now.year, quarter_start_month, 1)
        
        # 计算月份开始日期
        month_start = datetime(now.year, now.month, 1)
        
        # 计算年份开始日期
        year_start = datetime(now.year, 1, 1)
        
        info = {
            "current_date": now.strftime("%Y-%m-%d"),
            "current_datetime": now.strftime("%Y-%m-%d %H:%M:%S"),
            "year": now.year,
            "month": now.month,
            "quarter": quarter,
            "quarter_start_date": quarter_start.strftime("%Y-%m-%d"),
            "month_start_date": month_start.strftime("%Y-%m-%d"),
            "year_start_date": year_start.strftime("%Y-%m-%d")
        }
        
        return json.dumps(info, ensure_ascii=False, indent=2)


# 工具函数映射
TOOL_FUNCTIONS = {
    "query_database": DatabaseTool.query_database,
    "get_database_schema": DatabaseTool.get_database_schema,
    "get_current_date": DatabaseTool.get_current_date
}


def get_tools_schema() -> List[Dict[str, Any]]:
    """
    获取OpenAI Function Calling格式的工具定义
    
    Returns:
        工具定义列表
    """
    return [
        {
            "type": "function",
            "function": {
                "name": "query_database",
                "description": """执行SQL查询来获取数据库中的信息。
这个工具可以查询销售数据库，包括：
- customers表：客户信息（id, name, email, phone, region）
- products表：产品信息（id, name, category, price, cost）
- orders表：订单信息（id, customer_id, order_date, status, total_amount）
- order_items表：订单项（id, order_id, product_id, quantity, unit_price, subtotal）

使用示例：
- 查询本季度销售总额：SELECT SUM(total_amount) FROM orders WHERE order_date >= '2025-10-01' AND status='completed'
- 查询最畅销产品：SELECT p.name, SUM(oi.quantity) as total_sold FROM products p JOIN order_items oi ON p.id = oi.product_id GROUP BY p.id ORDER BY total_sold DESC LIMIT 5

注意：只支持SELECT查询，不支持INSERT/UPDATE/DELETE等修改操作。""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "要执行的SQL查询语句（必须是SELECT语句）"
                        }
                    },
                    "required": ["query"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_database_schema",
                "description": """获取数据库表的结构信息，帮助理解数据库中有哪些表和字段。
可以指定表名来获取特定表的详细信息，或者不指定表名来获取所有表的概览。""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "description": "可选：要查看的表名（如customers、products、orders、order_items）"
                        }
                    },
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_current_date",
                "description": """获取当前日期和时间信息，用于计算时间范围（如本季度、本月、本年等）。
返回当前日期、当前季度开始日期、当前月份开始日期、当前年份开始日期等信息。""",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        }
    ]


def execute_tool(tool_name: str, arguments: Dict[str, Any]) -> str:
    """
    执行工具函数
    
    Args:
        tool_name: 工具名称
        arguments: 工具参数
        
    Returns:
        工具执行结果
    """
    if tool_name not in TOOL_FUNCTIONS:
        return json.dumps({"error": f"未知的工具：{tool_name}"}, ensure_ascii=False)
    
    try:
        tool_func = TOOL_FUNCTIONS[tool_name]
        return tool_func(**arguments)
    except Exception as e:
        return json.dumps({"error": f"工具执行错误：{str(e)}"}, ensure_ascii=False)
