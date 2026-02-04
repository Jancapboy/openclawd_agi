# OpenClawd AGI v2.0 + 智能投喂框架 + 大模型集成

## 系统架构：1+3+1 模式
- **1**: openclawd (记忆库) - 持久化记忆存储与检索
- **3**: AI思维链 + AI Agent + 工具链  
- **+1**: 智能投喂框架 - PDF/TXT书籍处理与知识提取
- **+大模型**: 集成多种大模型提供商 (OpenAI, Qwen, Claude)

## 功能特色

### 🧠 大模型集成
- 支持多种大模型提供商 (OpenAI GPT, 通义千问, Anthropic Claude)
- 自动降级到模拟模式（无需API密钥也可运行）
- 智能选择最佳可用模型
- 高质量文本生成和语义嵌入

### 📚 智能投喂框架
- 支持PDF和TXT格式书籍处理
- 自动提取概念、主题和关系
- 结合大模型进行深度分析
- 将知识整合到记忆库中

### 🧩 完整AGI架构
- 持久化记忆存储 (ChromaDB)
- 多层次推理 (思维链)
- 专业代理系统
- 协调工具链
- 交叉引用不同知识源

## 安装与配置

### 1. 创建虚拟环境
```bash
cd openclawd-agi-v2.0-project
python3 -m venv venv
source venv/bin/activate
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

> **注意**: 如果遇到网络超时，可以多次运行安装命令或使用国内镜像源

### 3. 配置大模型 (可选)
复制并编辑环境配置文件：
```bash
cp .env.example .env  # 如果存在.example文件
# 编辑 .env 文件添加你的API密钥
```

或者直接编辑 `.env` 文件：
```bash
# OpenAI 配置
OPENAI_API_KEY=your_openai_api_key_here
USE_OPENAI=1

# 通义千问配置 (推荐，国内访问友好)
QWEN_API_KEY=your_qwen_api_key_here  
USE_QWEN=1

# Anthropic Claude 配置
CLAUDE_API_KEY=your_claude_api_key_here
USE_CLAUE=1
```

## 启动系统

```bash
# 方法1: 使用启动脚本
./start.sh

# 方法2: 直接运行
source venv/bin/activate
python main.py
```

## 交互式命令

### 传统问答
直接输入问题，系统将使用完整的1+3+1+大模型架构进行处理：

```
> 请解释《理想国》中的正义观念
```

### 书籍处理
处理单个PDF或TXT文件：

```
books /path/to/your/book.pdf
books /path/to/your/book.txt
```

例如：
```
books ./sample_books/ideal_state.txt
```

### 目录处理
处理整个目录中的所有支持格式文件：

```
dir /path/to/your/books/directory
```

例如：
```
dir ./sample_books
```

## 大模型配置说明

### 无API密钥使用
系统可以在没有API密钥的情况下运行，使用模拟模式：
- 所有功能仍然可用
- 生成模拟响应而非真实AI输出
- 适合测试和开发

### 推荐配置
对于中国用户，推荐使用通义千问API：
1. 访问 [阿里云DashScope](https://dashscope.console.aliyun.com/) 注册账号
2. 获取API密钥
3. 在 `.env` 文件中设置 `QWEN_API_KEY` 和 `USE_QWEN=1`

### 支持的模型提供商
- **OpenAI**: GPT-3.5/4系列
- **通义千问**: Qwen-Max/Qwen-Plus (推荐，中文支持优秀)
- **Anthropic**: Claude 3系列

## 使用示例

### 1. 启动系统
```bash
./start.sh
```

### 2. 处理书籍
```
books ./sample_books/ideal_state.txt
```

### 3. 基于处理过的知识提问
```
> 《理想国》中关于正义的观点是什么？
> 比较《理想国》和《模型化思维》中的系统思考方法
```

### 4. 退出系统
```
quit
```

## 技术架构

### 大模型接口层
- `large_models_interface.py`: 统一的大模型接口
- 支持多提供商、自动降级、错误处理
- 智能选择最佳可用模型

### 增强的记忆库
- 集成大模型嵌入生成
- 更准确的语义搜索
- 改进的知识关联

### 增强的思维链引擎
- 使用大模型进行深度推理
- 更复杂的多步分析
- 更准确的结论合成

## 支持的文件格式
- `.pdf` - PDF文档 (支持PyPDF2, pdfplumber, PyMuPDF)
- `.txt` - 纯文本文件

## 开发与扩展

系统设计为模块化架构，易于扩展：
- 添加新的大模型提供商
- 扩展文件格式支持
- 自定义推理策略
- 增强记忆检索算法

## 注意事项
- 首次运行可能需要下载模型文件，可能耗时较长
- 大模型API调用会产生费用，请注意用量控制
- 系统会将处理过的知识永久存储在本地数据库中
- 处理大文件可能需要较长时间