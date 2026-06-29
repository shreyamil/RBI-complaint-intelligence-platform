import React, { useState } from "react";
import { api, PredictResult } from "../api";

interface Props { onDataChanged: () => void; }

export default function Upload({ onDataChanged }: Props) {
  const [file, setFile] = useState<File | null>(null);
  const [uploadMsg, setUploadMsg] = useState<string>("");
  const [text, setText] = useState("");
  const [result, setResult] = useState<PredictResult | null>(null);

  const handleUpload = async () => {
    if (!file) return;
    setUploadMsg("Uploading...");
    try {
      const res = await api.uploadCSV(file);
      const skippedNote = res.rows_skipped ? ` (${res.rows_skipped} row(s) skipped)` : "";
      setUploadMsg(`${res.message}: ${res.rows_ingested} rows ingested${skippedNote}. Opening dashboard...`);
      setTimeout(onDataChanged, 800);
    } catch (e: any) {
      setUploadMsg(`Upload failed: ${e.message}`);
    }
  };

  const handleLoadSample = async () => {
    setUploadMsg("Loading bundled sample dataset...");
    try {
      const res = await api.loadSample();
      setUploadMsg(`${res.message}: ${res.rows_ingested} rows ingested. Opening dashboard...`);
      setTimeout(onDataChanged, 800);
    } catch (e: any) {
      setUploadMsg(`Load sample failed: ${e.message}`);
    }
  };

  const handleReset = async () => {
    if (!window.confirm("This will permanently delete all complaints, alerts, forecasts, and recommendations. Continue?")) return;
    setUploadMsg("Clearing all data...");
    try {
      await api.resetData();
      setUploadMsg("All data cleared. Upload a CSV or load the sample dataset to begin.");
    } catch (e: any) {
      setUploadMsg(`Reset failed: ${e.message}`);
    }
  };

  const handlePredict = async () => {
    if (!text.trim()) return;
    const res = await api.predictCategory(text);
    setResult(res);
  };

  return (
    <div>
      <div className="panel">
        <h3>Bulk Upload (CSV)</h3>
        <p style={{ fontSize: 13 }}>
          Only <code>complaint_text</code> is required. Optional columns: complaint_id, complaint_date, product, region, resolution_status.
        </p>
        <div className="upload-box">
          <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files?.[0] || null)} />
          <button className="primary" onClick={handleUpload}>Upload</button>
        </div>

        <p style={{ fontSize: 13, marginTop: 16 }}>No data of your own yet? Try the bundled demo dataset instead:</p>
        <button className="primary" onClick={handleLoadSample}>Load Sample Dataset</button>
        {" "}
        <button onClick={handleReset} style={{ marginLeft: 8 }}>Clear All Data</button>

        {uploadMsg && <div className="msg">{uploadMsg}</div>}
      </div>

      <div className="panel">
        <h3>Classify a Single Complaint</h3>
        <textarea
          rows={4}
          style={{ width: "100%" }}
          placeholder="Paste complaint text here..."
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <div style={{ marginTop: 10 }}>
          <button className="primary" onClick={handlePredict}>Predict</button>
        </div>
        {result && (
          <div className="msg">
            <strong>Category:</strong> {result.category} &nbsp;
            <strong>Confidence:</strong> {(result.confidence * 100).toFixed(1)}% &nbsp;
            <strong>Sentiment:</strong> {result.sentiment}
          </div>
        )}
      </div>
    </div>
  );
}
