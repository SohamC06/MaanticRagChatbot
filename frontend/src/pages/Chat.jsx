import { useState } from "react";
import {
  Plus, MessageSquare, Send, LogOut,
  PanelLeftClose, Bot, ArrowLeft
} from "lucide-react";

function Chat({ onLogout, onBackToAdmin}) {
  const [conversations, setConversations] = useState([
    {
      id: 1,
      title: "Project documentation",
      messages: []
    },
    {
      id: 2,
      title: "HR policies and guidelines",
      messages: []
    },
    {
      id: 3,
      title: "Technical architecture",
      messages: []
    }
  ]);

  const [activeId, setActiveId] = useState(1);
  const [input, setInput] = useState("");

  const activeChat = conversations.find(
    (chat) => chat.id === activeId
  );

  const createChat = () => {
    const newChat = {
      id: Date.now(),
      title: "New conversation",
      messages: []
    };

    setConversations((prev) => [newChat, ...prev]);
    setActiveId(newChat.id);
    setInput("");
  };

  const sendMessage = (e) => {
    e.preventDefault();

    if (!input.trim()) return;

    const message = input.trim();

    setConversations((prev) =>
      prev.map((chat) =>
        chat.id === activeId
          ? {
              ...chat,
              title:
                chat.messages.length === 0
                  ? message.slice(0, 32)
                  : chat.title,
              messages: [
                ...chat.messages,
                { role: "user", content: message }
              ]
            }
          : chat
      )
    );

    setInput("");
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
                    <p>{message.content}</p>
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
              disabled={!input.trim()}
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
