import LogInteractionForm from "./components/LogInteractionForm";
import AIAssistantChat from "./components/AIAssistantChat";

export default function App() {
  return (
    <div className="app-shell">
      <div className="app-header">Log HCP Interaction</div>
      <div className="layout">
        <LogInteractionForm />
        <AIAssistantChat />
      </div>
    </div>
  );
}
