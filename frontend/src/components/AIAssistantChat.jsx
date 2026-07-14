import { useState, useRef, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { sendMessage, userMessageAdded } from "../store/slices/chatSlice";
import { applyChatInteraction, setSuggestedFollowUps } from "../store/slices/interactionSlice";

export default function AIAssistantChat() {
  const dispatch = useDispatch();
  const { messages, status } = useSelector((state) => state.chat);
  const [draft, setDraft] = useState("");
  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  const handleSend = async (e) => {
    e.preventDefault();
    const text = draft.trim();
    if (!text) return;
    dispatch(userMessageAdded(text));
    setDraft("");
    const result = await dispatch(sendMessage(text));
    if (result.payload?.interaction) {
      dispatch(applyChatInteraction(result.payload.interaction));
    }
    if (result.payload?.suggested_follow_ups?.length) {
      dispatch(setSuggestedFollowUps(result.payload.suggested_follow_ups));
    }
  };

  return (
    <div className="panel chat-panel">
      <div className="chat-header">🤖 AI Assistant</div>
      <div className="chat-subtitle">Log interaction via chat</div>

      <div className="chat-messages" ref={scrollRef}>
        {messages.map((m, i) => (
          <div key={i} className={`chat-bubble ${m.role}`}>
            {m.content}
          </div>
        ))}
        {status === "thinking" && (
          <div className="chat-bubble assistant">Thinking…</div>
        )}
      </div>

      <form className="chat-input-row" onSubmit={handleSend}>
        <input
          type="text"
          placeholder="Describe interaction..."
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
        />
        <button className="btn btn-primary" type="submit" disabled={status === "thinking"}>
          ↑ Log
        </button>
      </form>
    </div>
  );
}
