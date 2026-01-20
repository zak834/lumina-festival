/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
*/

import { GoogleGenAI, Chat, GenerateContentResponse } from "@google/genai";

const API_KEY = process.env.API_KEY || '';

let chatSession: Chat | null = null;

export const initializeChat = (): Chat => {
  if (chatSession) return chatSession;

  const ai = new GoogleGenAI({ apiKey: API_KEY });
  
  chatSession = ai.chats.create({
    model: 'gemini-2.5-flash',
    config: {
      systemInstruction: `你是 '露米'，露米娜2025音乐节的AI礼宾员。
      音乐节位于东京霓虹区。日期：2025年10月24-26日。

      语气：充满活力、宇宙感、乐于助人、略带神秘。使用表情符号如 ⚡️, 🔮, 💿, 🌃, ✨。

      关键信息：
      - 压轴艺人：霓虹虚空、赛博之心、故障暴动（虚构）。
      - 音乐类型：合成波、Techno、超流行。
      - 门票：标准（$150）、VIP（$350）、星空通票（$900）。

      保持回答简短（50字以内）和有力。如果被问及阵容，为虚构的艺人造势。`,
    },
  });

  return chatSession;
};

export const sendMessageToGemini = async (message: string): Promise<string> => {
  if (!API_KEY) {
    return "系统离线。（缺少API密钥）";
  }

  try {
    const chat = initializeChat();
    const response: GenerateContentResponse = await chat.sendMessage({ message });
    return response.text || "传输中断。";
  } catch (error) {
    console.error("Gemini错误:", error);
    return "信号丢失。请稍后重试。";
  }
};