#!/bin/bash

# AI Agent 数据库查询系统 - 启动脚本

echo "======================================"
echo "AI Agent 数据库查询系统"
echo "======================================"

# 检查.env文件
if [ ! -f .env ]; then
    echo "⚠️  警告: .env 文件不存在"
    echo "请创建 .env 文件并配置 OPENAI_API_KEY"
    echo ""
    echo "示例 .env 文件内容："
    echo "OPENAI_API_KEY=your_api_key_here"
    echo "OPENAI_API_BASE=https://api.openai.com/v1"
    echo ""
    read -p "是否继续启动？ (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖..."
pip install -r requirements.txt

# 初始化数据库
echo "💾 初始化数据库..."
python database.py

# 启动服务
echo ""
echo "🚀 启动服务..."
echo "访问 http://localhost:8000 查看API"
echo "访问 http://localhost:8000/docs 查看API文档"
echo ""
python main.py

