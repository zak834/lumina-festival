# Lumina Festival Chat Backend

智谱AI GLM-4-Flash 集成的聊天服务后端。

## 📋 环境要求

- Python 3.8+
- pip

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API 密钥

创建 `.env` 文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，添加您的智谱AI API 密钥：

```env
ZHIPUAI_API_KEY=your_actual_api_key_here
```

获取 API 密钥：https://open.bigmodel.cn/

### 3. 启动服务

开发模式：

```bash
python app.py
```

服务将在 http://localhost:5000 启动。

## 📡 API 端点

### POST /api/chat

处理聊天请求并返回 AI 回复。

**请求：**

```json
{
  "message": "你好，介绍一下音乐节"
}
```

**响应：**

```json
{
  "reply": "你好！欢迎来到露米娜2025音乐节！⚡️ 这是一场位于东京霓虹区的沉浸式视听盛宴，日期是10月24-26日。准备好超越现实了吗？🔮",
  "success": true
}
```

### GET /health

健康检查端点。

**响应：**

```json
{
  "status": "ok",
  "service": "lumina-chat-backend"
}
```

## 🧪 测试

使用 curl 测试：

```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "你好"}'
```

或者使用 Python：

```python
import requests

response = requests.post(
    'http://localhost:5000/api/chat',
    json={'message': '你好'}
)
print(response.json())
```

## 🔧 配置

### 修改系统提示词

编辑 `app.py` 中的 `SYSTEM_PROMPT` 变量来自定义 AI 的人设和行为。

### 修改模型

在 `app.py` 的 `chat()` 函数中修改 `model` 参数：

```python
response = client.chat.completions.create(
    model="glm-4",  # 改为 glm-4 或其他模型
    messages=[...],
)
```

可用模型：
- `glm-4-flash` - 快速响应（默认）
- `glm-4` - 更强大的模型
- `glm-4-air` - 轻量级模型

## 📦 生产部署

### 使用 Gunicorn

安装 Gunicorn：

```bash
pip install gunicorn
```

启动服务：

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

参数说明：
- `-w 4` - 4 个工作进程
- `-b 0.0.0.0:5000` - 绑定到所有网络接口的 5000 端口

### 使用 systemd

创建 `/etc/systemd/system/lumina-chat.service`：

```ini
[Unit]
Description=Lumina Chat Backend
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/lumina-festival/backend
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl enable lumina-chat
sudo systemctl start lumina-chat
```

## 🔒 安全建议

1. 不要将 `.env` 文件提交到版本控制
2. 使用强 API 密钥
3. 在生产环境中禁用 debug 模式
4. 配置防火墙规则限制访问
5. 使用 HTTPS 加密通信
6. 实施速率限制防止 API 滥用

## 📚 相关资源

- [智谱AI 开放文档](https://docs.bigmodel.cn/)
- [Flask 文档](https://flask.palletsprojects.com/)
- [zhipuai SDK](https://github.com/MetaGLM/zhipuai-sdk-python-v4)

## 🐛 故障排除

### ImportError: No module named 'zhipuai'

确保已安装依赖：

```bash
pip install -r requirements.txt
```

### API 密钥错误

检查 `.env` 文件是否正确配置：

```bash
cat .env
```

### CORS 错误

确保前端和后端都运行，检查浏览器控制台的网络请求。

## 📄 许可证

Apache-2.0
