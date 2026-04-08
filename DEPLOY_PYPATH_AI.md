# PyPath AI 公开部署说明

这个版本已经改成适合公开访问的结构：

- 前端页面默认请求你自己站点的 `/api/chat` 和 `/api/stream`
- `OPENAI_API_KEY` 保存在服务器环境变量，不暴露给老师浏览器
- 浏览器里的 `API Key` 输入框只作为本地调试备用

## 1. 本地启动

在当前目录运行：

```bash
export OPENAI_API_KEY="你的真实密钥"
export OPENAI_MODEL="gpt-4o-mini"
python3 python_teaching_ai_server.py
```

启动后访问：

```text
http://127.0.0.1:8000
```

## 2. 公开部署推荐

最简单的是部署到支持 Python Web 服务的平台，例如：

- Render
- Railway
- Fly.io
- 自己的 Linux 服务器

启动命令可以用：

```bash
python3 python_teaching_ai_server.py
```

环境变量至少配置：

```bash
OPENAI_API_KEY=你的真实密钥
OPENAI_MODEL=gpt-4o-mini
PORT=8000
```

可选环境变量：

```bash
OPENAI_API_MODE=responses
OPENAI_BASE_URL=https://api.openai.com
```

## 3. 给老师演示时的建议

- 不要把浏览器里的直连 `API Key` 填上
- 直接部署后，把公网网址发给老师
- 如果只是课堂演示，建议选 `gpt-4o-mini`，成本更稳
- 如果老师只看演示效果，建议先提前准备两三个会话示例

## 4. 当前服务结构

- 前端页面：[python-teaching-ai-chat.html](./python-teaching-ai-chat.html)
- 后端代理：[python_teaching_ai_server.py](./python_teaching_ai_server.py)

## 5. 注意

- 这个后端是轻量演示版，适合课程展示和小范围访问
- 如果后面要长期公开，建议继续加：
  - 访问限流
  - 简单密码保护
  - 日志与异常监控
  - 域名和 HTTPS
