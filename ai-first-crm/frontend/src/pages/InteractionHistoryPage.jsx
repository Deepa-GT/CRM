import { useEffect, useState } from 'react';
import {
  Box, Typography, Card, CardContent, FormControl, InputLabel,
  Select, MenuItem, TextField, IconButton, Tooltip, Button, Chip,
  Dialog, DialogTitle, DialogContent, DialogActions, Grid, Stack,
} from '@mui/material';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import VisibilityIcon from '@mui/icons-material/Visibility';
import { DataGrid } from '@mui/x-data-grid';
import { useDispatch, useSelector } from 'react-redux';
import { fetchInteractions, deleteInteraction, setFilters, setPage } from '../store/slices/interactionSlice.js';
import LoadingSpinner from '../components/common/LoadingSpinner.jsx';
import { addNotification } from '../store/slices/notificationSlice.js';
import { format } from 'date-fns';

export default function InteractionHistoryPage() {
  const dispatch = useDispatch();
  const { items, total, page, loading, filters } = useSelector((state) => state.interactions);
  const [openView, setOpenView] = useState(null);

  useEffect(() => {
    dispatch(fetchInteractions({ page, page_size: 20, ...filters }));
  }, [dispatch, page, filters]);

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this interaction?')) {
      try {
        await dispatch(deleteInteraction(id));
        dispatch(addNotification({ message: 'Interaction deleted', type: 'success' }));
      } catch (e) {
        dispatch(addNotification({ message: 'Failed to delete interaction', type: 'error' }));
      }
    }
  };

  const columns = [
    { field: 'id', headerName: 'ID', width: 80 },
    {
      field: 'doctor_name',
      headerName: 'Doctor',
      flex: 1,
      valueGetter: (params) => params.row.doctor?.name || '-',
    },
    { field: 'hospital', headerName: 'Hospital', flex: 1 },
    { field: 'specialization', headerName: 'Specialization', flex: 1 },
    {
      field: 'visit_date',
      headerName: 'Visit Date',
      width: 130,
      valueGetter: (params) => params.row.visit_date ? format(new Date(params.row.visit_date), 'MM/dd/yyyy') : '-',
    },
    {
      field: 'visit_type',
      headerName: 'Type',
      width: 120,
      valueGetter: (params) => params.row.visit_type?.replace('_', ' ').charAt(0).toUpperCase() + params.row.visit_type?.slice(1).replace('_', ' '),
    },
    {
      field: 'sentiment',
      headerName: 'Sentiment',
      width: 120,
      renderCell: (params) => {
        const colors = {
          positive: 'success',
          neutral: 'info',
          negative: 'error',
          mixed: 'warning',
        };
        return (
          <Chip
            label={params.value?.charAt(0).toUpperCase() + params.value?.slice(1)}
            color={colors[params.value] || 'default'}
            size="small"
          />
        );
      },
    },
    {
      field: 'outcome',
      headerName: 'Outcome',
      width: 130,
      valueGetter: (params) => params.row.outcome?.charAt(0).toUpperCase() + params.row.outcome?.slice(1),
    },
    {
      field: 'actions',
      headerName: 'Actions',
      sortable: false,
      width: 150,
      renderCell: (params) => (
        <Box>
          <Tooltip title="View">
            <IconButton onClick={() => setOpenView(params.row)} size="small">
              <VisibilityIcon />
            </IconButton>
          </Tooltip>
          <Tooltip title="Delete">
            <IconButton onClick={() => handleDelete(params.row.id)} size="small" color="error">
              <DeleteIcon />
            </IconButton>
          </Tooltip>
        </Box>
      ),
    },
  ];

  return (
    <Box>
      <Box mb={3}>
        <Typography variant="h4" fontWeight={700}>Interaction History</Typography>
      </Box>

      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6} md={4}>
              <FormControl fullWidth>
                <InputLabel>Sentiment</InputLabel>
                <Select
                  value={filters.sentiment || ''}
                  label="Sentiment"
                  onChange={(e) => dispatch(setFilters({ sentiment: e.target.value || null }))}
                >
                  <MenuItem value="">All</MenuItem>
                  <MenuItem value="positive">Positive</MenuItem>
                  <MenuItem value="neutral">Neutral</MenuItem>
                  <MenuItem value="negative">Negative</MenuItem>
                  <MenuItem value="mixed">Mixed</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6} md={4}>
              <FormControl fullWidth>
                <InputLabel>Visit Type</InputLabel>
                <Select
                  value={filters.visit_type || ''}
                  label="Visit Type"
                  onChange={(e) => dispatch(setFilters({ visit_type: e.target.value || null }))}
                >
                  <MenuItem value="">All</MenuItem>
                  <MenuItem value="detail">Detail Visit</MenuItem>
                  <MenuItem value="sample_drop">Sample Drop</MenuItem>
                  <MenuItem value="follow_up">Follow Up</MenuItem>
                  <MenuItem value="meeting">Meeting</MenuItem>
                  <MenuItem value="conference">Conference</MenuItem>
                  <MenuItem value="other">Other</MenuItem>
                </Select>
              </FormControl>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      <Card>
        <CardContent>
          {loading ? (
            <Box minHeight={400} display="flex" alignItems="center" justifyContent="center">
              <LoadingSpinner size={40} />
            </Box>
          ) : (
            <DataGrid
              rows={items}
              columns={columns}
              getRowId={(row) => row.id}
              pageSizeOptions={[20, 50, 100]}
              paginationModel={{ page: page - 1, pageSize: 20 }}
              onPaginationModelChange={(model) => dispatch(setPage(model.page + 1))}
              rowCount={total}
              paginationMode="server"
              disableColumnSelector
              disableDensitySelector
              sx={{ minHeight: 400 }}
            />
          )}
        </CardContent>
      </Card>

      {openView && (
        <Dialog open={!!openView} onClose={() => setOpenView(null)} maxWidth="md" fullWidth>
          <DialogTitle>Interaction Details</DialogTitle>
          <DialogContent>
            <Grid container spacing={2} mt={1}>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="text.secondary">Doctor</Typography>
                <Typography variant="body1">{openView.doctor?.name || '-'}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="text.secondary">Hospital</Typography>
                <Typography variant="body1">{openView.hospital}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="text.secondary">Visit Date</Typography>
                <Typography variant="body1">{openView.visit_date ? format(new Date(openView.visit_date), 'MMMM dd, yyyy') : '-'}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="text.secondary">Visit Type</Typography>
                <Typography variant="body1">{openView.visit_type?.replace('_', ' ').charAt(0).toUpperCase() + openView.visit_type?.slice(1).replace('_', ' ')}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="text.secondary">Sentiment</Typography>
                <Chip
                  label={openView.sentiment?.charAt(0).toUpperCase() + openView.sentiment?.slice(1)}
                  color={
                    openView.sentiment === 'positive' ? 'success' :
                    openView.sentiment === 'negative' ? 'error' :
                    openView.sentiment === 'mixed' ? 'warning' : 'info'
                  }
                  size="small"
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="text.secondary">Outcome</Typography>
                <Typography variant="body1">{openView.outcome?.charAt(0).toUpperCase() + openView.outcome?.slice(1)}</Typography>
              </Grid>
              {openView.products?.length > 0 && (
                <Grid item xs={12}>
                  <Typography variant="subtitle2" color="text.secondary">Products Discussed</Typography>
                  <Stack direction="row" gap={1} flexWrap="wrap" mt={0.5}>
                    {openView.products.map((p, idx) => (
                      <Chip key={idx} label={p.product_name} size="small" />
                    ))}
                  </Stack>
                </Grid>
              )}
              {openView.samples_given && (
                <Grid item xs={12}>
                  <Typography variant="subtitle2" color="text.secondary">Samples Given</Typography>
                  <Typography variant="body1">{openView.samples_given}</Typography>
                </Grid>
              )}
              {openView.discussion && (
                <Grid item xs={12}>
                  <Typography variant="subtitle2" color="text.secondary">Discussion</Typography>
                  <Typography variant="body1">{openView.discussion}</Typography>
                </Grid>
              )}
              {openView.summary && (
                <Grid item xs={12}>
                  <Typography variant="subtitle2" color="text.secondary">Summary</Typography>
                  <Typography variant="body1">{openView.summary}</Typography>
                </Grid>
              )}
              {openView.follow_up_date && (
                <Grid item xs={12} sm={6}>
                  <Typography variant="subtitle2" color="text.secondary">Follow Up Date</Typography>
                  <Typography variant="body1">{format(new Date(openView.follow_up_date), 'MMMM dd, yyyy')}</Typography>
                </Grid>
              )}
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenView(null)}>Close</Button>
          </DialogActions>
        </Dialog>
      )}
    </Box>
  );
}
