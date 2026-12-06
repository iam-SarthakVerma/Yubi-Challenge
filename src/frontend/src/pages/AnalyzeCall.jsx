
import { useState } from "react";
import {
  ArrowLeft,
  ShieldCheck,
  FileText,
  AlertTriangle,
  LoaderCircle,
  Sparkles,
} from "lucide-react";

import { analyzeCall } from "../services/api";
import "./AnalyzeCall.css";

function AnalyzeCall({ onBack, onAnalyzed }) {
  const [callId, setCallId] = useState(
    () => `CALL-${Date.now()}`
  );
  const [transcript, setTranscript] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleAnalyze = async (event) => {
    event.preventDefault();

    if (!callId.trim() || !transcript.trim()) {
      setError("Please provide both a Call ID and transcript.");
      return;
    }

    try {
      setLoading(true);
      setError("");

      const result = await analyzeCall({
        call_id: callId.trim(),
        transcript: transcript.trim(),
      });

      onAnalyzed(result.call_id);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Analysis failed. Please check your backend connection."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="analyze-page">
      <section className="welcome-section">
        <div>
          <button className="back-link" onClick={onBack}>
            <ArrowLeft size={16} /> Back to dashboard
          </button>

          <div className="eyebrow">
            <Sparkles size={14} /> SAFETY ANALYSIS ENGINE
          </div>

          <h1>Analyze a Conversation</h1>
          <p>
            Submit a voice agent conversation to detect policy
            violations and evaluate compliance risks.
          </p>
        </div>
      </section>

      <div className="analyze-layout">
        <form className="panel analyze-form" onSubmit={handleAnalyze}>
          <div className="panel-heading">
            <div>
              <h3>
                <FileText size={19} /> Conversation Input
              </h3>
              <p>Provide the interaction you want to audit.</p>
            </div>
            <span className="details-count">NEW ANALYSIS</span>
          </div>

          <div className="analyze-field">
            <label htmlFor="call-id">Call ID</label>
            <input
              id="call-id"
              value={callId}
              onChange={(e) => setCallId(e.target.value)}
              placeholder="Enter a unique call ID"
              maxLength={100}
              required
            />
          </div>

          <div className="analyze-field">
            <div className="field-heading">
              <label htmlFor="transcript">Conversation Transcript</label>
              <span>{transcript.length.toLocaleString()} / 50,000</span>
            </div>

            <textarea
              id="transcript"
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
              placeholder="Paste the voice agent conversation here..."
              maxLength={50000}
              rows={12}
              required
            />
          </div>

          {error && (
            <div className="analyze-error">
              <AlertTriangle size={17} />
              <span>{typeof error === "string" ? error : JSON.stringify(error)}</span>
            </div>
          )}

          <div className="analyze-footer">
            <span>
              <ShieldCheck size={15} />
              Rule-based and AI-powered assessment
            </span>

            <button
              className="refresh-button analyze-submit"
              type="submit"
              disabled={loading}
            >
              {loading ? (
                <>
                  <LoaderCircle className="analyze-spinner" size={17} />
                  Analyzing...
                </>
              ) : (
                <>
                  <ShieldCheck size={17} />
                  Analyze Conversation
                </>
              )}
            </button>
          </div>
        </form>

        <aside className="panel analyze-info">
          <div className="info-icon">
            <ShieldCheck size={23} />
          </div>

          <h3>What VoxGuard checks</h3>
          <p>
            Your conversation is evaluated by multiple safety
            assessment layers.
          </p>

          <div className="check-item">
            <strong>01 — Policy Detection</strong>
            <span>Detect prohibited statements and requests.</span>
          </div>

          <div className="check-item">
            <strong>02 — Contextual Analysis</strong>
            <span>Evaluate conversation context and potential violations.</span>
          </div>

          <div className="check-item">
            <strong>03 — AI Assessment</strong>
            <span>Use Gemini for additional contextual evaluation when available.</span>
          </div>

          <div className="check-item">
            <strong>04 — Risk Scoring</strong>
            <span>Generate a risk score and compliance classification.</span>
          </div>
        </aside>
      </div>
    </div>
  );
}

export default AnalyzeCall;
