import AnalyzeCall from "./pages/AnalyzeCall";
import CallDetails from "./pages/CallDetails";
import { useEffect, useState } from "react";
import {
  ShieldCheck, LayoutDashboard, PhoneCall, ChartNoAxesCombined,
  Settings, Search, Bell, ArrowUpRight,
  AlertTriangle, CheckCircle2, Clock3, Activity,
  ChevronRight, Menu, ShieldAlert, RefreshCw, FilePlus
} from "lucide-react";

import { getCallHistory } from "./services/api";
import "./App.css";

const initialDistribution = [
  { name: "Critical", value: 0, color: "#f87171" },
  { name: "High", value: 0, color: "#fb923c" },
  { name: "Medium", value: 0, color: "#facc15" },
  { name: "Low", value: 0, color: "#34d399" },
];

function App() {
  const [calls, setCalls] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [activeNav, setActiveNav] = useState("Overview");
  const [search, setSearch] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [selectedCallId, setSelectedCallId] = useState(null);
  const loadCalls = async () => {
    try {
      setError("");
      const data = await getCallHistory(100);
      setCalls(data.calls || []);
    } catch {
      setError("Unable to connect to the VoxGuard API.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCalls();
  }, []);

  const totalCalls = calls.length;
  const flaggedCalls = calls.filter(c => c.status === "flagged").length;
  const reviewCalls = calls.filter(c => c.status === "review_required").length;
  const cleanCalls = calls.filter(c => c.status === "clean").length;

  const distribution = initialDistribution.map(item => ({
    ...item,
    value: calls.filter(c => c.risk_level === item.name.toLowerCase()).length,
  }));

  const filteredCalls = calls.filter(call =>
    call.call_id.toLowerCase().includes(search.toLowerCase())
  );

  const navigation = [
  { name: "Overview", icon: LayoutDashboard },
  { name: "Analyze Call", icon: FilePlus },
  { name: "Call Monitoring", icon: PhoneCall },
  { name: "Risk Analytics", icon: ChartNoAxesCombined },
];

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon"><ShieldCheck size={23} /></div>
          <div>
            <h2>voxguard<span>.ai</span></h2>
            <p>SAFETY INTELLIGENCE</p>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>
        <nav>
          {navigation.map(item => (
            <button
              key={item.name}
              className={`nav-item ${activeNav === item.name ? "active" : ""}`}
              onClick={() => {
                setActiveNav(item.name);
                setSelectedCallId(null);
                setSidebarOpen(false);
              }}
            >
              <item.icon size={18} />
              <span>{item.name}</span>
              {item.name === "Call Monitoring" && (
                <span className="nav-count">{totalCalls}</span>
              )}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="security-card">
            <ShieldCheck size={21} />
            <h4>Protection active</h4>
            <p>Safety monitoring engine is operational.</p>
            <div className="online-status"><span /> All systems operational</div>
          </div>
          <button className="nav-item">
            <Settings size={18} /><span>Settings</span>
          </button>
          <div className="profile">
            <div className="avatar">VG</div>
            <div><strong>VoxGuard Admin</strong><small>Administrator</small></div>
          </div>
        </div>
      </aside>

      {sidebarOpen && (
        <div className="sidebar-overlay" onClick={() => setSidebarOpen(false)} />
      )}

      <main className="main-content">
        <header className="topbar">
          <button className="menu-button" onClick={() => setSidebarOpen(!sidebarOpen)}>
            <Menu size={21} />
          </button>
          <div className="breadcrumb">Workspace <ChevronRight size={14} /> <strong>{activeNav}</strong></div>
          <div className="topbar-right">
            <div className="system-indicator"><span /> API Connected</div>
            <button className="icon-button" aria-label="Notifications"><Bell size={19} /></button>
            <div className="top-avatar">VG</div>
          </div>
        </header>

        <div className="page-content">
          {selectedCallId ? (
              <CallDetails
                callId={selectedCallId}
                onBack={() => setSelectedCallId(null)}
              />
          ) : activeNav === "Overview" ? (
            <>
              <section className="welcome-section">
                <div>
                  <div className="eyebrow"><Activity size={14} /> AI SAFETY INTELLIGENCE</div>
                  <h1>Security Overview</h1>
                  <p>Monitor voice agent behavior, detect policy violations, and maintain compliance.</p>
                </div>
                <button className="refresh-button" onClick={loadCalls}>
                  <RefreshCw size={16} /> Refresh data
                </button>
              </section>

              {error && <div className="error-banner">{error} Check that the backend is running.</div>}

              <section className="stats-grid">
                <StatCard title="Total Calls Analyzed" value={loading ? "â€”" : totalCalls} icon={PhoneCall} color="blue" trend="Saved call records" />
                <StatCard title="Flagged Calls" value={loading ? "â€”" : flaggedCalls} icon={ShieldAlert} color="red" trend="Confirmed violations" />
                <StatCard title="Review Required" value={loading ? "â€”" : reviewCalls} icon={AlertTriangle} color="orange" trend="Potential findings" />
                <StatCard title="Clean Calls" value={loading ? "â€”" : cleanCalls} icon={CheckCircle2} color="green" trend="No detected violations" />
              </section>


<section className="operations-grid">
  {/* Priority Review Queue */}
  <div className="panel priority-panel">
    <div className="panel-heading">
      <div>
        <div className="section-kicker">01 / NEEDS ATTENTION</div>
        <h3>Priority review queue</h3>
        <p>Calls requiring investigation or human review</p>
      </div>
      <span className="queue-total">
        {calls.filter(
          c => c.status === "flagged" || c.status === "review_required"
        ).length} OPEN
      </span>
    </div>

    {calls.filter(
      c => c.status === "flagged" || c.status === "review_required"
    ).length === 0 ? (
      <div className="queue-empty">
        <ShieldCheck size={23} />
        <strong>No calls need attention</strong>
        <span>New findings will appear here.</span>
      </div>
    ) : (
      <div className="priority-list">
        {calls
          .filter(
            c => c.status === "flagged" || c.status === "review_required"
          )
          .sort((a, b) => b.risk_score - a.risk_score)
          .slice(0, 5)
          .map((call, index) => (
            <div className="priority-item" key={call.call_id}>
              <span className="priority-index">
                {String(index + 1).padStart(2, "0")}
              </span>

              <div className="priority-main">
                <strong>{call.call_id}</strong>
                <span>
                  {call.total_violations} violation(s) Â·{" "}
                  {new Date(call.created_at).toLocaleString()}
                </span>
              </div>

              <div className="priority-score">
                <strong>{call.risk_score}</strong>
                <span>{call.risk_level}</span>
              </div>
            </div>
          ))}
      </div>
    )}
  </div>

  {/* Risk Profile */}
  <div className="panel risk-panel">
    <div className="section-kicker">02 / RISK PROFILE</div>
    <h3>Saved call distribution</h3>
    <p className="panel-description">
      Classification of analyzed calls currently in your database
    </p>

    <div className="risk-bars">
      {distribution.map(item => {
        const percentage = totalCalls
          ? (item.value / totalCalls) * 100
          : 0;

        return (
          <div className="risk-bar-row" key={item.name}>
            <div className="risk-bar-label">
              <span>
                <i style={{ background: item.color }} />
                {item.name}
              </span>
              <strong>{item.value}</strong>
            </div>

            <div className="risk-bar-track">
              <div
                className="risk-bar-fill"
                style={{
                  width: `${percentage}%`,
                  background: item.color
                }}
              />
            </div>
          </div>
        );
      })}
    </div>

    <div className="risk-panel-footer">
      <span>{totalCalls} saved call(s)</span>
      <span>Live database summary</span>
    </div>
  </div>
</section>


              <section className="panel calls-panel">
                <div className="panel-heading calls-heading">
                  <div><h3>Recent Calls</h3><p>Latest analyzed voice interactions</p></div>
                  <button className="text-button" onClick={() => setActiveNav("Call Monitoring")}>View all <ArrowUpRight size={15} /></button>
                </div>
                <CallTable
                    calls={calls.slice(0, 6)}
                    loading={loading}
                    onCallSelect={setSelectedCallId}
                />
              </section>
            </>
          ) : activeNav === "Call Monitoring" ? (
            <>
              <section className="welcome-section">
                <div><div className="eyebrow"><PhoneCall size={14} /> INTERACTION MONITORING</div><h1>Call Monitoring</h1><p>Review analyzed calls and inspect safety assessments.</p></div>
                <button className="refresh-button" onClick={loadCalls}><RefreshCw size={16} /> Refresh</button>
              </section>
              <div className="panel calls-panel">
                <div className="table-toolbar">
                  <h3>Call History <span className="muted-count">{totalCalls}</span></h3>
                  <div className="search-box"><Search size={16} /><input placeholder="Search call ID..." value={search} onChange={e => setSearch(e.target.value)} /></div>
                </div>
                <CallTable
                  calls={filteredCalls}
                  loading={loading}
                  onCallSelect={setSelectedCallId}
                />
              </div>
            </>
          ) : activeNav === "Analyze Call" ? (
  <AnalyzeCall
    onBack={() => setActiveNav("Overview")}
    onAnalyzed={async (callId) => {
      await loadCalls();
      setSelectedCallId(callId);
    }}
  />
) : (
  <>
    <section className="welcome-section">
                <div><div className="eyebrow"><ChartNoAxesCombined size={14} /> COMPLIANCE INSIGHTS</div><h1>Risk Analytics</h1><p>Understand the distribution of detected risks across saved calls.</p></div>
                <button className="refresh-button" onClick={loadCalls}><RefreshCw size={16} /> Refresh</button>
              </section>
              <section className="stats-grid">
                <StatCard title="Total Calls" value={totalCalls} icon={PhoneCall} color="blue" trend="Saved records" />
                <StatCard title="Flagged" value={flaggedCalls} icon={ShieldAlert} color="red" trend="Confirmed violations" />
                <StatCard title="Review Required" value={reviewCalls} icon={Clock3} color="orange" trend="Potential findings" />
                <StatCard title="Clean" value={cleanCalls} icon={CheckCircle2} color="green" trend="No detected violations" />
              </section>
              <section className="panel distribution-panel analytics-distribution">
                <div className="panel-heading"><div><h3>Risk Level Distribution</h3><p>Based on saved call records</p></div></div>
                <div className="legend analytics-legend">
                  {distribution.map(item => (
                    <div key={item.name}><span style={{ background: item.color }} />{item.name}<strong>{item.value}</strong></div>
                  ))}
                </div>
              </section>
            </>
          )}
          <footer className="footer"><span>Â© 2026 VoxGuard AI</span><span><ShieldCheck size={13} /> Enterprise Voice Safety Platform</span></footer>
        </div>
      </main>
    </div>
  );
}

function StatCard({ title, value, icon: Icon, color, trend }) {
  return (
    <div className="stat-card">
      <div className="stat-top"><span>{title}</span><div className={`stat-icon ${color}`}><Icon size={19} /></div></div>
      <div className="stat-value">{value}</div>
      <div className="stat-caption">{trend}</div>
    </div>
  );
}

function CallTable({ calls, loading, onCallSelect }) {
  if (loading) return <div className="empty-state">Loading call history...</div>;
  if (!calls.length) return <div className="empty-state">No calls found. Analyze a transcript using the API to see records here.</div>;

  return (
    <div className="table-scroll">
      <table>
        <thead><tr><th>CALL ID</th><th>STATUS</th><th>RISK LEVEL</th><th>RISK SCORE</th><th>VIOLATIONS</th><th>TIME</th></tr></thead>
        <tbody>
          {calls.map(call => (
            <tr key={call.call_id}>
              <td>
                <button
                  className="call-id call-id-button"
                  onClick={() => onCallSelect(call.call_id)}
                  >
                  {call.call_id}
                </button>
              </td>
              <td><StatusBadge status={call.status} /></td>
              <td><span className={`risk-text ${call.risk_level}`}>{call.risk_level}</span></td>
              <td><strong>{call.risk_score}/100</strong></td>
              <td>{call.total_violations}</td>
              <td className="time-cell">{new Date(call.created_at).toLocaleString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function StatusBadge({ status }) {
  const config = {
    flagged: ["Flagged", "red"],
    review_required: ["Review required", "orange"],
    clean: ["Clean", "green"],
  };
  const [label, color] = config[status] || [status, "gray"];
  return <span className={`status-badge ${color}`}>{label}</span>;
}

export default App;
