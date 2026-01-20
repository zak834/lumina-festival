/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000';

interface ChatResponse {
  reply: string;
  success: boolean;
  error?: string;
}

export const sendMessage = async (message: string): Promise<string> => {
  if (!message.trim()) {
    return "请输入消息...";
  }

  try {
    const response = await fetch(`${API_BASE_URL}/api/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ message }),
      // 添加超时
      signal: AbortSignal.timeout(30000), // 30秒超时
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data: ChatResponse = await response.json();

    if (!data.success || !data.reply) {
      throw new Error(data.error || '无效响应');
    }

    return data.reply;
  } catch (error) {
    console.error("聊天服务错误:", error);

    if (error instanceof Error) {
      if (error.name === 'AbortError') {
        return "请求超时，请重试。⏱️";
      }
      if (error.message.includes('Failed to fetch')) {
        return "无法连接到服务器，请确保后端已启动。🔌";
      }
    }

    return "信号丢失。请稍后重试。⚡️";
  }
};
