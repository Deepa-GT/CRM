import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../services/api';

export const fetchInteractions = createAsyncThunk('interactions/fetchAll', async (params = {}) => {
  const { data } = await api.get('/interactions', { params });
  return data;
});

export const createInteraction = createAsyncThunk('interactions/create', async (interactionData) => {
  const { data } = await api.post('/interactions', interactionData);
  return data;
});

export const updateInteraction = createAsyncThunk('interactions/update', async ({ id, ...data }) => {
  const response = await api.put(`/interactions/${id}`, data);
  return response.data;
});

export const deleteInteraction = createAsyncThunk('interactions/delete', async (id) => {
  await api.delete(`/interactions/${id}`);
  return id;
});

export const generateSummary = createAsyncThunk('interactions/generateSummary', async (summaryData) => {
  const { data } = await api.post('/interactions/summary/generate', summaryData);
  return data;
});

export const fetchHistory = createAsyncThunk('interactions/fetchHistory', async (params = {}) => {
  const { data } = await api.get('/history', { params });
  return data;
});

const interactionSlice = createSlice({
  name: 'interactions',
  initialState: {
    items: [],
    total: 0,
    page: 1,
    pageSize: 20,
    loading: false,
    error: null,
    currentForm: {
      doctor_id: '',
      hospital: '',
      specialization: '',
      visit_date: new Date().toISOString().split('T')[0],
      visit_type: 'detail',
      products_discussed: [],
      samples_given: '',
      discussion: '',
      summary: '',
      outcome: 'pending',
      sentiment: 'neutral',
      follow_up_date: '',
    },
    filters: { doctor_id: null, sentiment: null, visit_type: null },
  },
  reducers: {
    setFormField: (state, action) => {
      state.currentForm = { ...state.currentForm, ...action.payload };
    },
    resetForm: (state) => {
      state.currentForm = {
        doctor_id: '', hospital: '', specialization: '',
        visit_date: new Date().toISOString().split('T')[0],
        visit_type: 'detail', products_discussed: [], samples_given: '',
        discussion: '', summary: '', outcome: 'pending', sentiment: 'neutral', follow_up_date: '',
      };
    },
    setFilters: (state, action) => { state.filters = { ...state.filters, ...action.payload }; },
    setPage: (state, action) => { state.page = action.payload; },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => { state.loading = true; })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload.items;
        state.total = action.payload.total;
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(createInteraction.fulfilled, (state, action) => {
        state.items.unshift(action.payload);
        state.total += 1;
      })
      .addCase(updateInteraction.fulfilled, (state, action) => {
        const idx = state.items.findIndex((i) => i.id === action.payload.id);
        if (idx !== -1) state.items[idx] = action.payload;
      })
      .addCase(deleteInteraction.fulfilled, (state, action) => {
        state.items = state.items.filter((i) => i.id !== action.payload);
        state.total -= 1;
      })
      .addCase(generateSummary.fulfilled, (state, action) => {
        state.currentForm.summary = action.payload.summary || '';
        if (action.payload.sentiment) state.currentForm.sentiment = action.payload.sentiment;
      })
      .addCase(fetchHistory.fulfilled, (state, action) => {
        state.items = action.payload.items;
        state.total = action.payload.total;
      });
  },
});

export const { setFormField, resetForm, setFilters, setPage } = interactionSlice.actions;
export default interactionSlice.reducer;
