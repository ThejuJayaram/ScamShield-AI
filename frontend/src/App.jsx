
import { useState, useEffect, useCallback } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/api/v1";

function App() {
  // Scanner states
  const [activeTab, setActiveTab] = useState("url");
  const [url, setUrl] = useState("");
  const [message, setMessage] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // History states
  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  // Report states
  const [reportUrl, setReportUrl] = useState("");
  const [reportReason, setReportReason] = useState("");
  const [reportMessage, setReportMessage] = useState("");
  const [reportLoading, setReportLoading] = useState(false);

  // Report management states
  const [reports, setReports] = useState([]);
  const [reportsLoading, setReportsLoading] = useState(false);
  const [updatingReportId, setUpdatingReportId] = useState(null);
  const [reportSearch, setReportSearch] = useState("");
  const [reportStatusFilter, setReportStatusFilter] = useState("All");

  // Admin login states
  const [adminUsername, setAdminUsername] = useState("");
  const [adminPassword, setAdminPassword] = useState("");
  const [adminToken, setAdminToken] = useState(null);
  const [adminMessage, setAdminMessage] = useState("");
  const [loginLoading, setLoginLoading] = useState(false);

  // Fetch scan history
  const fetchHistory = useCallback(async () => {
    setHistoryLoading(true);

    try {
      const response = await fetch(`${API_URL}/history`);

      if (!response.ok) {
        throw new Error("Unable to load scan history.");
      }

      const data = await response.json();
      setHistory(data.history || []);
    } catch (err) {
      console.error("History error:", err);
    } finally {
      setHistoryLoading(false);
    }
  }, []);

  // Fetch suspicious reports
  const fetchReports = useCallback(async () => {
    setReportsLoading(true);

    try {
      const response = await fetch(`${API_URL}/reports`);

      if (!response.ok) {
        throw new Error("Unable to load reports.");
      }

      const data = await response.json();
      setReports(data.reports || []);
    } catch (err) {
      console.error("Reports error:", err);
    } finally {
      setReportsLoading(false);
    }
  }, []);

  // Load dashboard data
  useEffect(() => {
    fetchHistory();
    fetchReports();
  }, [fetchHistory, fetchReports]);

  // Scan URL or message
  const handleScan = async (e) => {
    e.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const endpoint =
        activeTab === "url"
          ? `${API_URL}/scan/url`
          : `${API_URL}/scan/message`;

      const body =
        activeTab === "url"
          ? { url: url.trim() }
          : { message: message.trim() };

      const response = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(body),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Scanning failed. Please check your input."
        );
      }

      setResult({
        ...data,
        scanType: activeTab,
      });

      await fetchHistory();
    } catch (err) {
      setError(err.message || "Unable to connect to the server.");
    } finally {
      setLoading(false);
    }
  };

  // Submit suspicious URL report
  const handleReportSubmit = async (e) => {
    e.preventDefault();

    setReportLoading(true);
    setReportMessage("");

    try {
      const response = await fetch(`${API_URL}/report/url`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          url: reportUrl.trim(),
          reason: reportReason.trim(),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Report submission failed.");
      }

      setReportMessage("Suspicious link reported successfully!");
      setReportUrl("");
      setReportReason("");

      await fetchReports();
    } catch (err) {
      setReportMessage(err.message);
    } finally {
      setReportLoading(false);
    }
  };

  // Admin login
  const handleAdminLogin = async (e) => {
    e.preventDefault();

    setLoginLoading(true);
    setAdminMessage("");

    try {
      const response = await fetch(`${API_URL}/admin/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          username: adminUsername.trim(),
          password: adminPassword,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Invalid admin username or password."
        );
      }

      setAdminToken(data.access_token);
      setAdminPassword("");
      setAdminMessage("Admin login successful!");
    } catch (err) {
      setAdminMessage(err.message);
    } finally {
      setLoginLoading(false);
    }
  };

  // Admin logout
  const handleAdminLogout = () => {
    setAdminToken(null);
    setAdminMessage("You have logged out successfully.");
  };

  // Update report status
  const updateReportStatus = async (reportId, newStatus) => {
    if (!adminToken) {
      setAdminMessage("Please log in as administrator first.");
      return;
    }

    setUpdatingReportId(reportId);

    try {
      const response = await fetch(
        `${API_URL}/reports/${reportId}/status`,
        {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${adminToken}`,
          },
          body: JSON.stringify({
            status: newStatus,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        if (response.status === 401 || response.status === 403) {
          setAdminToken(null);
          throw new Error("Your session expired. Please log in again.");
        }

        throw new Error(data.detail || "Status update failed.");
      }

      setAdminMessage("Report status updated successfully!");
      await fetchReports();
    } catch (err) {
      setAdminMessage(err.message);
    } finally {
      setUpdatingReportId(null);
    }
  };

  // Dashboard calculations
  const totalScans = history.length;

  const phishingCount = history.filter(
    (item) => item.prediction?.toLowerCase() === "phishing"
  ).length;

  const spamCount = history.filter(
    (item) => item.prediction?.toLowerCase() === "spam"
  ).length;

  const receivedCount = reports.filter(
    (item) => item.status === "Received"
  ).length;

  const reviewCount = reports.filter(
    (item) => item.status === "Under Review"
  ).length;

  const confirmedCount = reports.filter(
    (item) => item.status === "Confirmed"
  ).length;

  const rejectedCount = reports.filter(
    (item) => item.status === "Rejected"
  ).length;

  // Search and filter reports
  const filteredReports = reports.filter((report) => {
    const search = reportSearch.trim().toLowerCase();

    const matchesSearch =
      String(report.id).includes(search) ||
      (report.reported_url || "").toLowerCase().includes(search) ||
      (report.reason || "").toLowerCase().includes(search) ||
      (report.status || "").toLowerCase().includes(search);

    const matchesStatus =
      reportStatusFilter === "All" ||
      report.status === reportStatusFilter;

    return matchesSearch && matchesStatus;
  });

  // Helper functions
  const getRiskClass = (risk) => {
    return risk?.toLowerCase().replace(/\s+/g, "-") || "unknown";
  };

  const formatDate = (date) => {
    if (!date) return "N/A";
    return new Date(date).toLocaleString();
  };

  const getProbability = (item) => {
    const probability =
      item.phishing_probability ?? item.spam_probability;

    if (probability === undefined || probability === null) {
      return "N/A";
    }

    return `${Number(probability).toFixed(2)}%`;
  };

  return (
    <div className="app-container">

      {/* Navigation */}
      <nav className="navbar">
        <div className="logo">
          <span>🛡️</span> ScamShield AI
        </div>

        <div className="nav-status">
          <span className="status-dot"></span>
          AI Security Active
        </div>
      </nav>

      {/* Hero */}
      <header className="hero">
        <p className="hero-label">INTELLIGENT CYBERSECURITY</p>

        <h1>
          Stay Safe in the <span>Digital World.</span>
        </h1>

        <p>
          Detect phishing websites and suspicious messages
          using Artificial Intelligence.
        </p>
      </header>

      <main className="main-content">

        {/* Security Dashboard */}
        <section className="dashboard-section">
          <div className="section-heading">
            <div>
              <h2>Security Dashboard</h2>
              <p>Overview of your scanning activity.</p>
            </div>

            <button
              className="refresh-button"
              onClick={() => {
                fetchHistory();
                fetchReports();
              }}
            >
              ↻ Refresh
            </button>
          </div>

          <div className="stats-grid">
            <div className="stat-card">
              <span>📊</span>
              <p>Total Scans</p>
              <h2>{totalScans}</h2>
            </div>

            <div className="stat-card">
              <span>🌐</span>
              <p>Phishing Detected</p>
              <h2>{phishingCount}</h2>
            </div>

            <div className="stat-card">
              <span>🚨</span>
              <p>Spam Detected</p>
              <h2>{spamCount}</h2>
            </div>
          </div>
        </section>

        {/* AI Scanner */}
        <section className="scanner-section">
          <div className="section-heading">
            <div>
              <h2>AI Security Scanner</h2>
              <p>Choose what you want to scan.</p>
            </div>
          </div>

          <div className="scanner-tabs">
            <button
              className={activeTab === "url" ? "active" : ""}
              onClick={() => {
                setActiveTab("url");
                setResult(null);
                setError("");
              }}
            >
              🔗 URL Scanner
            </button>

            <button
              className={activeTab === "message" ? "active" : ""}
              onClick={() => {
                setActiveTab("message");
                setResult(null);
                setError("");
              }}
            >
              ✉️ Message Scanner
            </button>
          </div>

          <form onSubmit={handleScan} className="scanner-form">
            {activeTab === "url" ? (
              <input
                type="url"
                placeholder="Enter website URL (https://example.com)"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                required
              />
            ) : (
              <textarea
                placeholder="Paste your suspicious SMS, WhatsApp or email message here..."
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                required
                rows="5"
              />
            )}

            <button type="submit" disabled={loading}>
              {loading ? "Scanning..." : "🔍 Scan Now"}
            </button>
          </form>

          {error && (
            <div className="error-message">{error}</div>
          )}

          {/* Scan Result and Explainable AI */}
          {result && (
            <div className="result-box">
              <h3>🔍 Scan Result</h3>

              <p>
                <strong>Prediction:</strong> {result.prediction}
              </p>

              <p>
                <strong>Risk Level:</strong>{" "}
                <span className={`risk-badge ${getRiskClass(result.risk_level)}`}>
                  {result.risk_level}
                </span>
              </p>

              <p>
                <strong>
                  {result.scanType === "url"
                    ? "Phishing Probability:"
                    : "Spam Probability:"}
                </strong>{" "}
                {getProbability(result)}
              </p>

              <p>{result.message}</p>

              {/* Explainable AI */}
              <div className="explanation-box">
                <h3>🧠 Why This Result?</h3>

                <p className="explanation-description">
                  ScamShield AI identified the following characteristics
                  during its security analysis:
                </p>

                {Array.isArray(result.explanation) &&
                result.explanation.length > 0 ? (
                  <ul>
                    {result.explanation.map((reason, index) => (
                      <li key={index}>
                        <span className="explanation-icon">⚠️</span>
                        {reason}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p>
                    No explanation details were returned by the server.
                  </p>
                )}

                <p className="explanation-note">
                  Note: These are rule-based warning indicators, not
                  exact explanations of the AI model's internal decision.
                  Always verify suspicious links and messages carefully.
                </p>
              </div>
            </div>
          )}
        </section>

        {/* Scan History */}
        <section className="history-section">
          <div className="section-heading">
            <div>
              <h2>Recent Scan History</h2>
              <p>Your latest security scanning records.</p>
            </div>

            <button
              className="refresh-button"
              onClick={fetchHistory}
            >
              ↻ Refresh
            </button>
          </div>

          {historyLoading ? (
            <p>Loading scan history...</p>
          ) : history.length === 0 ? (
            <p className="empty-history">
              No scan records available yet.
            </p>
          ) : (
            <div className="history-table-wrapper">
              <table className="history-table">
                <thead>
                  <tr>
                    <th>Type</th>
                    <th>Scanned Content</th>
                    <th>Prediction</th>
                    <th>Risk</th>
                    <th>Probability</th>
                    <th>Date</th>
                  </tr>
                </thead>

                <tbody>
                  {history.map((item) => (
                    <tr key={item.id}>
                      <td>{item.scan_type}</td>
                      <td className="content-cell">
                        {item.scanned_content}
                      </td>
                      <td>{item.prediction}</td>
                      <td>
                        <span className={`risk-badge ${getRiskClass(item.risk_level)}`}>
                          {item.risk_level}
                        </span>
                      </td>
                      <td>
                        {item.probability !== null &&
                        item.probability !== undefined
                          ? `${item.probability}%`
                          : "N/A"}
                      </td>
                      <td>{formatDate(item.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        {/* Report Suspicious Link */}
        <section className="report-section">
          <div className="section-heading">
            <div>
              <h2>Report a Suspicious Link</h2>
              <p>Help us identify potentially dangerous websites.</p>
            </div>
          </div>

          <form
            className="report-form"
            onSubmit={handleReportSubmit}
          >
            <input
              type="url"
              placeholder="Enter suspicious website URL"
              value={reportUrl}
              onChange={(e) => setReportUrl(e.target.value)}
              required
            />

            <textarea
              placeholder="Why are you reporting this link?"
              value={reportReason}
              onChange={(e) => setReportReason(e.target.value)}
              rows="3"
            />

            <button type="submit" disabled={reportLoading}>
              {reportLoading ? "Submitting..." : "Submit Report"}
            </button>
          </form>

          {reportMessage && (
            <p className="report-message">{reportMessage}</p>
          )}
        </section>

        {/* Admin Login */}
        <section className="admin-login-section">
          <div className="section-heading">
            <div>
              <h2>🔐 Admin Login</h2>
              <p>
                Secure administrator access to manage suspicious reports.
              </p>
            </div>
          </div>

          {adminToken ? (
            <div className="admin-logged-in">
              <p>✅ Administrator logged in successfully.</p>

              <button
                type="button"
                onClick={handleAdminLogout}
              >
                Logout
              </button>
            </div>
          ) : (
            <form
              className="report-form"
              onSubmit={handleAdminLogin}
            >
              <input
                type="text"
                placeholder="Admin Username"
                value={adminUsername}
                onChange={(e) => setAdminUsername(e.target.value)}
                required
              />

              <input
                type="password"
                placeholder="Admin Password"
                value={adminPassword}
                onChange={(e) => setAdminPassword(e.target.value)}
                required
              />

              <button type="submit" disabled={loginLoading}>
                {loginLoading ? "Logging in..." : "Admin Login"}
              </button>
            </form>
          )}

          {adminMessage && (
            <p className="admin-message">{adminMessage}</p>
          )}
        </section>

        {/* Report Management */}
        <section className="history-section">
          <div className="section-heading">
            <div>
              <h2>Reported Suspicious Links</h2>
              <p>Review submitted suspicious website reports.</p>
            </div>

            <button
              className="refresh-button"
              onClick={fetchReports}
            >
              ↻ Refresh
            </button>
          </div>

          {/* Report Statistics */}
          <div className="stats-grid">
            <div className="stat-card">
              <p>Total Reports</p>
              <h2>{reports.length}</h2>
            </div>

            <div className="stat-card">
              <p>Received</p>
              <h2>{receivedCount}</h2>
            </div>

            <div className="stat-card">
              <p>Under Review</p>
              <h2>{reviewCount}</h2>
            </div>

            <div className="stat-card">
              <p>Confirmed</p>
              <h2>{confirmedCount}</h2>
            </div>

            <div className="stat-card">
              <p>Rejected</p>
              <h2>{rejectedCount}</h2>
            </div>
          </div>

          {/* Filter Reports by Status */}
          <div className="report-filter-container">
            <label htmlFor="reportStatusFilter">
              Filter by Status:
            </label>

            <select
              id="reportStatusFilter"
              value={reportStatusFilter}
              onChange={(e) => setReportStatusFilter(e.target.value)}
            >
              <option value="All">All Reports</option>
              <option value="Received">Received</option>
              <option value="Under Review">Under Review</option>
              <option value="Confirmed">Confirmed</option>
              <option value="Rejected">Rejected</option>
            </select>
          </div>

          {/* Search Reports */}
          <div className="report-search-container">
            <input
              type="text"
              placeholder="🔍 Search by ID, URL, reason or status..."
              value={reportSearch}
              onChange={(e) => setReportSearch(e.target.value)}
            />

            {reportSearch && (
              <button
                type="button"
                onClick={() => setReportSearch("")}
              >
                Clear Search
              </button>
            )}
          </div>

          {reportsLoading ? (
            <p>Loading reports...</p>
          ) : reports.length === 0 ? (
            <p className="empty-history">
              No suspicious links have been reported yet.
            </p>
          ) : filteredReports.length === 0 ? (
            <p className="empty-history">
              No matching reports found.
            </p>
          ) : (
            <div className="history-table-wrapper">
              <table className="history-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Reported URL</th>
                    <th>Reason</th>
                    <th>Status</th>
                    <th>Date</th>
                  </tr>
                </thead>

                <tbody>
                  {filteredReports.map((report) => (
                    <tr key={report.id}>
                      <td>{report.id}</td>

                      <td className="content-cell">
                        {report.reported_url}
                      </td>

                      <td>
                        {report.reason || "No reason provided"}
                      </td>

                      <td>
                        {adminToken ? (
                          <select
                            value={report.status}
                            disabled={updatingReportId === report.id}
                            onChange={(e) =>
                              updateReportStatus(
                                report.id,
                                e.target.value
                              )
                            }
                          >
                            <option value="Received">Received</option>
                            <option value="Under Review">Under Review</option>
                            <option value="Confirmed">Confirmed</option>
                            <option value="Rejected">Rejected</option>
                          </select>
                        ) : (
                          <span className="risk-badge">
                            {report.status}
                          </span>
                        )}
                      </td>

                      <td>{formatDate(report.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {!adminToken && (
            <p className="admin-message">
              Log in as administrator to change report statuses.
            </p>
          )}
        </section>

        {/* Security Features */}
        <section className="features-section">
          <div className="section-heading">
            <div>
              <h2>Our Security Features</h2>
              <p>Intelligent protection for the digital world.</p>
            </div>
          </div>

          <div className="stats-grid">
            <div className="stat-card">
              <span>🌐</span>
              <h3>Phishing Detection</h3>
              <p>AI-powered suspicious URL analysis.</p>
            </div>

            <div className="stat-card">
              <span>✉️</span>
              <h3>Spam Detection</h3>
              <p>Identify suspicious message content.</p>
            </div>

            <div className="stat-card">
              <span>🧠</span>
              <h3>Explainable AI</h3>
              <p>Understand the warning indicators behind scan results.</p>
            </div>

            <div className="stat-card">
              <span>📊</span>
              <h3>Security Monitoring</h3>
              <p>Track scans and reported links.</p>
            </div>
          </div>
        </section>

      </main>

      {/* Footer */}
      <footer>
        ScamShield AI © 2026 | Intelligent Digital Protection
      </footer>

    </div>
  );
}

export default App;
