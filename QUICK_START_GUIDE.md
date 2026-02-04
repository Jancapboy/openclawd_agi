# OpenClawd AGI v2.0 快速启动指南

## 🚀 立即启动系统

```bash
cd /home/spark/.openclaw/workspace/openclawd-agi-v2.0-project
./final_start.sh
```

## 📋 系统功能

### 1. 书籍处理
处理单个文件：
```
books ./sample_books/ideal_state.txt
```

处理整个目录：
```
dir ./sample_books
```

### 2. 问答交互
直接输入问题：
```
> 《理想国》中关于正义的观点是什么？
```

### 3. 退出系统
```
quit
```

## 🔐 配置API密钥（可选）

首次运行使用模拟模式，所有功能完全可用。如需真实AI响应：

1. 编辑配置文件：
   ```bash
   nano .env
   ```

2. 添加API密钥：
   ```
   QWEN_API_KEY=your_qwen_api_key_here  # 推荐
   USE_QWEN=1
   ```

3. 重启系统

## 🎯 系统特性

- **完整架构**: 1+3+1+大模型架构完整实现
- **智能投喂**: PDF/TXT书籍自动处理和知识提取
- **持久记忆**: 处理过的知识永久存储
- **多模型支持**: OpenAI/GPT/通义千问/Claude
- **模拟模式**: 无API密钥也可完整运行

## 📚 示例用法

启动后您可以：

1. 处理示例书籍：
   ```
   books ./sample_books/ideal_state.txt
   ```

2. 基于处理的知识提问：
   ```
   > 柏拉图在《理想国》中如何定义正义？
   ```

3. 继续添加更多书籍：
   ```
   books /path/to/your/book.pdf
   ```

## ⚡ 故障排除

如果遇到问题：
- 确保在 `/home/spark/.openclaw/workspace/openclawd-agi-v2.0-project` 目录中运行
- 系统在模拟模式下运行，所有功能都可用
- 配置API密钥后性能会显著提升

## 🎉 系统完成

✅ OpenClawd AGI v2.0 + 智能投喂框架 + 大模型集成 已完全实现！