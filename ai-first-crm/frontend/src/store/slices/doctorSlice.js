import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../services/api';

export const fetchDoctors = createAsyncThunk('doctors/fetchAll', async (params = {}) => {
  const { data } = await api.get('/doctors', { params });
  return data;
});

export const createDoctor = createAsyncThunk('doctors/create', async (doctorData) => {
  const { data } = await api.post('/doctors', doctorData);
  return data;
});

export const updateDoctor = createAsyncThunk('doctors/update', async ({ id, ...doctorData }) => {
  const { data } = await api.put(`/doctors/${id}`, doctorData);
  return data;
});

export const deleteDoctor = createAsyncThunk('doctors/delete', async (id) => {
  await api.delete(`/doctors/${id}`);
  return id;
});

const doctorSlice = createSlice({
  name: 'doctors',
  initialState: {
    items: [],
    total: 0,
    page: 1,
    pageSize: 20,
    loading: false,
    error: null,
    search: '',
    sortBy: 'name',
    sortOrder: 'asc',
  },
  reducers: {
    setSearch: (state, action) => { state.search = action.payload; },
    setPage: (state, action) => { state.page = action.payload; },
    setSort: (state, action) => {
      state.sortBy = action.payload.sortBy;
      state.sortOrder = action.payload.sortOrder;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchDoctors.pending, (state) => { state.loading = true; })
      .addCase(fetchDoctors.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload.items;
        state.total = action.payload.total;
      })
      .addCase(fetchDoctors.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(createDoctor.fulfilled, (state, action) => { state.items.unshift(action.payload); state.total += 1; })
      .addCase(updateDoctor.fulfilled, (state, action) => {
        const idx = state.items.findIndex((d) => d.id === action.payload.id);
        if (idx !== -1) state.items[idx] = action.payload;
      })
      .addCase(deleteDoctor.fulfilled, (state, action) => {
        state.items = state.items.filter((d) => d.id !== action.payload);
        state.total -= 1;
      });
  },
});

export const { setSearch, setPage, setSort } = doctorSlice.actions;
export default doctorSlice.reducer;
