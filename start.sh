#!/bin/bash
set -e

echo "======================================"
echo "  SQL 优化 Agent - 启动脚本"
echo "======================================"

# 检查 Python
if ! command -v python3 &>/dev/null; then
  echo "[错误] 未找到 python3，请先安装 Python 3.9+"
  exit 1
fi

# 检查 Ollama
if ! command -v ollama &>/dev/null; then
  echo "[警告] 未找到 ollama 命令，请确保 Ollama 已启动并运行在 localhost:11434"
else
  echo "[信息] 检查 Ollama 模型..."
  if ! ollama list 2>/dev/null | grep -q "deepseek-r1:1.5b"; then
    echo "[信息] 正在拉取 deepseek-r1:1.5b 模型（首次需要下载，请耐心等待）..."
    ollama pull deepseek-r1:1.5b
  else
    echo "[信息] deepseek-r1:1.5b 已就绪"
  fi
fi

# 进入后端目录
cd "$(dirname "$0")/backend"

# 创建虚拟环境
if [ ! -d "venv" ]; then
  echo "[信息] 创建 Python 虚拟环境..."
  python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "[信息] 安装 Python 依赖..."
pip install -r requirements.txt -q

echo ""
echo "======================================"
echo "  服务启动中..."
echo "  访问地址: http://localhost:8000"
echo "  Ctrl+C 停止服务"
echo "======================================"
echo ""

python app.py
