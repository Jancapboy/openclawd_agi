# OpenClawd AGI v2.0 + 智能投喂框架 使用指南

## 系统概述

这是一个增强版的AGI系统，实现了1+3+1架构：
- **1**: openclawd (记忆库) - 持久化记忆存储与检索
- **3**: AI思维链 + AI Agent + 工具链
- **+1**: 智能投喂框架 - PDF/TXT书籍处理与知识提取

## 安装依赖

```bash
pip install -r requirements.txt
```

## 启动系统

```bash
cd openclawd-agi-v2.0-project
python main.py
```

## 交互式命令

### 传统问答
直接输入问题，系统将使用完整的1+3+1架构进行处理：

```
> 请解释什么是正义？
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

## 功能详解

### 智能投喂框架
- **自动分割**: 将长文档分割为知识块
- **概念提取**: 自动识别文本中的关键概念
- **主题分析**: 提取主要讨论的主题
- **关系发现**: 识别概念之间的关系
- **记忆整合**: 将提取的知识存储到记忆库中

### 系统架构
- **记忆库**: 使用ChromaDB进行持久化存储
- **思维链**: 多步骤推理引擎
- **AI代理**: 专业化任务处理
- **工具链**: 协调工具执行
- **投喂框架**: 书籍知识注入

## 示例使用流程

1. 启动系统：
   ```bash
   python main.py
   ```

2. 处理书籍：
   ```
   books ./sample_books/ideal_state.txt
   ```

3. 基于处理过的知识提问：
   ```
   > 《理想国》中关于正义的观点是什么？
   ```

4. 退出系统：
   ```
   quit
   ```

## 支持的文件格式
- `.pdf` - PDF文档
- `.txt` - 纯文本文件

## 注意事项
- 确保PDF处理库已正确安装（PyPDF2, pdfplumber, 或 PyMuPDF）
- 大文件处理可能需要较长时间
- 处理后的知识将永久存储在记忆库中
- 系统会自动整合新知识到推理过程中

## 扩展功能
您可以向 `sample_books` 目录添加更多PDF或TXT文件，系统将能够：
- 理解和处理各种主题的书籍
- 将不同书籍的知识进行关联
- 在回答问题时引用处理过的知识
- 建立跨领域的知识网络