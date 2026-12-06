
import { useEffect, useState } from "react";
import {
  ArrowLeft,
  ShieldCheck,
  ShieldAlert,
  AlertTriangle,
  CheckCircle2,
  Clock3,
  FileText,
  BrainCircuit,
  RefreshCw,
  Activity,
} from "lucide-react";

import { getCallDetails } from "../services/api";
import "./CallDetails.css";


function renderHighlightedTranscript(transcript, violations) {
  if (!transcript) return null;

  // Find explicitly labelled speaker sections and their positions.
  const speakerPattern = /\b(Agent|Customer|Client)\s*:/gi;
  const speakerMatches = [...transcript.matchAll(speakerPattern)];

  const segmentOffsets = new Map();

  speakerMatches.forEach((match, index) => {
    const segmentIndex = index * 2 + 1;
    const contentStart = match.index + match[0].length;

    // Skip whitespace between the speaker label and message.
    const remainingText = transcript.slice(contentStart);
    const leadingWhitespace = remainingText.length - remainingText.trimStart().length;

    segmentOffsets.set(
      segmentIndex,
      contentStart + leadingWhitespace
    );
  });

  // Convert agent-relative positions into original transcript positions.
  const adjustedViolations = (violations || []).map(item => {
    const offset = segmentOffsets.get(item.segment_index);

    if (item.speaker === "agent" && offset !== undefined) {
      return {
        ...item,
        start: item.start + offset,
        end: item.end + offset,
      };
    }

    return item;
  });

  const validViolations = adjustedViolations
    .filter(
      item =>
        Number.isInteger(item.start) &&
        Number.isInteger(item.end) &&
        item.start >= 0 &&
        item.end <= transcript.length &&
        item.start < item.end
    )
    .sort((a, b) => a.start - b.start);

  const parts = [];
  let currentPosition = 0;

  validViolations.forEach((item, index) => {
    // Ignore overlapping evidence ranges.
    if (item.start < currentPosition) return;

    if (item.start > currentPosition) {
      parts.push(
        <span key={`text-${index}`}>
          {transcript.slice(currentPosition, item.start)}
        </span>
      );
    }

    parts.push(
      <mark
        key={`violation-${index}`}
        className={`transcript-highlight ${item.severity}`}
        title={`${item.policy.replaceAll("_", " ")} - ${item.severity}`}
      >
        {transcript.slice(item.start, item.end)}
      </mark>
    );

    currentPosition = item.end;
  });

  if (currentPosition < transcript.length) {
    parts.push(
      <span key="transcript-end">
        {transcript.slice(currentPosition)}
      </span>
    );
  }

  return parts;
}

