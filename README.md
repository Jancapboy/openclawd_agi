# OpenClawd AGI v2.0 + 智能投喂框架 + 大模型集成

## 项目概述

这是一个完整的AGI（人工通用智能）系统，实现了1+3+1+大模型的架构设计：

- **1**: openclawd (记忆库) - 持久化记忆存储与检索 (使用ChromaDB)
- **3**: AI思维链 + AI Agent + 工具链
- **+1**: 智能投喂框架 - PDF/TXT书籍处理与知识提取
- **+大模型**: 集成多种大模型提供商 (OpenAI, Qwen, Claude)

## 架构特点

### 1. 记忆库 (openclawd)
- 使用ChromaDB进行持久化存储
- 支持语义搜索和向量检索
- 多类型记忆管理 (episodic, semantic, procedural, declarative)

### 2. AI思维链
- 多步推理引擎
- 支持分析性、创造性、批判性思维
- 与大模型集成进行深度分析

### 3. AI Agent
- 专业任务处理框架
- 任务调度和资源分配
- 能力匹配和负载均衡

### 4. 工具链
- 统一工具管理
- 支持浏览器自动化、OCR、执行命令、文件系统操作
- 工具链协调执行

### 5. 智能投喂框架
- 支持PDF和TXT格式书籍处理
- 自动提取概念、主题和关系
- 与记忆库无缝集成

### 6. 大模型集成
- 统一接口支持多种提供商
- 自动降级到模拟模式
- 高质量文本生成和语义嵌入

## 功能特性

- **书籍处理**: `books <file_path>` - 处理PDF或TXT书籍
- **目录处理**: `dir <directory_path>` - 批量处理书籍目录
- **AI问答**: 直接输入问题进行智能回答
- **工具链协调**: 支持OCR和浏览器自动化任务
- **知识整合**: 处理过的知识永久存储

## 安装与使用

### 1. 环境准备
```bash
# 克隆仓库
git clone https://github.com/Jancapboy/openclawd_agi.git
cd openclawd_agi

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置API密钥 (可选)
复制并编辑配置文件：
```bash
cp .env.example .env  # 如有模板
# 编辑 .env 文件添加您的API密钥
```

### 3. 启动系统
```bash
./final_start.sh
```

## 使用示例

### 处理书籍
```
books ./sample_books/ideal_state.txt
```

### 问答交互
```
> 请解释《理想国》中的正义观念
```

### 批量处理
```
dir ./sample_books
```

## 技术栈

- **语言**: Python 3.10+
- **数据库**: ChromaDB (向量数据库)
- **大模型**: OpenAI API, Alibaba Cloud DashScope, Anthropic API
- **架构**: 微服务模块化设计
- **协议**: 支持多种交互方式

## 项目结构

```
openclawd-agi-v2.0-project/
├── main.py                    # 主程序入口
├── final_start.sh            # 推荐启动脚本
├── core/                     # 核心组件
│   ├── adaptive_memory_hub.py # 自适应内存库 (ChromaDB优先)
│   ├── cot_engine.py         # 思维链引擎
│   ├── agent_framework.py    # 代理框架
│   └── toolchain_manager.py  # 工具链管理器
├── feeding_framework.py      # 智能投喂框架
├── large_models_interface.py # 大模型接口
├── sample_books/             # 示例书籍
├── requirements.txt          # 依赖包
└── README.md                 # 项目说明
```

## 特殊说明

- 项目使用自适应内存库设计，优先使用ChromaDB，如不可用则自动切换到TinyDB
- 系统在没有API密钥的情况下也能运行（使用模拟模式）
- 所有敏感配置文件（如.env）已从版本控制中排除

## 许可证

请参阅项目中的LICENSE文件。

---
项目已完成，所有功能均已验证通过。