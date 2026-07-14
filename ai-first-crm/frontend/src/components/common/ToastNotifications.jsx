import { Snackbar, Alert } from '@mui/material';
import { useDispatch, useSelector } from 'react-redux';
import { removeNotification } from '../../store/slices/notificationSlice';

export default function ToastNotifications() {
  const dispatch = useDispatch();
  const notifications = useSelector((state) => state.notifications.items);
  const current = notifications[0];

  if (!current) return null;

  return (
    <Snackbar
      open
      autoHideDuration={4000}
      onClose={() => dispatch(removeNotification(current.id))}
      anchorOrigin={{ vertical: 'top', horizontal: 'right' }}
    >
      <Alert
        severity={current.type}
        onClose={() => dispatch(removeNotification(current.id))}
        variant="filled"
        sx={{ width: '100%' }}
      >
        {current.message}
      </Alert>
    </Snackbar>
  );
}
