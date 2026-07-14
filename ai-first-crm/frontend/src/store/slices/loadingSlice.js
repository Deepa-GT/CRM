import { createSlice } from '@reduxjs/toolkit';

const loadingSlice = createSlice({
  name: 'loading',
  initialState: { global: false, operations: {} },
  reducers: {
    setGlobalLoading: (state, action) => { state.global = action.payload; },
    setOperationLoading: (state, action) => {
      state.operations[action.payload.key] = action.payload.loading;
    },
  },
});

export const { setGlobalLoading, setOperationLoading } = loadingSlice.actions;
export default loadingSlice.reducer;
