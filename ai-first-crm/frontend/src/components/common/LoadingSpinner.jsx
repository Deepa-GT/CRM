import { Box, CircularProgress } from '@mui/material';

export default function LoadingSpinner({ size = 40, fullScreen = false }) {
  const content = (
    <CircularProgress size={size} sx={{ color: 'primary.main' }} />
  );

  if (fullScreen) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
        {content}
      </Box>
    );
  }
  return content;
}
