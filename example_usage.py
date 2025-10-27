"""
使用示例 - 直接调用Agent（不通过API）
"""
import os
from agent import get_agent


def main():
    """示例：直接使用Agent"""
    
    print("=" * 60)
    print("AI Agent 数据库查询系统 - 使用示例")
    print("=" * 60)
    
    # 检查API key
    if not os.getenv("OPENAI_API_KEY"):
        print("\n⚠️  错误: 未设置 OPENAI_API_KEY 环境变量")
        print("请先设置环境变量或在.env文件中配置")
        return
    
    # 获取Agent实例
    print("\n初始化Agent...")
    try:
        agent = get_agent()
        print("✓ Agent初始化成功")
    except Exception as e:
        print(f"✗ Agent初始化失败: {str(e)}")
        return
    
    # 示例问题
    questions = [
        "本季度的销售业绩怎么样？",
        "最畅销的5个产品是什么？",
        "华东地区的销售情况如何？",
        "本年度的总销售额是多少？"
    ]
    
    # 测试查询
    for i, question in enumerate(questions, 1):
        print("\n" + "=" * 60)
        print(f"问题 {i}: {question}")
        print("-" * 60)
        
        try:
            result = agent.query(question)
            
            if result['success']:
                print(f"\n✓ 回答:\n{result['answer']}")
            else:
                print(f"\n✗ 错误: {result.get('error', '未知错误')}")
        
        except Exception as e:
            print(f"\n✗ 查询失败: {str(e)}")
        
        # 询问是否继续
        if i < len(questions):
            response = input("\n按Enter继续下一个问题，或输入'q'退出: ")
            if response.lower() == 'q':
                break
    
    print("\n" + "=" * 60)
    print("示例完成！")
    print("=" * 60)


if __name__ == "__main__":
    # 初始化数据库
    print("检查数据库...")
    from database import init_db
    init_db()
    
    # 运行示例
    main()

