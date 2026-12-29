
import { useState } from "react";
import Login from "./pages/Login";
import Chat from "./pages/Chat";
import Admin from "./pages/Admin";
import "./App.css";

function App() {
  const [page, setPage] = useState("login");
  const [role, setRole] = useState(null);

  const handleLogin = (selectedRole) => {
    setRole(selectedRole);
    setPage(selectedRole === "admin" ? "admin" : "chat");
  };

  const handleLogout = () => {
    setRole(null);
    setPage("login");
  };

  return (
    <div className="app">
      {page === "login" && (
        <Login onLogin={handleLogin} />
      )}

      {page === "chat" && role === "user" && (
        <Chat onLogout={handleLogout} />
      )}

      {page === "admin" && role === "admin" && (
        <Admin onLogout={handleLogout} />
      )}
    </div>
  );
}

export default App;
