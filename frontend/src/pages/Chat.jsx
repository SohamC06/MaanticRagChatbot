
import { useState } from "react";
import {
  Plus, MessageSquare, Send, LogOut,
  PanelLeftClose, Bot, ArrowLeft
} from "lucide-react";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

function Chat({ onLogout, onBackToAdmin }) {
  const [conversations, setConversations] = useState([
    {
      id: 1,
      conversation_id: null,
      title: "Project documentation",
      messages: []
    },
    {
      id: 2,
      conversation_id: null,
      title: "HR policies and guidelines",
      messages: []
    },
    {
      id: 3,
      conversation_id: null,
      title: "Technical architecture",
      messages: []
    }
  ]);

  const [activeId, setActiveId] = useState(1);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const activeChat = conversations.find(
    (chat) => chat.id === activeId
  );

  const createChat = () => {
    const newChat = {
      id: Date.now(),
      conversation_id: null,
      title: "New conversation",
      messages: []
    };

    setConversations((prev) => [newChat, ...prev]);
    setActiveId(newChat.id);
    setInput("");
  };

  const updateLastAssistantMessage = (chatId, updater) => {
    setConversations((prev) =>
      prev.map((chat) => {
        if (chat.id !== chatId) return chat;

        const messages = [...chat.messages];
        const lastIndex = messages.length - 1;

        if (
          lastIndex >= 0 &&
          messages[lastIndex].role === "assistant"
        ) {
          messages[lastIndex] = {
            ...messages[lastIndex],
            content: updater(messages[lastIndex].content)
          };
        }

        return { ...chat, messages };
      })
    );
  };

  const sendMessage = async (e) => {
    e.preventDefault();

    if (!input.trim() || isLoading || !activeChat) return;

    const message = input.trim();
    const chatId = activeId;
    const conversationId = activeChat.conversation_id;

    setInput("");
    setIsLoading(true);

    // Add the user message and an empty assistant message.
    setConversations((prev) =>
      prev.map((chat) =>
        chat.id === chatId
          ? {
              ...chat,
              title:
                chat.messages.length === 0
                  ? message.slice(0, 32)
                  : chat.title,
              messages: [
                ...chat.messages,
                { role: "user", content: message },
                { role: "assistant", content: "" }
              ]
            }
          : chat
      )
    );

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          question: message,
          conversation_id: conversationId
        })
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      if (!response.body) {
        throw new Error("Streaming response not available.");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      let buffer = "";

      const processEvent = (rawEvent) => {
        const dataLine = rawEvent
          .split("\n")
          .find((line) => line.startsWith("data:"));

        if (!dataLine) return;

        const event = JSON.parse(
          dataLine.slice(5).trim()
        );

        if (event.type === "start") {
          setConversations((prev) =>
            prev.map((chat) =>
              chat.id === chatId
                ? {
                    ...chat,
                    conversation_id: event.conversation_id
                  }
                : chat
            )
          );
        }

        if (event.type === "token") {
          updateLastAssistantMessage(
            chatId,
            (current) => current + event.text
          );
        }

        if (event.type === "error") {
          updateLastAssistantMessage(
            chatId,
            () => event.message
          );
        }

        if (event.type === "done") {
          setIsLoading(false);
        }
      };

      while (true) {
        const { value, done } = await reader.read();

        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        buffer = buffer.replace(/\r\n/g, "\n");

        let boundary;

        while ((boundary = buffer.indexOf("\n\n")) !== -1) {
          const rawEvent = buffer.slice(0, boundary);
          buffer = buffer.slice(boundary + 2);

          processEvent(rawEvent);
        }
      }

      buffer += decoder.decode();

      if (buffer.trim()) {
        processEvent(buffer);
      }

      setIsLoading(false);

    } catch (error) {
      console.error("Chat request failed:", error);

      updateLastAssistantMessage(
        chatId,
        () => "Unable to connect to Maantic. Please try again."
      );

      setIsLoading(false);
    }
  };

  return (
    <div className="chat-layout">

      <aside className="chat-sidebar">
        <div className="sidebar-brand">
          <div className="brand-icon">
            <MessageSquare size={19} />
          </div>
          <span>MAANTIC</span>
          <PanelLeftClose size={17} className="muted-icon" />
        </div>

        <button className="new-chat-btn" onClick={createChat}>
          <Plus size={17} />
          New chat
        </button>

        <div className="history-heading">YOUR CONVERSATIONS</div>

        <div className="conversation-list">
          {conversations.map((chat) => (
            <button
              key={chat.id}
              className={`conversation-item ${
                activeId === chat.id ? "selected" : ""
              }`}
              onClick={() => setActiveId(chat.id)}
            >
              <MessageSquare size={15} />
              <span>{chat.title}</span>
            </button>
          ))}
        </div>

        <div className="sidebar-bottom">
          <div className="user-profile">
            <div className="avatar">U</div>
            <div className="profile-info">
              <strong>Workspace User</strong>
              <span>Member</span>
            </div>
            <button
              className="icon-button"
              onClick={onLogout}
              title="Log out"
            >
              <LogOut size={17} />
            </button>
          </div>
        </div>

        {onBackToAdmin && (
          <button
            className="back-to-admin-button"
            onClick={onBackToAdmin}
          >
            <ArrowLeft size={16} />
            Back to Admin
          </button>
        )}
      </aside>

      <main className="chat-main">
        <header className="chat-header">
          <div>
            <span className="header-title">Knowledge Assistant</span>
            <span className="connection-status">
              <span className="status-dot" />
              Workspace
            </span>
          </div>
        </header>

        <div className="chat-content">
          {activeChat?.messages.length === 0 ? (
            <div className="empty-chat">
              <div className="empty-icon">
                <Bot size={27} />
              </div>

              <h1>How can I help you today?</h1>
              <p>
                Ask questions about your organisation's
                SharePoint knowledge base.
              </p>
            </div>
          ) : (
            <div className="messages">
              {activeChat?.messages.map((message, index) => (
                <div
                  key={index}
                  className={`message-row ${message.role}`}
                >
                  <div className="message-avatar">
                    {message.role === "user" ? "U" : <Bot size={18} />}
                  </div>

                  <div className="message-body">
                    <strong>
                      {message.role === "user" ? "You" : "Maantic"}
                    </strong>

                    <p>
                      {message.content ||
                        (message.role === "assistant" && isLoading
                          ? "Thinking..."
                          : "")}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="chat-input-area">
          <form className="chat-input-box" onSubmit={sendMessage}>
            <textarea
              placeholder="Message Maantic..."
              value={input}
              disabled={isLoading}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  sendMessage(e);
                }
              }}
              rows={1}
            />

            <button
              type="submit"
              className="send-button"
              disabled={!input.trim() || isLoading}
            >
              <Send size={17} />
            </button>
          </form>

          <p className="input-disclaimer">
            Maantic responds using your organisation's indexed knowledge base.
          </p>
        </div>
      </main>
    </div>
  );
}

export default Chat;
