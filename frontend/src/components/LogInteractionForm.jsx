import { useDispatch, useSelector } from "react-redux";
import {
  setField,
  addMaterial,
  addSample,
  submitInteraction,
  resetForm,
} from "../store/slices/interactionSlice";

const MATERIAL_OPTIONS = [
  "Product X Efficacy Data Brochure",
  "Product X Safety Profile One-Pager",
  "Latest Clinical Trial Results Summary",
];
const SAMPLE_OPTIONS = ["Product X Starter Sample Pack", "Product X 30-day Trial Pack"];

export default function LogInteractionForm() {
  const dispatch = useDispatch();
  const s = useSelector((state) => state.interaction);

  const update = (field) => (e) => dispatch(setField({ field, value: e.target.value }));

  const handleSubmit = (e) => {
    e.preventDefault();
    dispatch(submitInteraction());
  };

  return (
    <form className="panel" onSubmit={handleSubmit}>
      <h2 className="panel-title">Interaction Details</h2>

      {s.status === "saved" && (
        <div className="status-banner saved">Interaction logged successfully.</div>
      )}
      {s.status === "error" && <div className="status-banner error">{s.error}</div>}

      <div className="field-row">
        <div className="field">
          <label>HCP Name</label>
          <input
            type="text"
            placeholder="Search or select HCP..."
            value={s.hcpName}
            onChange={update("hcpName")}
            required
          />
        </div>
        <div className="field">
          <label>Interaction Type</label>
          <select value={s.interactionType} onChange={update("interactionType")}>
            <option>Meeting</option>
            <option>Call</option>
            <option>Email</option>
            <option>Conference</option>
          </select>
        </div>
      </div>

      <div className="field-row">
        <div className="field">
          <label>Date</label>
          <input type="date" value={s.date} onChange={update("date")} />
        </div>
        <div className="field">
          <label>Time</label>
          <input type="time" value={s.time} onChange={update("time")} />
        </div>
      </div>

      <div className="field">
        <label>Attendees</label>
        <input
          type="text"
          placeholder="Enter names or search..."
          value={s.attendees}
          onChange={update("attendees")}
        />
      </div>

      <div className="field">
        <label>Topics Discussed</label>
        <textarea
          placeholder="Enter key discussion points..."
          value={s.topicsDiscussed}
          onChange={update("topicsDiscussed")}
        />
      </div>

      <div className="field">
        <label>Materials Shared / Samples Distributed</label>
        <div className="btn-row" style={{ marginBottom: 6 }}>
          <span style={{ fontSize: 13, color: "var(--text-muted)" }}>Materials Shared</span>
          <select onChange={(e) => e.target.value && dispatch(addMaterial(e.target.value))} defaultValue="">
            <option value="" disabled>+ Search/Add</option>
            {MATERIAL_OPTIONS.map((m) => (
              <option key={m} value={m}>{m}</option>
            ))}
          </select>
        </div>
        <div className="chip-row">
          {s.materialsShared.length === 0 && (
            <span style={{ fontSize: 12.5, color: "var(--text-muted)" }}>No materials added.</span>
          )}
          {s.materialsShared.map((m) => (
            <span key={m} className="chip">{m}</span>
          ))}
        </div>

        <div className="btn-row" style={{ marginTop: 14, marginBottom: 6 }}>
          <span style={{ fontSize: 13, color: "var(--text-muted)" }}>Samples Distributed</span>
          <select onChange={(e) => e.target.value && dispatch(addSample(e.target.value))} defaultValue="">
            <option value="" disabled>+ Add Sample</option>
            {SAMPLE_OPTIONS.map((m) => (
              <option key={m} value={m}>{m}</option>
            ))}
          </select>
        </div>
        <div className="chip-row">
          {s.samplesDistributed.length === 0 && (
            <span style={{ fontSize: 12.5, color: "var(--text-muted)" }}>No samples added.</span>
          )}
          {s.samplesDistributed.map((m) => (
            <span key={m} className="chip">{m}</span>
          ))}
        </div>
      </div>

      <div className="field">
        <label>Observed / Inferred HCP Sentiment</label>
        <div className="sentiment-row">
          {["Positive", "Neutral", "Negative"].map((opt) => (
            <label key={opt} className="sentiment-option">
              <input
                type="radio"
                name="sentiment"
                checked={s.sentiment === opt}
                onChange={() => dispatch(setField({ field: "sentiment", value: opt }))}
              />
              {opt}
            </label>
          ))}
        </div>
      </div>

      <div className="field">
        <label>Outcomes</label>
        <textarea
          placeholder="Key outcomes or agreements..."
          value={s.outcomes}
          onChange={update("outcomes")}
        />
      </div>

      <div className="field">
        <label>Follow-up Actions</label>
        <textarea
          placeholder="Enter next steps or tasks..."
          value={s.followUpActions}
          onChange={update("followUpActions")}
        />
      </div>

      {s.suggestedFollowUps.length > 0 && (
        <div className="suggested-followups">
          <strong>AI Suggested Follow-ups:</strong>
          {s.suggestedFollowUps.map((f, i) => (
            <a key={i} href="#!" onClick={(e) => e.preventDefault()}>• {f}</a>
          ))}
        </div>
      )}

      <div className="btn-row" style={{ marginTop: 20 }}>
        <button type="button" className="btn" onClick={() => dispatch(resetForm())}>
          Clear
        </button>
        <button type="submit" className="btn btn-primary" disabled={s.status === "saving"}>
          {s.status === "saving" ? "Saving..." : "Save Interaction"}
        </button>
      </div>
    </form>
  );
}
