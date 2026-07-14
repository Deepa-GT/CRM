import { Box, Typography, Card, CardContent, TextField, Button, Divider, Alert, Grid } from '@mui/material';
import { useSelector } from 'react-redux';

export default function SettingsPage() {
  const { user } = useSelector((state) => state.auth);

  return (
    <Box>
      <Box mb={3}>
        <Typography variant="h4" fontWeight={700}>Settings</Typography>
      </Box>

      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" fontWeight={600} mb={2}>Profile Information</Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="Full Name" value={user?.full_name || ''} disabled />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="Email" value={user?.email || ''} disabled />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="Role" value={user?.role || ''} disabled />
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" fontWeight={600} mb={2}>Account</Typography>
          <Alert severity="info" sx={{ mb: 2 }}>
            For password reset or account changes, please contact your administrator.
          </Alert>
        </CardContent>
      </Card>

      <Card>
        <CardContent>
          <Typography variant="h6" fontWeight={600} mb={2}>API Configuration</Typography>
          <Alert severity="info">
            API configuration is managed via environment variables in the backend.
          </Alert>
        </CardContent>
      </Card>
    </Box>
  );
}
