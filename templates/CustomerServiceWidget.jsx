/**
 * AI 客服系統 - React 前端組件
 * 可直接集成至 React 應用中
 */

import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';

const CustomerServiceWidget = ({ 
  apiBaseUrl = 'http://localhost:8000',
  customerId = null,
  theme = 'light' 
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // 初始化對話
  useEffect(() => {
    if (isOpen && !conversationId && customerId) {
      initializeConversation();
    }
  }, [isOpen]);

  // 自動滾動至最新訊息
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const initializeConversation = async () => {
    try {
      const response = await axios.post(
        `${apiBaseUrl}/api/v1/chat/conversation`,
        { customer_id: customerId }
      );
      setConversationId(response.data.conversation_id);
      
      // 加載對話歷史
      const historyResponse = await axios.get(
        `${apiBaseUrl}/api/v1/chat/history/${response.data.conversation_id}`
      );
      setMessages(historyResponse.data.messages || []);
    } catch (error) {
      console.error('Failed to initialize conversation:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputValue.trim() || !conversationId) return;

    const userMessage = {
      id: Date.now().toString(),
      sender_type: 'customer',
      content: inputValue,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      // 發送訊息至後端
      await axios.post(
        `${apiBaseUrl}/api/v1/chat/message?conv_id=${conversationId}`,
        {
          sender_type: 'customer',
          content: userMessage.content
        }
      );

      // 模擬代理人回覆（實際應由後端代理人處理）
      setTimeout(() => {
        const agentMessage = {
          id: Date.now().toString(),
          sender_type: 'agent',
          content: '感謝您的訊息。我正在為您查詢相關資訊...',
          timestamp: new Date().toISOString()
        };
        setMessages(prev => [...prev, agentMessage]);
        setIsLoading(false);
      }, 1000);
    } catch (error) {
      console.error('Failed to send message:', error);
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const themeClasses = {
    light: {
      bg: 'bg-white',
      border: 'border-gray-200',
      header: 'bg-blue-600',
      button: 'bg-blue-600 hover:bg-blue-700',
      input: 'border-gray-300 focus:ring-blue-500'
    },
    dark: {
      bg: 'bg-gray-800',
      border: 'border-gray-700',
      header: 'bg-gray-900',
      button: 'bg-gray-700 hover:bg-gray-600',
      input: 'border-gray-600 focus:ring-gray-500 bg-gray-700 text-white'
    }
  };

  const t = themeClasses[theme];

  return (
    <div className="fixed bottom-6 right-6 z-50">
      {/* 聊天按鈕 */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className={`${t.button} text-white p-4 rounded-full shadow-lg transition transform hover:scale-110`}
          aria-label="Open customer service chat"
        >
          <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
          </svg>
        </button>
      )}

      {/* 聊天視窗 */}
      {isOpen && (
        <div className={`${t.bg} ${t.border} rounded-lg shadow-2xl border w-96 h-[500px] flex flex-col overflow-hidden`}>
          {/* 標題欄 */}
          <div className={`${t.header} text-white p-4 flex justify-between items-center`}>
            <h3 className="font-bold text-lg">AI 客服助手</h3>
            <button
              onClick={() => setIsOpen(false)}
              className="text-white hover:text-gray-200 transition"
              aria-label="Close chat"
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          {/* 訊息區域 */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-opacity-50">
            {messages.length === 0 ? (
              <div className="text-center text-gray-500 mt-8">
                <p>歡迎！有什麼可以幫助您的嗎？</p>
              </div>
            ) : (
              messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex ${msg.sender_type === 'customer' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-[80%] p-3 rounded-lg text-sm ${
                      msg.sender_type === 'customer'
                        ? 'bg-blue-600 text-white rounded-br-none'
                        : `${t.border} border bg-opacity-50 rounded-bl-none`
                    }`}
                  >
                    {msg.content}
                  </div>
                </div>
              ))
            )}
            {isLoading && (
              <div className="flex justify-start">
                <div className={`${t.border} border p-3 rounded-lg text-sm rounded-bl-none`}>
                  <div className="flex space-x-2">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* 輸入區域 */}
          <div className={`${t.border} border-t p-4 bg-opacity-50`}>
            <div className="flex space-x-2">
              <input
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="輸入訊息..."
                className={`flex-1 ${t.input} border rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2`}
                disabled={isLoading}
              />
              <button
                onClick={sendMessage}
                disabled={isLoading || !inputValue.trim()}
                className={`${t.button} text-white px-4 py-2 rounded-md text-sm transition disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                {isLoading ? '...' : '發送'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default CustomerServiceWidget;