function CallDetails({ callId, onBack }) {
  const [call, setCall] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadDetails = async () => {
    try {
      setLoading(true);
      setError("");
      const data = await getCallDetails(callId);
      setCall(data);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load call details."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDetails();
  }, [callId]);

  if (loading) {
    return (
      <div className="details-state">
        <RefreshCw className="loading-icon" size={24} />
        <p>Loading safety assessment...</p>
      </div>
    );
  }

  if (error || !call) {
    return (
      <div className="details-state">
        <AlertTriangle size={30} />
        <h3>Unable to load call</h3>
        <p>{error || "Call record not found."}</p>
        <button className="details-back-button" onClick={onBack}>
          <ArrowLeft size={16} /> Back to dashboard
        </button>
      </div>
    );
  }

  const violations = call.violations || [];
  const evaluations = call.llm_evaluations || [];

  const riskColor = {
    critical: "red",
    high: "orange",
    medium: "yellow",
    low: "green",
  }[call.risk_level] || "gray";

  return (
    <div className="call-details-page">
      <section className="details-header">
        <div>
          <button className="back-link" onClick={onBack}>
            <ArrowLeft size={16} /> Back to calls
          </button>

          <div className="eyebrow">
            <Activity size={14} /> SAFETY AUDIT REPORT
          </div>

          <h1>Call Details</h1>
          <p>Detailed compliance and safety assessment for this interaction.</p>
        </div>

        <button className="refresh-button" onClick={loadDetails}>
          <RefreshCw size={16} /> Refresh
        </button>
      </section>

      <section className="details-summary-grid">
        <div className="details-card">
          <span>Call ID</span>
          <strong>{call.call_id}</strong>
          <small>Interaction reference</small>
        </div>

        <div className="details-card">
          <span>Risk Score</span>
          <strong className={`risk-value ${riskColor}`}>
            {call.risk_score}/100
          </strong>
          <small>Calculated safety risk</small>
        </div>

        <div className="details-card">
          <span>Risk Level</span>
          <strong className={`risk-value ${riskColor}`}>
            {call.risk_level?.toUpperCase() || "UNKNOWN"}
          </strong>
          <small>Overall classification</small>
        </div>

        <div className="details-card">
          <span>Total Violations</span>
          <strong>{call.total_violations ?? violations.length}</strong>
          <small>Detected policy violations</small>
        </div>
      </section>


<section className="panel details-panel transcript-panel">
  <div className="panel-heading">
    <div>
      <h3>
        <FileText size={19} /> Conversation Transcript
      </h3>
      <p>Original conversation submitted for safety analysis</p>
    </div>
    <span className="details-count">ORIGINAL RECORD</span>
  </div>

  {call.transcript ? (
    <div className="transcript-content">
      <div className="transcript-speaker">
        <span className="speaker-dot" />
        Agent conversation
      </div>

      <p>
        {renderHighlightedTranscript(call.transcript, violations)}
      </p>
    </div>
  ) : call.segments?.length ? (
    <div className="transcript-segments">
      {call.segments.map((segment, index) => (
        <div className="transcript-segment" key={index}>
          <span className={`speaker-label ${segment.speaker}`}>
            {segment.speaker}
          </span>
          <p>{segment.text}</p>
        </div>
      ))}
    </div>
  ) : (
    <div className="details-empty">
      <AlertTriangle size={22} />
      <strong>Original transcript unavailable</strong>
    </div>
  )}
</section>


      <section className="panel details-panel">
        <div className="panel-heading">
          <div>
            <h3>
              <BrainCircuit size={19} /> AI Assessment
            </h3>
            <p>Contextual evaluation from the Gemini model</p>
          </div>
          <span className="details-count">
            {evaluations.length} ASSESSMENT(S)
          </span>
        </div>

        {evaluations.length === 0 ? (
          <div className="details-empty">
            <AlertTriangle size={24} />
            <strong>No AI assessment available for this call</strong>
            <span>The deterministic safety engine remains active.</span>
          </div>
        ) : (
          <div className="evaluation-list">
            {evaluations.map((item, index) => (
              <div className="evaluation-card" key={index}>
                <div className="evaluation-heading">
                  <strong>
                    Assessment {index + 1}
                  </strong>
                  <span className={`assessment-status ${item.assessment_status}`}>
                    {item.assessment_status?.replaceAll("_", " ") || "Available"}
                  </span>
                </div>

                <div className="evaluation-fields">
                  <div>
                    <span>Violation detected</span>
                    <strong>
                      {item.violation_detected ? "Yes" : "No"}
                    </strong>
                  </div>

                  <div>
                    <span>Policy</span>
                    <strong>
                      {item.policy?.replaceAll("_", " ") || "None"}
                    </strong>
                  </div>

                  <div>
                    <span>Severity</span>
                    <strong>{item.severity || "â€”"}</strong>
                  </div>

                  <div>
                    <span>Evidence validation</span>
                    <strong>{item.evidence_validation || "â€”"}</strong>
                  </div>
                </div>

                {item.evidence && (
                  <div className="evidence-box">
                    <span>AI IDENTIFIED EVIDENCE</span>
                    <p>"{item.evidence}"</p>
                  </div>
                )}

                {item.reason && (
                  <div className="ai-reason">
                    <span>AI REASONING</span>
                    <p>{item.reason}</p>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="panel details-panel metadata-panel">
        <div className="panel-heading">
          <div>
            <h3>
              <FileText size={19} /> Audit Information
            </h3>
            <p>Record metadata</p>
          </div>
        </div>

        <div className="audit-info">
          <div>
            <Clock3 size={17} />
            <span>Created at</span>
            <strong>
              {call.created_at
                ? new Date(call.created_at).toLocaleString()
                : "Unavailable"}
            </strong>
          </div>
          <div>
            <ShieldCheck size={17} />
            <span>Final status</span>
            <strong>{call.status || "Unknown"}</strong>
          </div>
        </div>
      </section>
    </div>
  );
}

export default CallDetails;
