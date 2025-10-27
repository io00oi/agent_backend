"""
AI Agent核心逻辑（不使用LangChain）
"""
from openai import OpenAI
from typing import Dict, Any, List
import logging
import json

from config import settings
from tools import get_tools_schema, execute_tool

logger = logging.getLogger(__name__)


class DatabaseQueryAgent:
    """数据库查询Agent"""
    
    def __init__(self):
        """初始化Agent"""
        # 检查API key
        if not settings.openai_api_key:
            raise ValueError(
                "未配置OpenAI API Key。请在.env文件中设置OPENAI_API_KEY，"
                "或在config.py中配置openai_api_key"
            )
        
        # 初始化OpenAI客户端
        self.client = OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_api_base
        )
        
        # 系统提示词
        self.system_prompt = """你是一个专业的数据分析助手，负责帮助用户查询和分析销售数据库中的信息。

你有以下能力：
1. 理解用户的自然语言问题
2. 使用工具查询数据库获取信息
3. 分析数据并给出清晰、准确的回答
4. 用中文与用户交流

数据库说明：
- customers表：存储客户信息（id, name, email, phone, region）
- products表：存储产品信息（id, name, category, price, cost）
- orders表：存储订单信息（id, customer_id, order_date, status, total_amount）
- order_items表：存储订单明细（id, order_id, product_id, quantity, unit_price, subtotal）

工作流程：
1. 首先，如果需要了解当前日期或时间范围，使用get_current_date工具
2. 如果不确定数据库结构，使用get_database_schema工具查看表结构
3. 根据用户问题，构造合适的SQL查询语句
4. 使用query_database工具执行查询
5. 分析查询结果，用清晰、专业的语言回答用户

注意事项：
- 只使用SELECT语句查询数据，不要修改数据库
- 确保SQL语句语法正确（SQLite语法）
- 对于复杂查询，可能需要使用JOIN、GROUP BY等SQL功能
- 如果查询结果为空，要明确告知用户
- 回答要简洁明了，突出关键数据和洞察
- 对于金额，使用适当的格式化（如千分位）

请始终用中文回答用户的问题。"""
        
        # 获取工具定义
        self.tools = get_tools_schema()
    
    def _run_conversation(self, messages: List[Dict[str, Any]], max_iterations: int = 10) -> Dict[str, Any]:
        """
        运行对话循环，处理工具调用
        
        Args:
            messages: 消息列表
            max_iterations: 最大迭代次数
            
        Returns:
            最终响应
        """
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            logger.info(f"迭代 {iteration}/{max_iterations}")
            
            try:
                # 调用OpenAI API
                response = self.client.chat.completions.create(
                    model=settings.openai_model,
                    messages=messages,
                    tools=self.tools,
                    tool_choice="auto",
                    temperature=0
                )
                
                response_message = response.choices[0].message
                
                # 检查是否需要调用工具
                if response_message.tool_calls:
                    # 添加助手的响应到消息列表
                    messages.append(response_message)
                    
                    # 处理每个工具调用
                    for tool_call in response_message.tool_calls:
                        function_name = tool_call.function.name
                        function_args = json.loads(tool_call.function.arguments)
                        
                        logger.info(f"调用工具: {function_name}")
                        logger.info(f"参数: {function_args}")
                        
                        # 执行工具
                        function_response = execute_tool(function_name, function_args)
                        logger.info(f"工具响应: {function_response[:200]}...")
                        
                        # 添加工具响应到消息列表
                        messages.append({
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": function_name,
                            "content": function_response
                        })
                    
                    # 继续下一轮对话
                    continue
                else:
                    # 没有工具调用，返回最终答案
                    return {
                        "success": True,
                        "answer": response_message.content,
                        "iterations": iteration
                    }
            
            except Exception as e:
                logger.error(f"对话执行错误：{str(e)}", exc_info=True)
                return {
                    "success": False,
                    "error": str(e),
                    "answer": f"抱歉，处理过程中出现错误：{str(e)}"
                }
        
        # 达到最大迭代次数
        return {
            "success": False,
            "error": "达到最大迭代次数",
            "answer": "抱歉，问题处理超时，请尝试简化您的问题。"
        }
    
    def query(self, question: str, chat_history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        处理用户查询
        
        Args:
            question: 用户的问题
            chat_history: 对话历史（可选）
        
        Returns:
            包含回答和中间步骤的字典
        """
        try:
            logger.info(f"收到查询：{question}")
            
            # 构建消息列表
            messages = [
                {"role": "system", "content": self.system_prompt}
            ]
            
            # 添加对话历史
            if chat_history:
                messages.extend(chat_history)
            
            # 添加当前问题
            messages.append({"role": "user", "content": question})
            
            # 运行对话
            result = self._run_conversation(messages)
            result["question"] = question
            
            logger.info(f"查询完成：{result.get('answer', '')[:100]}...")
            
            return result
            
        except Exception as e:
            logger.error(f"查询失败：{str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "answer": f"抱歉，处理您的问题时出现错误：{str(e)}",
                "question": question
            }
    
    async def aquery(self, question: str, chat_history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        异步处理用户查询（目前直接调用同步方法）
        
        Args:
            question: 用户的问题
            chat_history: 对话历史（可选）
        
        Returns:
            包含回答和中间步骤的字典
        """
        # 注意：OpenAI Python SDK 1.x 已经内部处理了异步
        # 如果需要真正的异步，可以使用 AsyncOpenAI
        return self.query(question, chat_history)


# 全局Agent实例
_agent_instance = None


def get_agent() -> DatabaseQueryAgent:
    """获取Agent实例（单例模式）"""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = DatabaseQueryAgent()
    return _agent_instance
