import { useEffect, useState } from "react";
import {
  PlusOutlined,
  MessageOutlined,
  ShoppingOutlined,
  CustomerServiceOutlined,
  SendOutlined,
  RobotOutlined,
  UserOutlined,
  FileTextOutlined,
} from "@ant-design/icons";
import "./App.css";
import api from "./api/axios";
import Login from "./pages/Login";
import Orders from "./pages/Orders";
import OrderDetails from "./pages/OrderDetails";
import RefundRequests from "./pages/RefundRequests";
import SupportDashboard from "./pages/SupportDashboard";

function App() {
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [backendStatus, setBackendStatus] = useState("checking");
  const [isAuthenticated, setIsAuthenticated] = useState(
    Boolean(localStorage.getItem("access_token")),
  );
  const [isSending, setIsSending] = useState(false);
  const [customer, setCustomer] = useState(null);
  const [profileLoading, setProfileLoading] = useState(false);
  const [activePage, setActivePage] = useState("chat");
  const [selectedOrderNumber, setSelectedOrderNumber] = useState(null);

  useEffect(() => {
    api
      .get("/health")
      .then((response) => {
        setBackendStatus(
          response.data.status === "healthy" ? "connected" : "error",
        );
      })
      .catch((error) => {
        console.error("Backend connection failed:", error);
        setBackendStatus("disconnected");
      });
  }, []);

  useEffect(() => {
    if (!isAuthenticated) return;

    setProfileLoading(true);

    api
      .get("/api/auth/me")
      .then((response) => {
        setCustomer(response.data);
      })
      .catch((error) => {
        console.error("Profile loading failed:", error);

        if (error.response?.status === 401) {
          localStorage.removeItem("access_token");
          setIsAuthenticated(false);
        }
      })
      .finally(() => {
        setProfileLoading(false);
      });
  }, [isAuthenticated]);

  const handleSend = async () => {
    const trimmedMessage = message.trim();

    if (!trimmedMessage || isSending) return;

    const userMessage = {
      id: Date.now(),
      role: "user",
      content: trimmedMessage,
    };

    setMessages((previous) => [...previous, userMessage]);
    setMessage("");
    setIsSending(true);

    try {
      const response = await api.post("/api/agent/chat", {
        message: trimmedMessage,
      });

      const assistantMessage = {
        id: Date.now() + 1,
        role: "assistant",
        content:
          response.data.status === "completed"
            ? response.data.answer
            : "I couldn't complete your request. Please try again.",
      };

      setMessages((previous) => [...previous, assistantMessage]);
    } catch (error) {
      console.error("Agent request failed:", error);

      const errorMessage = {
        id: Date.now() + 1,
        role: "assistant",
        content:
          error.response?.status === 401
            ? "Your session has expired. Please sign in again."
            : "Sorry, something went wrong. Please try again.",
      };

      setMessages((previous) => [...previous, errorMessage]);

      if (error.response?.status === 401) {
        localStorage.removeItem("access_token");
        setIsAuthenticated(false);
      }
    } finally {
      setIsSending(false);
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSend();
    }
  };

  if (!isAuthenticated) {
    return <Login onLogin={() => setIsAuthenticated(true)} />;
  }

  return (
    <div className="app-container">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <CustomerServiceOutlined />
          </div>
          <span>ShopFlow</span>
        </div>

        <button className="new-chat-button">
          <PlusOutlined />
          New conversation
        </button>

        <div className="sidebar-section">
          <span className="section-label">WORKSPACE</span>

          <button
            className={`sidebar-link ${activePage === "chat" ? "active" : ""}`}
            onClick={() => setActivePage("chat")}
          >
            <MessageOutlined />
            AI Assistant
          </button>

          <button
            className={`sidebar-link ${
              ["orders", "order-details"].includes(activePage) ? "active" : ""
            }`}
            onClick={() => {
              setSelectedOrderNumber(null);
              setActivePage("orders");
            }}
          >
            <ShoppingOutlined />
            My Orders
          </button>

          <button
            className={`sidebar-link ${activePage === "refunds" ? "active" : ""}`}
            onClick={() => setActivePage("refunds")}
          >
            <FileTextOutlined />
            My Refunds
          </button>

          {customer?.role === "support_agent" && (
            <button
              className={`sidebar-link ${
                activePage === "support" ? "active" : ""
              }`}
              onClick={() => setActivePage("support")}
            >
              <CustomerServiceOutlined />
              Support Dashboard
            </button>
          )}
        </div>

        <div className="sidebar-section history-section">
          <span className="section-label">RECENT CHATS</span>

          <div className="empty-history">
            Your conversations will appear here.
          </div>
        </div>

        <div className="profile">
          <div className="profile-avatar">
            <UserOutlined />
          </div>

          <div className="profile-info">
            <strong>
              {profileLoading
                ? "Loading..."
                : customer?.full_name || "Customer"}
            </strong>

            <span>{customer?.email || ""}</span>
          </div>

          <button
            className="logout-button"
            onClick={() => {
              localStorage.removeItem("access_token");
              setIsAuthenticated(false);
              setMessages([]);
            }}
          >
            Logout
          </button>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h2>AI Customer Support</h2>
            <span className="topbar-subtitle">
              Your personal shopping assistant
            </span>
          </div>

          <div className="online-status">
            <span className="status-dot"></span>
            {backendStatus === "checking" && "Checking backend..."}
            {backendStatus === "connected" && "Backend connected"}
            {backendStatus === "disconnected" && "Backend offline"}
            {backendStatus === "error" && "Backend error"}
          </div>
        </header>

        {activePage === "orders" ? (
          <section className="chat-area">
            <Orders
              onSelectOrder={(orderNumber) => {
                setSelectedOrderNumber(orderNumber);
                setActivePage("order-details");
              }}
            />
          </section>
        ) : activePage === "order-details" ? (
          <section className="chat-area">
            <OrderDetails
              orderNumber={selectedOrderNumber}
              onBack={() => setActivePage("orders")}
            />
          </section>
        ) : activePage === "refunds" ? (
          <section className="chat-area">
            <RefundRequests />
          </section>
        ) : activePage === "support" ? (
          <section className="chat-area">
            <SupportDashboard />
          </section>
        ) : (
          <>
            <section className="chat-area">
              {messages.length === 0 ? (
                <div className="welcome-screen">
                  <div className="welcome-icon">
                    <RobotOutlined />
                  </div>

                  <h1>How can I help you today?</h1>

                  <p>
                    Ask me about your orders, returns, refunds, or anything
                    related to your shopping experience.
                  </p>

                  <div className="suggestion-list">
                    <button
                      onClick={() => setMessage("Where is my order ORD-1004?")}
                    >
                      <ShoppingOutlined />
                      Track my order
                    </button>

                    <button
                      onClick={() => setMessage("I want to request a refund.")}
                    >
                      <MessageOutlined />
                      Request a refund
                    </button>

                    <button
                      onClick={() => setMessage("What is your return policy?")}
                    >
                      <CustomerServiceOutlined />
                      Return policy
                    </button>
                  </div>
                </div>
              ) : (
                <div className="messages-list">
                  {messages.map((item) => (
                    <div key={item.id} className={`message-row ${item.role}`}>
                      <div className="message-avatar">
                        {item.role === "user" ? (
                          <UserOutlined />
                        ) : (
                          <RobotOutlined />
                        )}
                      </div>

                      <div className="message-content">
                        <strong>
                          {item.role === "user" ? "You" : "ShopFlow AI"}
                        </strong>
                        <p>{item.content}</p>
                      </div>
                    </div>
                  ))}

                  {isSending && (
                    <div className="message-row assistant">
                      <div className="message-avatar">
                        <RobotOutlined />
                      </div>
                      <div className="message-content">
                        <strong>ShopFlow AI</strong>
                        <p>Thinking...</p>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </section>

            <footer className="chat-footer">
              <div className="message-input-container">
                <textarea
                  value={message}
                  onChange={(event) => setMessage(event.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Message ShopFlow AI..."
                  rows={1}
                />

                <button
                  className="send-button"
                  onClick={handleSend}
                  disabled={!message.trim() || isSending}
                  aria-label="Send message"
                >
                  <SendOutlined />
                </button>
              </div>

              <span className="input-disclaimer">
                ShopFlow AI can make mistakes. Please verify important
                information.
              </span>
            </footer>
          </>
        )}
      </main>
    </div>
  );
}

export default App;
