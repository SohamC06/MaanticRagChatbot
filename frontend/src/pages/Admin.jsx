import { useState, useEffect, useCallback } from "react";
import {
  Database,
  Users,
  FolderPlus,
  Plus,
  LogOut,
  ShieldCheck,
  Trash2,
  ArrowLeft,
  MessageSquare,
  Shield,
  UserRound,
  UserPlus
} from "lucide-react";

import Chat from "./Chat";

function Admin({ onLogout }) {
  const [tab, setTab] = useState("users");
  const [view, setView] = useState("list");

  // SharePoint state
  const [folders, setFolders] = useState([]);
  const [folderName, setFolderName] = useState("");
  const [folderUrl, setFolderUrl] = useState("");

// User management state
    const [users, setUsers] = useState([]);
    const [userEmail, setUserEmail] = useState("");
    const [userPassword, setUserPassword] = useState("");
    const [userRole, setUserRole] = useState("user");

    const [error, setError] = useState("");
    const [listError, setListError] = useState("");
    const [successMessage, setSuccessMessage] = useState("");

    const [isLoadingUsers, setIsLoadingUsers] = useState(true);
    const [isSubmitting, setIsSubmitting] = useState(false);

    const API_URL = import.meta.env.VITE_API_BASE_URL;

    // Fetch registered users from FastAPI
    const fetchUsers = useCallback(async () => {
    setIsLoadingUsers(true);
    setListError("");

    try {
        const response = await fetch(`${API_URL}/api/admin/users`);

        const data = await response.json();

        if (!response.ok) {
        throw new Error(data.detail || "Failed to fetch users.");
        }

        setUsers(data);

    } catch (err) {
        setListError(err.message || "Unable to connect to the server.");
    } finally {
        setIsLoadingUsers(false);
    }
    }, [API_URL]);

    // Fetch users when Admin page loads
    useEffect(() => {
    fetchUsers();
    }, [fetchUsers]);

  // Add a SharePoint location
  const addFolder = (e) => {
    e.preventDefault();

    if (!folderName.trim() || !folderUrl.trim()) return;

    setFolders((prev) => [
      ...prev,
      {
        id: Date.now(),
        name: folderName.trim(),
        url: folderUrl.trim()
      }
    ]);

    setFolderName("");
    setFolderUrl("");
  };

  // Open the user creation screen
  const openCreateUser = () => {
    setUserEmail("");
    setUserPassword("");
    setUserRole("user");
    setError("");
    setView("create");
  };

  // Return to registered users
  const goBackToUsers = () => {
    setUserEmail("");
    setUserPassword("");
    setUserRole("user");
    setError("");
    setView("list");
  };

  // Create a user in real db
    const addUser = async (e) => {
    e.preventDefault();

    setError("");
    setSuccessMessage("");
    setIsSubmitting(true);

    try {
        const response = await fetch(`${API_URL}/api/admin/users`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            email: userEmail.trim().toLowerCase(),
            password: userPassword,
            role: userRole,
        }),
        });

        const data = await response.json();

        if (!response.ok) {
        throw new Error(data.detail || "Failed to create user.");
        }

        // Refresh registered users from the database
        await fetchUsers();

        setUserEmail("");
        setUserPassword("");
        setUserRole("user");

        setSuccessMessage("User created successfully.");
        setView("list");

    } catch (err) {
        setError(err.message || "Unable to create user.");
    } finally {
        setIsSubmitting(false);
    }
    };

  const removeUser = (id) => {
    setUsers((prev) => prev.filter((user) => user.id !== id));
  };

  const removeFolder = (id) => {
    setFolders((prev) => prev.filter((folder) => folder.id !== id));
  };

  const changeTab = (nextTab) => {
    setTab(nextTab);
    setView("list");
  };

  return (
    <div className="admin-layout">

      {/* ADMIN SIDEBAR */}
      {tab !== "chat" && (
      <aside className="admin-sidebar">
        <div className="sidebar-brand">
          <div className="brand-icon">
            <ShieldCheck size={19} />
          </div>
          <span>MAANTIC</span>
        </div>

        <div className="admin-label">ADMINISTRATION</div>

        <button
          className={`admin-nav-item ${
            tab === "sharepoint" ? "active" : ""
          }`}
          onClick={() => changeTab("sharepoint")}
        >
          <Database size={17} />
          SharePoint sources
        </button>

        <button
          className={`admin-nav-item ${
            tab === "users" ? "active" : ""
          }`}
          onClick={() => changeTab("users")}
        >
          <Users size={17} />
          User management
        </button>

        <div className="admin-label">WORKSPACE</div>

        <button
          className={`admin-nav-item ${
            tab === "chat" ? "active" : ""
          }`}
          onClick={() => changeTab("chat")}
        >
          <MessageSquare size={17} />
          Chat
        </button>

        <div className="admin-sidebar-bottom">
          <div className="user-profile">
            <div className="avatar admin-avatar">A</div>

            <div className="profile-info">
              <strong>Administrator</strong>
              <span>Admin account</span>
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
      </aside>
      )}

      {/* MAIN CONTENT */}
      <main className={`admin-main ${tab === "chat" ? "chat-mode" : ""}`}>

        {/* SHAREPOINT SOURCES */}
        {tab === "sharepoint" && (
          <>
            <header className="admin-header">
              <div>
                <span className="breadcrumb">
                  Workspace / Administration
                </span>
                <h2>SharePoint sources</h2>
              </div>

              <span className="admin-status">
                <span className="status-dot" />
                Admin access
              </span>
            </header>

            <div className="admin-content">
              <div className="section-intro">
                <h3>Knowledge base configuration</h3>
                <p>
                  Configure the SharePoint folders that will be indexed
                  and made available to workspace users.
                </p>
              </div>

              <div className="admin-card">
                <div className="card-heading">
                  <div className="card-icon">
                    <FolderPlus size={19} />
                  </div>

                  <div>
                    <h3>Add SharePoint location</h3>
                    <p>Register a folder as a knowledge source.</p>
                  </div>
                </div>

                <form onSubmit={addFolder} className="admin-form">
                  <label>Folder / Location name</label>
                  <input
                    value={folderName}
                    onChange={(e) => setFolderName(e.target.value)}
                    placeholder="e.g. HR Policies"
                    required
                  />

                  <label>SharePoint folder URL</label>
                  <input
                    type="url"
                    value={folderUrl}
                    onChange={(e) => setFolderUrl(e.target.value)}
                    placeholder="https://company.sharepoint.com/..."
                    required
                  />

                  <button className="primary-button" type="submit">
                    <Plus size={16} />
                    Add location
                  </button>
                </form>
              </div>

              <div className="admin-card">
                <div className="list-heading">
                  <div>
                    <h3>Configured locations</h3>
                    <p>Registered SharePoint sources.</p>
                  </div>

                  <span className="count-badge">{folders.length}</span>
                </div>

                {folders.length === 0 ? (
                  <div className="empty-list">
                    No SharePoint locations have been added yet.
                  </div>
                ) : (
                  folders.map((folder) => (
                    <div className="resource-row" key={folder.id}>
                      <div className="resource-icon">
                        <Database size={17} />
                      </div>

                      <div className="resource-details">
                        <strong>{folder.name}</strong>
                        <span>{folder.url}</span>
                      </div>

                      <span className="pending-status">Not synced</span>

                      <button
                        className="icon-button danger"
                        onClick={() => removeFolder(folder.id)}
                        title="Remove location"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  ))
                )}
              </div>
            </div>
          </>
        )}

        {/* USER MANAGEMENT */}
        {tab === "users" && (
          <>
            <header className="admin-header">
              <div>
                <span className="breadcrumb">
                  Workspace / Administration
                </span>
                <h2>
                  {view === "list" ? "User management" : "Create user"}
                </h2>
              </div>

              <span className="admin-status">
                <span className="status-dot" />
                Admin access
              </span>
            </header>

            <div className="admin-content">

              {/* REGISTERED USERS PAGE */}
              {view === "list" && (
                <>
                  <div className="users-page-heading">
                    <div>
                      <h3>Registered users</h3>
                      <p>
                        Manage workspace accounts, roles and access.
                      </p>
                    </div>

                    <button
                      className="primary-button create-user-top"
                      onClick={openCreateUser}
                    >
                      <Plus size={16} />
                      Create user
                    </button>
                  </div>
                    {successMessage && (
                    <p className="success-message">
                        {successMessage}
                    </p>
                    )}
                  <div className="admin-card users-table-card">
                    <div className="list-heading">
                      <div>
                        <h3>All workspace users</h3>
                        <p>Accounts registered in this workspace.</p>
                      </div>

                      <span className="count-badge">{users.length}</span>
                    </div>

                    <div className="users-table">
                      <div className="users-table-header">
                        <span>Email address</span>
                        <span>Role</span>
                        <span>Status</span>
                        <span>Action</span>
                      </div>

                      {isLoadingUsers ? (
                        <div className="empty-list">
                            Loading registered users...
                        </div>
                        ) : listError ? (
                        <div className="empty-list form-error">
                            {listError}
                            <br />
                            <button
                            className="secondary-button"
                            onClick={fetchUsers}
                            >
                            Retry
                            </button>
                        </div>
                        ) : users.length === 0 ? (
                        <div className="empty-list">
                            No users have been created yet.
                            <br />
                            Select Create User to add your first account.
                        </div>
                        ) : (
                        users.map((user) => (
                            <div className="users-table-row" key={user.user_id}>
                            <div className="user-email-cell">
                                <div className="avatar">
                                {user.email.charAt(0).toUpperCase()}
                                </div>
                                <span>{user.email}</span>
                            </div>

                            <span className="role-cell">
                                {user.role === "admin" ? (
                                <span className="role-badge admin-role">
                                    <ShieldCheck size={13} />
                                    Admin
                                </span>
                                ) : (
                                <span className="role-badge user-role">
                                    <UserRound size={13} />
                                    User
                                </span>
                                )}
                            </span>

                            <span className="active-status">
                                {user.is_active ? "Active" : "Inactive"}
                            </span>

                            <span>—</span>
                            </div>
                        ))
                        )}
                    </div>
                  </div>
                </>
              )}

              {/* CREATE USER PAGE */}
              {view === "create" && (
                <>
                  <button
                    className="back-button"
                    onClick={goBackToUsers}
                  >
                    <ArrowLeft size={16} />
                    Back to registered users
                  </button>

                  <div className="section-intro create-page-intro">
                    <h3>Create a new account</h3>
                    <p>
                      Configure the credentials and access level
                      for the new workspace member.
                    </p>
                  </div>

                  <div className="admin-card create-user-card">
                    <div className="card-heading">
                      <div className="card-icon">
                        <UserPlus size={19} />
                      </div>

                      <div>
                        <h3>Account details</h3>
                        <p>
                          Enter the account information below.
                        </p>
                      </div>
                    </div>

                    <form onSubmit={addUser} className="admin-form">
                      <label>Email address</label>
                      <input
                        type="email"
                        value={userEmail}
                        onChange={(e) => setUserEmail(e.target.value)}
                        placeholder="user@company.com"
                        required
                      />

                      <label>Temporary password</label>
                      <input
                        type="password"
                        value={userPassword}
                        onChange={(e) => setUserPassword(e.target.value)}
                        placeholder="Enter temporary password"
                        minLength={12}
                        required
                      />

                      <label>Account role</label>

                      <div className="role-selector">
                        <button
                          type="button"
                          className={`role-option ${
                            userRole === "user" ? "selected" : ""
                          }`}
                          onClick={() => setUserRole("user")}
                        >
                          <UserRound size={19} />

                          <span>
                            <strong>Standard user</strong>
                            <small>
                              Access to the chatbot and conversations.
                            </small>
                          </span>

                          <span className="role-radio">
                            {userRole === "user" ? "●" : "○"}
                          </span>
                        </button>

                        <button
                          type="button"
                          className={`role-option ${
                            userRole === "admin" ? "selected" : ""
                          }`}
                          onClick={() => setUserRole("admin")}
                        >
                          <ShieldCheck size={19} />

                          <span>
                            <strong>Administrator</strong>
                            <small>
                              Chat access and administrative controls.
                            </small>
                          </span>

                          <span className="role-radio">
                            {userRole === "admin" ? "●" : "○"}
                          </span>
                        </button>
                      </div>

                      {error && (
                        <p className="form-error">{error}</p>
                      )}

                      <div className="create-user-actions">
                        <button
                          type="button"
                          className="secondary-button"
                          onClick={goBackToUsers}
                        >
                          Cancel
                        </button>

                        <button
                            type="submit"
                            className="primary-button"
                            disabled={isSubmitting}
                            >
                            <Plus size={16} />
                            {isSubmitting ? "Creating..." : "Create user"}
                        </button>
                      </div>
                    </form>
                  </div>
                </>
              )}
            </div>
          </>
        )}

        {/* ADMIN CHAT */}
        <div
            className={`admin-chat-wrapper ${
                tab === "chat" ? "visible" : "hidden"
            }`}
            >
            <Chat
                onLogout={onLogout}
                onBackToAdmin={() => setTab("users")}
            />
        </div>
      </main>
    </div>
  );
}

export default Admin;
