import { useState } from 'react';
import {
  Box, Card, CardContent, TextField, Button, Typography, Alert, Tab, Tabs,
  Link, InputAdornment, IconButton,
} from '@mui/material';
import SmartToyIcon from '@mui/icons-material/SmartToy';
import Visibility from '@mui/icons-material/Visibility';
import VisibilityOff from '@mui/icons-material/VisibilityOff';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { loginUser, registerUser, clearError } from '../../store/slices/authSlice';
import LoadingSpinner from '../../components/common/LoadingSpinner';

export default function LoginPage() {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { loading, error } = useSelector((state) => state.auth);
  const [tab, setTab] = useState(0);
  const [showPassword, setShowPassword] = useState(false);
  const [form, setForm] = useState({ email: '', password: '', full_name: '' });

  const handleSubmit = async (e) => {
    e.preventDefault();
    dispatch(clearError());
    if (tab === 0) {
      const result = await dispatch(loginUser({ email: form.email, password: form.password }));
      if (loginUser.fulfilled.match(result)) navigate('/dashboard');
    } else {
      const result = await dispatch(registerUser(form));
      if (registerUser.fulfilled.match(result)) navigate('/dashboard');
    }
  };

  return (
    <Box
      minHeight="100vh"
      display="flex"
      alignItems="center"
      justifyContent="center"
      sx={{ bgcolor: 'background.default', p: 2 }}
    >
      <Card sx={{ maxWidth: 440, width: '100%' }}>
        <CardContent sx={{ p: 4 }}>
          <Box textAlign="center" mb={3}>
            <SmartToyIcon sx={{ fontSize: 48, color: 'primary.main', mb: 1 }} />
            <Typography variant="h5" fontWeight={700}>AI First CRM</Typography>
            <Typography variant="body2" color="text.secondary">
              HCP Interaction Management
            </Typography>
          </Box>

          <Tabs value={tab} onChange={(_, v) => { setTab(v); dispatch(clearError()); }} centered sx={{ mb: 3 }}>
            <Tab label="Login" />
            <Tab label="Register" />
          </Tabs>

          {error && <Alert severity="error" sx={{ mb: 2 }}>{typeof error === 'string' ? error : JSON.stringify(error)}</Alert>}

          <Box component="form" onSubmit={handleSubmit}>
            {tab === 1 && (
              <TextField
                fullWidth label="Full Name" margin="normal" required
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              />
            )}
            <TextField
              fullWidth label="Email" type="email" margin="normal" required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
            />
            <TextField
              fullWidth label="Password" type={showPassword ? 'text' : 'password'} margin="normal" required
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              InputProps={{
                endAdornment: (
                  <InputAdornment position="end">
                    <IconButton onClick={() => setShowPassword(!showPassword)} edge="end">
                      {showPassword ? <VisibilityOff /> : <Visibility />}
                    </IconButton>
                  </InputAdornment>
                ),
              }}
            />
            <Button
              fullWidth variant="contained" size="large" type="submit"
              disabled={loading} sx={{ mt: 3, py: 1.5 }}
            >
              {loading ? <LoadingSpinner size={24} /> : tab === 0 ? 'Sign In' : 'Create Account'}
            </Button>
          </Box>

          <Typography variant="caption" color="text.secondary" display="block" textAlign="center" mt={3}>
            Demo: rep@aifirstcrm.com / Rep@12345
          </Typography>
        </CardContent>
      </Card>
    </Box>
  );
}
