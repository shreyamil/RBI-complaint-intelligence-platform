import React, { useState } from "react";
import Dashboard from "./components/Dashboard";
import Upload from "./components/Upload";

type Tab = "dashboard" | "upload";

export default function App() {
  const [tab, setTab] = useState<Tab>("dashboard");

  return (
    <div>
      <div className="app-header">
        <h1>RBI Complaint Intelligence Platform</h1>
        <p>Mini Version &mdash; Banking Complaint Analytics &amp; Policy Insights</p>
      </div>

      <div className="tabs">
        <button className={tab === "dashboard" ? "active" : ""} onClick={() => setTab("dashboard")}>
          Executive Dashboard
        </button>
        <button className={tab === "upload" ? "active" : ""} onClick={() => setTab("upload")}>
          Upload &amp; Classify
        </button>
      </div>

      <div className="container">
        {tab === "dashboard" ? <Dashboard /> : <Upload onDataChanged={() => setTab("dashboard")} />}
      </div>
    </div>
  );
}
