"""
API测试脚本
使用这个脚本来测试API是否正常工作
"""
import requests
import json


def test_api():
    """测试API端点"""
    base_url = "http://localhost:8000"
    
    print("=" * 60)
    print("AI Agent 数据库查询系统 - API测试")
    print("=" * 60)
    
    # 1. 测试根路径
    print("\n1. 测试根路径...")
    try:
        response = requests.get(f"{base_url}/")
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"错误: {str(e)}")
    
    # 2. 测试健康检查
    print("\n2. 测试健康检查...")
    try:
        response = requests.get(f"{base_url}/api/health")
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"错误: {str(e)}")
    
    # 3. 测试示例问题
    print("\n3. 获取示例问题...")
    try:
        response = requests.get(f"{base_url}/api/examples")
        print(f"状态码: {response.status_code}")
        examples = response.json()
        print("示例问题列表:")
        for i, example in enumerate(examples['examples'], 1):
            print(f"  {i}. {example}")
    except Exception as e:
        print(f"错误: {str(e)}")
    
    # 4. 测试查询
    print("\n4. 测试查询...")
    test_questions = [
        "本季度的销售业绩怎么样？",
        "最畅销的5个产品是什么？",
        "本年度的总销售额是多少？"
    ]
    
    for question in test_questions:
        print(f"\n问题: {question}")
        try:
            response = requests.post(
                f"{base_url}/api/query",
                json={"question": question},
                timeout=60
            )
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"成功: {result['success']}")
                print(f"回答: {result['answer']}")
            else:
                print(f"错误响应: {response.text}")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    test_api()

