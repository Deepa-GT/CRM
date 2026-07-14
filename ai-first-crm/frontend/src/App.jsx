import React, { useEffect } from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { fetchCurrentUser } from './store/slices/authSlice.js';
import MainLayout from './components/layout/MainLayout.jsx';
import LoginPage from './pages/LoginPage.jsx';
import DashboardPage from './pages/DashboardPage.jsx';
import LoadingSpinner from './components/common/LoadingSpinner.jsx';
import { Box } from '@mui/material';

const DoctorsPage = React.lazy(() => import('./pages/DoctorsPage.jsx'));
const LogInteractionPage = React.lazy(() => import('./pages/LogInteractionPage.jsx'));
const InteractionHistoryPage = React.lazy(() => import('./pages/InteractionHistoryPage.jsx'));
const SettingsPage = React.lazy(() => import('./pages/SettingsPage.jsx'));
const NotFoundPage = React.lazy(() => import('./pages/NotFoundPage.jsx'));

function ProtectedRoute({ children }) {
  const { isAuthenticated, loading } = useSelector((state) => state.auth);

  if (loading) {
    return (
      <Box
        minHeight="100vh"
        display="flex"
        alignItems="center"
        justifyContent="center"
        bgcolor="background.default"
      >
        <LoadingSpinner size={48} />
      </Box>
    );
  }

  return isAuthenticated ? children : <Navigate to="/login" />;
}

function App({ darkMode, onToggleDarkMode }) {
  const dispatch = useDispatch();
  const { isAuthenticated } = useSelector((state) => state.auth);

  useEffect(() => {
    if (isAuthenticated) {
      dispatch(fetchCurrentUser());
    }
  }, [dispatch, isAuthenticated]);

  return (
    <Routes>
      <Route
        path="/login"
        element={!isAuthenticated ? <LoginPage /> : <Navigate to="/dashboard" />}
      />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <MainLayout darkMode={darkMode} onToggleDarkMode={onToggleDarkMode} />
          </ProtectedRoute>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route
          path="dashboard"
          element={
            <React.Suspense
              fallback={
                <Box
                  minHeight="80vh"
                  display="flex"
                  alignItems="center"
                  justifyContent="center"
                >
                  <LoadingSpinner size={48} />
                </Box>
              }
            >
              <DashboardPage />
            </React.Suspense>
          }
        />
        <Route
          path="doctors"
          element={
            <React.Suspense
              fallback={
                <Box
                  minHeight="80vh"
                  display="flex"
                  alignItems="center"
                  justifyContent="center"
                >
                  <LoadingSpinner size={48} />
                </Box>
              }
            >
              <DoctorsPage />
            </React.Suspense>
          }
        />
        <Route
          path="log-interaction"
          element={
            <React.Suspense
              fallback={
                <Box
                  minHeight="80vh"
                  display="flex"
                  alignItems="center"
                  justifyContent="center"
                >
                  <LoadingSpinner size={48} />
                </Box>
              }
            >
              <LogInteractionPage />
            </React.Suspense>
          }
        />
        <Route
          path="interactions"
          element={
            <React.Suspense
              fallback={
                <Box
                  minHeight="80vh"
                  display="flex"
                  alignItems="center"
                  justifyContent="center"
                >
                  <LoadingSpinner size={48} />
                </Box>
              }
            >
              <InteractionHistoryPage />
            </React.Suspense>
          }
        />
        <Route
          path="settings"
          element={
            <React.Suspense
              fallback={
                <Box
                  minHeight="80vh"
                  display="flex"
                  alignItems="center"
                  justifyContent="center"
                >
                  <LoadingSpinner size={48} />
                </Box>
              }
            >
              <SettingsPage />
            </React.Suspense>
          }
        />
        <Route
          path="*"
          element={
            <React.Suspense
              fallback={
                <Box
                  minHeight="80vh"
                  display="flex"
                  alignItems="center"
                  justifyContent="center"
                >
                  <LoadingSpinner size={48} />
                </Box>
              }
            >
              <NotFoundPage />
            </React.Suspense>
          }
        />
      </Route>
    </Routes>
  );
}

export default App;
