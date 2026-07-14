import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { sendChatMessage } from "../../api/client";

const initialState = {
  sessionId: `session-${Date.now()}`,
  messages: [
    {
      role: "assistant",
      content:
        'Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure") or ask for help.',
    },
  ],
  status: "idle", // idle | thinking | error
  lastInteraction: null,
};

export const sendMessage = createAsyncThunk(
  "chat/sendMessage",
  async (message, { getState, rejectWithValue }) => {
    const { sessionId } = getState().chat;
    try {
      const { data } = await sendChatMessage(message, sessionId);
      return data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || "The assistant is unavailable right now.");
    }
  }
);

const chatSlice = createSlice({
  name: "chat",
  initialState,
  reducers: {
    userMessageAdded(state, action) {
      state.messages.push({ role: "user", content: action.payload });
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state) => {
        state.status = "thinking";
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.status = "idle";
        state.messages.push({ role: "assistant", content: action.payload.reply });
        state.lastInteraction = action.payload.interaction || null;
      })
      .addCase(sendMessage.rejected, (state, action) => {
        state.status = "error";
        state.messages.push({ role: "assistant", content: `⚠️ ${action.payload}` });
      });
  },
});

export const { userMessageAdded } = chatSlice.actions;
export default chatSlice.reducer;
