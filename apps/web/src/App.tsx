import { useMemo, useState } from "react";

type Prospect = {
  id: string;
  company_name: string;
  contact_name?: string | null;
  role?: string | null;
  source_name: string;
  source_url: string;
  evidence: string;
  fit_rationale: string;
  intent_score: number;
  outreach_draft: string;
  status: "pending" | "approved" | "rejected";
};

const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export default function App() {
  const [workspaceId, setWorkspaceId] = useState("");
  const [workspaceName, setWorkspaceName] = useState("");
  const [website, setWebsite] = useState("");
  const [description, setDescription] = useState("");
  const [offerings, setOfferings] = useState("");
  const [idealCustomer, setIdealCustomer] = useState("");
  const [valueProposition, setValueProposition] = useState("");
  const [geography, setGeography] = useState("");
  const [prospects, setProspects] = useState<Prospect[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("Create a workspace to begin.");
  const current = useMemo(() => prospects.find((p) => p.id === selected) ?? null, [prospects, selected]);

  async function createWorkspace(event: React.FormEvent) {
    event.preventDefault();
    setBusy(true);
    try {
      const response = await fetch(`${API}/api/v1/workspaces`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: workspaceName, website: website || null, description, offerings, ideal_customer: idealCustomer, value_proposition: valueProposition, geography }),
      });
      if (!response.ok) throw new Error(await response.text());
      const data = await response.json();
      setWorkspaceId(data.id);
      setNotice("Workspace created. Connect an authorized discovery source or add a test prospect through the API.");
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Could not create workspace. Is the API running?");
    } finally { setBusy(false); }
  }

  async function loadProspects() {
    if (!workspaceId) return;
    setBusy(true);
    try {
      const response = await fetch(`${API}/api/v1/workspaces/${workspaceId}/prospects`);
      if (!response.ok) throw new Error(await response.text());
      const data = await response.json();
      setProspects(data);
      setSelected(data[0]?.id ?? null);
      setNotice(`${data.length} prospects loaded.`);
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Could not load prospects.");
    } finally { setBusy(false); }
  }

  async function decide(decision: "approved" | "rejected") {
    if (!current || !workspaceId) return;
    setBusy(true);
    try {
      const response = await fetch(`${API}/api/v1/workspaces/${workspaceId}/prospects/${current.id}/decision`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ decision }),
      });
      if (!response.ok) throw new Error(await response.text());
      const data = await response.json();
      setProspects((items) => items.map((p) => p.id === current.id ? data.prospect : p));
      setNotice(decision === "approved" ? "Approved. No message was sent." : "Prospect rejected.");
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Decision could not be saved.");
    } finally { setBusy(false); }
  }

  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">S</span><span>signalreach</span></div>
        <div className="side-label">WORKSPACE</div>
        <div className="workspace-chip">{workspaceName || "No workspace selected"}</div>
        <nav><a className="active">Prospect inbox <span>{prospects.filter(p => p.status === "pending").length}</span></a><a>Business profile</a><a>Discovery sources</a><a>Performance</a></nav>
        <div className="sidebar-bottom"><div className="status-dot" /> Human approval required</div>
      </aside>
      <section className="main">
        <header className="topbar"><div><div className="eyebrow">CUSTOMER ACQUISITION</div><h1>Prospect inbox</h1></div><div className="avatar">SR</div></header>
        <div className="notice">{notice}</div>
        {!workspaceId ? (
          <section className="setup-card">
            <div className="eyebrow">GET STARTED</div><h2>Give SignalReach a business to understand.</h2>
            <p>Tell SignalReach what you sell and who benefits. This profile becomes the basis for prospect discovery and qualification.</p>
            <form onSubmit={createWorkspace}>
              <label>Business name<input required minLength={2} value={workspaceName} onChange={e => setWorkspaceName(e.target.value)} placeholder="e.g. Northstar Industrial" /></label>
              <label>Website<input type="url" value={website} onChange={e => setWebsite(e.target.value)} placeholder="https://yourbusiness.com" /></label>
              <label>What does your business do?<textarea value={description} onChange={e => setDescription(e.target.value)} placeholder="Describe the business and the problems it solves." /></label>
              <label>Products or services<textarea value={offerings} onChange={e => setOfferings(e.target.value)} placeholder="List your main products or services." /></label>
              <label>Ideal customers<textarea value={idealCustomer} onChange={e => setIdealCustomer(e.target.value)} placeholder="Describe the companies or people most likely to buy." /></label>
              <label>Why should customers choose you?<textarea value={valueProposition} onChange={e => setValueProposition(e.target.value)} placeholder="Your differentiators, outcomes, or proof points." /></label>
              <label>Target geography<input value={geography} onChange={e => setGeography(e.target.value)} placeholder="e.g. Ontario, Canada" /></label>
              <button disabled={busy}>{busy ? "Creating..." : "Create workspace"} <span>→</span></button>
            </form>
          </section>
        ) : (
          <>
            <div className="metrics"><div><span>DISCOVERED</span><strong>{prospects.length}</strong></div><div><span>AWAITING REVIEW</span><strong>{prospects.filter(p => p.status === "pending").length}</strong></div><div><span>APPROVED</span><strong>{prospects.filter(p => p.status === "approved").length}</strong></div><div><span>REJECTED</span><strong>{prospects.filter(p => p.status === "rejected").length}</strong></div></div>
            <div className="inbox-heading"><div><h2>Qualified prospects</h2><p>Evidence-led opportunities, ready for your review.</p></div><button className="secondary" onClick={loadProspects} disabled={busy}>Refresh prospects</button></div>
            <div className="inbox">
              <div className="prospect-list">
                {prospects.length === 0 ? <div className="empty">No prospects yet.<br/><small>Discovery connectors have not been configured.</small></div> : prospects.map(p => <button className={selected === p.id ? "prospect selected" : "prospect"} key={p.id} onClick={() => setSelected(p.id)}><div className="prospect-top"><strong>{p.company_name}</strong><span className={`score ${p.intent_score >= 75 ? "high" : ""}`}>{p.intent_score}</span></div><span>{p.contact_name || "Contact not identified"}</span><small>{p.source_name} · {p.status}</small></button>)}
              </div>
              <div className="detail">
                {current ? <><div className="detail-top"><div><div className="eyebrow">PROSPECT EVIDENCE</div><h2>{current.company_name}</h2><p>{current.contact_name || "No named contact"} {current.role ? `· ${current.role}` : ""}</p></div><div className="score large">{current.intent_score}<small>/100</small></div></div><section><h3>Why this prospect</h3><p>{current.fit_rationale}</p></section><section><h3>Buying signal</h3><p>{current.evidence}</p><a href={current.source_url} target="_blank" rel="noreferrer">View source ↗</a></section><section><h3>Personalized outreach draft</h3><div className="draft">{current.outreach_draft}</div></section>{current.status === "pending" ? <div className="actions"><button className="approve" disabled={busy} onClick={() => decide("approved")}>Approve draft</button><button className="reject" disabled={busy} onClick={() => decide("rejected")}>Reject</button></div> : <div className="decision">Decision recorded: {current.status}. No message has been sent.</div>}</> : <div className="empty">Select a prospect to review its evidence and draft.</div>}
              </div>
            </div>
          </>
        )}
        <footer>SignalReach · Evidence before outreach · You remain in control</footer>
      </section>
    </main>
  );
}
