export const themeColors = {
  primary: '#2563EB',
  secondary: '#22C55E',
  background: '#F8FAFC',
  card: '#FFFFFF',
  textPrimary: '#1E293B',
  textSecondary: '#64748B',
  error: '#EF4444',
  warning: '#F59E0B',
  info: '#3B82F6',
};

export const createAppTheme = (mode = 'light') => ({
  palette: {
    mode,
    primary: { main: themeColors.primary, light: '#3B82F6', dark: '#1D4ED8' },
    secondary: { main: themeColors.secondary, light: '#4ADE80', dark: '#16A34A' },
    background: {
      default: mode === 'light' ? themeColors.background : '#0F172A',
      paper: mode === 'light' ? themeColors.card : '#1E293B',
    },
    text: {
      primary: mode === 'light' ? themeColors.textPrimary : '#F1F5F9',
      secondary: mode === 'light' ? themeColors.textSecondary : '#94A3B8',
    },
  },
  typography: {
    fontFamily: '"Inter", "Roboto", "Helvetica", "Arial", sans-serif',
    h1: { fontWeight: 700 },
    h2: { fontWeight: 700 },
    h3: { fontWeight: 600 },
    h4: { fontWeight: 600 },
    h5: { fontWeight: 600 },
    h6: { fontWeight: 600 },
    button: { textTransform: 'none', fontWeight: 500 },
  },
  shape: { borderRadius: 12 },
  components: {
    MuiButton: {
      styleOverrides: {
        root: { borderRadius: 8, padding: '8px 20px' },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 16,
          boxShadow: '0 1px 3px rgba(0,0,0,0.08)',
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: { borderRadius: 12 },
      },
    },
  },
});
