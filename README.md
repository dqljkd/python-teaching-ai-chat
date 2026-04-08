# Python Teaching AI Chat

一个可公开演示的 Python 编程教学 AI 对话应用。

## 功能

- 章节式 Python 学习路线
- 类似 ChatGPT 的多轮会话体验
- 代码草稿分析
- 流式输出
- 通过服务器代理保护 `OPENAI_API_KEY`

## 本地运行

```bash
export OPENAI_API_KEY="your_openai_api_key"
export OPENAI_MODEL="gpt-4o-mini"
python3 python_teaching_ai_server.py
```

浏览器打开：

```text
http://127.0.0.1:8000
```

## 部署到 Render

本仓库已经包含 [`render.yaml`](./render.yaml)，可以直接部署。

### 步骤

1. 登录 Render
2. 点击 `New +`
3. 选择 `Blueprint`
4. 连接 GitHub 仓库：`dqljkd/python-teaching-ai-chat`
5. Render 会自动识别 [`render.yaml`](./render.yaml)
6. 在环境变量里填入：

```text
OPENAI_API_KEY=你的真实密钥
```

部署成功后，你会得到一个公网地址，可以直接发给老师访问。

## 健康检查

服务健康检查地址：

```text
/healthz
```
