import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../services/api';

export const fetchDashboard = createAsyncThunk('dashboard/fetch', async () => {
  const { data } = await api.get('/dashboard');
  return data;
});

export const fetchAnalytics = createAsyncThunk('dashboard/fetchAnalytics', async () => {
  const { data } = await api.get('/analytics');
  return data;
});

export const fetchFollowups = createAsyncThunk('dashboard/fetchFollowups', async (status) => {
  const { data } = await api.get('/followups', { params: status ? { status } : {} });
  return data;
});

const dashboardSlice = createSlice({
  name: 'dashboard',
  initialState: {
    stats: [],
    recentInteractions: [],
    todaysVisits: [],
    upcomingFollowups: [],
    aiSuggestions: [],
    chartData: {},
    analytics: null,
    followups: [],
    loading: false,
    error: null,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchDashboard.pending, (state) => { state.loading = true; })
      .addCase(fetchDashboard.fulfilled, (state, action) => {
        state.loading = false;
        state.stats = action.payload.stats;
        state.recentInteractions = action.payload.recent_interactions;
        state.todaysVisits = action.payload.todays_visits;
        state.upcomingFollowups = action.payload.upcoming_followups;
        state.aiSuggestions = action.payload.ai_suggestions;
        state.chartData = action.payload.chart_data;
      })
      .addCase(fetchDashboard.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(fetchAnalytics.fulfilled, (state, action) => { state.analytics = action.payload; })
      .addCase(fetchFollowups.fulfilled, (state, action) => { state.followups = action.payload; });
  },
});

export default dashboardSlice.reducer;
