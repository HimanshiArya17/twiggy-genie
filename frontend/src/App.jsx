import { useState } from "react";
import "./App.css";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function App() {
  const [token, setToken] = useState(localStorage.getItem("access_token") || "");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function login(e) {
    e.preventDefault();
    setError("");

    try {
      const body = new URLSearchParams();
      body.append("username", email);
      body.append("password", password);

      const response = await fetch(`${API}/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Login failed");
      }

      localStorage.setItem("access_token", data.access_token);
      setToken(data.access_token);
      setPassword("");
    } catch (err) {
      setError(err.message);
    }
  }

  async function sendMessage(e) {
    e.preventDefault();

    if (!message.trim()) return;

    const userMessage = message;
    setMessages((prev) => [...prev, { role: "user", text: userMessage }]);
    setMessage("");
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API}/genie/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ message: userMessage }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Chat request failed");
      }

      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: data.reply },
      ]);
    } catch (err) {
      setError(err.message);

      if (err.message.toLowerCase().includes("token")) {
        localStorage.removeItem("access_token");
        setToken("");
      }
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    localStorage.removeItem("access_token");
    setToken("");
    setMessages([]);
  }

  return (
    <div className="app">
      <header>
        <h2>🍃 Twiggy Genie</h2>
        <p>Your AI Food Ordering Assistant</p>
      </header>

      {!token ? (
        <div className="login-box">
          <h2>Welcome Back!</h2>
          <p>Login to start ordering with Twiggy Genie.</p>

          <form onSubmit={login}>
            <input
              type="email"
              placeholder="Email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />

            <input
              type="password"
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />

            <button type="submit">Login</button>
          </form>

          {error && <p className="error">{error}</p>}
        </div>
      ) : (
        <div className="chat-box">
          <div className="chat-heading">
            <h2>What are you craving today?</h2>
            <button className="logout" onClick={logout}>Logout</button>
          </div>

          <div className="messages">
            {messages.length === 0 && (
              <p className="welcome">
                Hello! I'm Twiggy Genie 🍽️
                <br />
                Find restaurants, explore menus and order food.
              </p>
            )}

            {messages.map((msg, index) => (
              <div key={index} className={`message ${msg.role}`}>
                <strong>
                  {msg.role === "user" ? "You" : "Twiggy Genie"}
                </strong>
                <p>{msg.text}</p>
              </div>
            ))}

            {loading && <p className="loading">Twiggy Genie is thinking...</p>}
          </div>

          <form className="chat-form" onSubmit={sendMessage}>
            <input
              type="text"
              placeholder="Find restaurants, add dishes..."
              value={message}
              onChange={(e) => setMessage(e.target.value)}
            />
            <button type="submit" disabled={loading}>Send</button>
          </form>

          {error && <p className="error">{error}</p>}
        </div>
      )}
    </div>
  );
}

export default App;