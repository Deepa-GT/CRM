import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../services/api';

export const sendChatMessage = createAsyncThunk('chat/sendMessage', async ({ message, session_id }) => {
  const { data } = await api.post('/chat', { message, session_id });
  return data;
});

export const runLangGraph = createAsyncThunk('chat/runLangGraph', async ({ message, session_id, context }) => {
  const { data } = await api.post('/langgraph/run', { message, session_id, context });
  return data;
});

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [],
    sessionId: null,
    extractedData: null,
    toolUsed: null,
    loading: false,
    error: null,
  },
  reducers: {
    clearChat: (state) => {
      state.messages = [];
      state.sessionId = null;
      state.extractedData = null;
      state.toolUsed = null;
    },
    updateExtractedData: (state, action) => {
      state.extractedData = { ...state.extractedData, ...action.payload };
    },
    addUserMessage: (state, action) => {
      state.messages.push({ role: 'user', content: action.payload, timestamp: new Date().toISOString() });
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => { state.loading = true; state.error = null; })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.sessionId = action.payload.session_id;
        state.extractedData = action.payload.extracted_data;
        state.toolUsed = action.payload.tool_used;
        state.messages.push({
          role: 'assistant',
          content: action.payload.message,
          extractedData: action.payload.extracted_data,
          toolUsed: action.payload.tool_used,
          timestamp: new Date().toISOString(),
        });
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(runLangGraph.fulfilled, (state, action) => {
        state.sessionId = action.payload.session_id;
        state.extractedData = action.payload.extracted_data;
        state.toolUsed = action.payload.tool_used;
      });
  },
});

export const { clearChat, updateExtractedData, addUserMessage } = chatSlice.actions;
export default chatSlice.reducer;
