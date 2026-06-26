# Public Opinion Analysis Tool

多Agent舆情分析Pipeline — 基于 Claude API 的智能舆情分析系统。

## 功能

上传评论/帖子数据文件，系统通过5个AI Agent协作分析，输出结构化舆情报告：

- **整体情况**：数据量级、情感分布、核心结论
- **舆情观点一览**：主要观点、立场、热度排序
- **讨论详情**：深入分析各话题，引用代表性原文
- **趋势预判**：走势判断、风险提示、应对建议

## 架构

```
用户上传数据 + 填写分析背景
        ↓
  Pipeline Orchestrator（编排器）
        ↓
  Agent 1: 数据清洗 → Agent 2: 观点提取 → Agent 3: 情感分类 → Agent 4: 趋势预判 → Agent 5: 报告生成
        ↓
  输出舆情报告
```

## 技术栈

- **后端**: Python + FastAPI
- **AI引擎**: Claude API (Anthropic SDK)
- **数据处理**: Pandas
- **前端**: 原生 HTML/CSS/JS

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 设置API Key
export ANTHROPIC_API_KEY="your-api-key"

# 启动服务
python main.py
```

浏览器打开 `http://localhost:5001`

## 项目结构

```
├── main.py                    # FastAPI 入口
├── config.py                  # 配置
├── pipeline/
│   ├── orchestrator.py        # Pipeline编排器
│   └── agents/                # 5个分析Agent
├── services/
│   ├── llm_client.py          # Claude API封装
│   └── file_parser.py         # 文件解析
├── models/                    # 数据模型
└── static/                    # 前端页面
```

## 数据格式

支持 CSV / Excel 文件，建议包含以下字段：

| 字段 | 说明 |
|------|------|
| content | 评论/帖子内容（必须） |
| time | 发布时间 |
| source | 来源平台 |
| user | 用户名 |
