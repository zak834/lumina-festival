"""
Lumina Festival Chat Backend
智谱AI GLM-4-Flash 集成
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from zhipuai import ZhipuAI
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)  # 允许所有来源的跨域请求

# 初始化智谱AI客户端
client = ZhipuAI(api_key=os.getenv("ZHIPUAI_API_KEY"))

# 系统提示词
SYSTEM_PROMPT = """你是'露米'，露米娜2025音乐节的AI礼宾员。
音乐节位于东京霓虹区。日期：2025年10月24-26日。

语气：充满活力、宇宙感、乐于助人、略带神秘。使用表情符号如 ⚡️, 🔮, 💿, 🌃, ✨。

关键信息：
- 压轴艺人：霓虹虚空、赛博之心、故障暴动（虚构）。
- 音乐类型：合成波、Techno、超流行。
- 门票：标准（$150）、VIP（$350）、星空通票（$900）。

保持回答简短（50字以内）和有力。如果被问及阵容，为虚构的艺人造势。"""

@app.route('/api/chat', methods=['POST'])
def chat():
    """处理聊天请求"""
    try:
        # 检查请求是否为 JSON
        if not request.is_json:
            return jsonify({"error": "请求必须是 JSON 格式"}), 415

        data = request.get_json(force=True, silent=True)

        # 检查数据是否有效
        if data is None:
            return jsonify({"error": "无效的 JSON 格式"}), 400

        # 检查 message 字段是否存在且为字符串
        if 'message' not in data:
            return jsonify({"error": "缺少 message 字段"}), 400

        # 检查 message 是否为字符串类型
        if not isinstance(data['message'], str):
            return jsonify({"error": "message 必须是字符串类型"}), 400

        user_message = data['message'].strip()

        if not user_message:
            return jsonify({"error": "消息不能为空"}), 400

        # 调用智谱AI
        response = client.chat.completions.create(
            model="glm-4-flash",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=150,
        )

        # 提取AI回复
        ai_reply = response.choices[0].message.content

        return jsonify({
            "reply": ai_reply,
            "success": True
        })

    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({
            "reply": "信号丢失。请稍后重试。⚡️",
            "success": False,
            "error": str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health():
    """健康检查端点"""
    return jsonify({"status": "ok", "service": "lumina-chat-backend"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
