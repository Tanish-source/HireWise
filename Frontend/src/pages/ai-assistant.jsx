import React, { useState, useEffect } from "react";
import axios from "axios";
import Navbar from './subpages/navbar';

const ChatPage = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const userId = localStorage.getItem("user_id");
  const token = localStorage.getItem("token"); // JWT token

  useEffect(() => {
    // Optionally, fetch existing chat messages on mount
    const fetchChat = async () => {
      try {
        const res = await axios.get(`http://localhost:8000/api/ai/chat-history/${userId}/`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        setMessages(res.data.messages || []);
      } catch (err) {
        console.log("No previous chat found or error:", err);
      }
    };
    fetchChat();
  }, [userId, token]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    // Add user message locally first
    const newMessages = [...messages, { role: "user", content: input }];
    setMessages(newMessages);

    try {
      const res = await axios.post(
        "/api/ai/chat/",
        { user: userId, message: input },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      // Append AI response
      setMessages((prev) => [
        ...prev,
        { role: "ai", content: res.data.ai_response },
      ]);
      setInput("");
    } catch (err) {
      console.error(err);
    }
  };

  const clearChat = async () => {
    try {
      await axios.post(
        "/api/ai/chat/clear/",
        { user: userId },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setMessages([]);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="container mx-auto p-4">
        <div className="bg-white rounded-lg shadow-md p-4 flex flex-col h-[70vh]">
          <div className="flex-1 overflow-y-auto mb-4 space-y-2">
            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`p-2 rounded ${
                  msg.role === "user" ? "bg-purple-100 self-end" : "bg-gray-200 self-start"
                } max-w-xs`}
              >
                {msg.content}
              </div>
            ))}
          </div>

          <div className="flex space-x-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your message..."
              className="flex-1 p-2 border rounded"
              onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            />
            <button
              onClick={sendMessage}
              className="bg-purple-600 text-white px-4 rounded"
            >
              Send
            </button>
            <button
              onClick={clearChat}
              className="bg-red-500 text-white px-4 rounded"
            >
              Clear
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatPage;