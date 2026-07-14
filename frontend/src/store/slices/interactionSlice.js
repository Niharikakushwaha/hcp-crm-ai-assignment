import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { createInteraction } from "../../api/client";

const today = new Date().toISOString().slice(0, 10);
const now = new Date().toTimeString().slice(0, 5);

const initialState = {
  hcpName: "",
  interactionType: "Meeting",
  date: today,
  time: now,
  attendees: "",
  topicsDiscussed: "",
  materialsShared: [],
  samplesDistributed: [],
  sentiment: "Neutral",
  outcomes: "",
  followUpActions: "",
  suggestedFollowUps: [],
  status: "idle", // idle | saving | saved | error
  error: null,
};

export const submitInteraction = createAsyncThunk(
  "interaction/submit",
  async (_, { getState, rejectWithValue }) => {
    const s = getState().interaction;
    try {
      const { data } = await createInteraction({
        hcp_name: s.hcpName,
        interaction_type: s.interactionType,
        date: s.date,
        time: s.time,
        attendees: s.attendees,
        topics_discussed: s.topicsDiscussed,
        materials_shared: s.materialsShared.join(", "),
        samples_distributed: s.samplesDistributed.join(", "),
        sentiment: s.sentiment,
        outcomes: s.outcomes,
        follow_up_actions: s.followUpActions,
        source: "form",
      });
      return data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || "Failed to save interaction");
    }
  }
);

const interactionSlice = createSlice({
  name: "interaction",
  initialState,
  reducers: {
    setField(state, action) {
      const { field, value } = action.payload;
      state[field] = value;
    },
    addMaterial(state, action) {
      if (!state.materialsShared.includes(action.payload)) {
        state.materialsShared.push(action.payload);
      }
    },
    addSample(state, action) {
      if (!state.samplesDistributed.includes(action.payload)) {
        state.samplesDistributed.push(action.payload);
      }
    },
    setSuggestedFollowUps(state, action) {
      state.suggestedFollowUps = action.payload;
    },
    resetForm() {
      return initialState;
    },
    applyChatInteraction(state, action) {
      // Merge every field the AI agent logged via chat back into the form
      const i = action.payload;
      if (!i) return;
      state.hcpName = i.hcp_name || state.hcpName;
      state.interactionType = i.interaction_type || state.interactionType;
      state.date = i.date || state.date;
      state.time = i.time || state.time;
      state.attendees = i.attendees || state.attendees;
      state.topicsDiscussed = i.topics_discussed || state.topicsDiscussed;
      state.sentiment = i.sentiment || state.sentiment;
      state.outcomes = i.outcomes || state.outcomes;
      state.followUpActions = i.follow_up_actions || state.followUpActions;
      if (i.materials_shared) {
        state.materialsShared = i.materials_shared
          .split(",")
          .map((m) => m.trim())
          .filter(Boolean);
      }
      if (i.samples_distributed) {
        state.samplesDistributed = i.samples_distributed
          .split(",")
          .map((m) => m.trim())
          .filter(Boolean);
      }
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(submitInteraction.pending, (state) => {
        state.status = "saving";
        state.error = null;
      })
      .addCase(submitInteraction.fulfilled, (state) => {
        state.status = "saved";
      })
      .addCase(submitInteraction.rejected, (state, action) => {
        state.status = "error";
        state.error = action.payload;
      });
  },
});

export const {
  setField,
  addMaterial,
  addSample,
  setSuggestedFollowUps,
  resetForm,
  applyChatInteraction,
} = interactionSlice.actions;

export default interactionSlice.reducer;