#!/bin/bash
# STL轨迹编辑器 - 启动脚本

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 项目根目录
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_ROOT"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo -e "${RED}❌ 虚拟环境不存在${NC}"
    echo -e "${YELLOW}请先创建虚拟环境:${NC}"
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

# 激活虚拟环境
echo -e "${GREEN}🔧 激活虚拟环境...${NC}"
source venv/bin/activate

# 检查参数
if [ -z "$1" ]; then
    echo -e "${YELLOW}用法:${NC} ./run.sh <stl文件路径>"
    echo ""
    echo -e "${GREEN}示例:${NC}"
    echo "  ./run.sh examples/sphere.stl"
    echo "  ./run.sh examples/cylinder.stl"
    echo "  ./run.sh examples/torus.stl"
    echo "  ./run.sh examples/plane.stl"
    echo ""
    echo -e "${GREEN}可用的示例文件:${NC}"
    ls -1 examples/*.stl 2>/dev/null | sed 's/^/  /'
    exit 1
fi

# 检查文件是否存在
if [ ! -f "$1" ]; then
    echo -e "${RED}❌ 文件不存在: $1${NC}"
    exit 1
fi

# 启动程序
echo -e "${GREEN}🚀 启动 STL 轨迹编辑器...${NC}"
echo -e "${GREEN}📁 加载文件: $1${NC}"
echo ""

python -m src.main "$1"
