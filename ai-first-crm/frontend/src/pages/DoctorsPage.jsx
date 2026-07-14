import { useEffect, useState } from 'react';
import {
  Box, Typography, Button, TextField, Card, CardContent, CardActions, Dialog,
  DialogTitle, DialogContent, DialogActions, Grid, IconButton, Tooltip,
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import { DataGrid } from '@mui/x-data-grid';
import { useDispatch, useSelector } from 'react-redux';
import { fetchDoctors, createDoctor, updateDoctor, deleteDoctor, setSearch, setPage } from '../store/slices/doctorSlice.js';
import LoadingSpinner from '../components/common/LoadingSpinner.jsx';
import { addNotification } from '../store/slices/notificationSlice.js';

export default function DoctorsPage() {
  const dispatch = useDispatch();
  const { items, total, page, loading, search, totalPages } = useSelector((state) => state.doctors);
  const [openDialog, setOpenDialog] = useState(false);
  const [editingDoctor, setEditingDoctor] = useState(null);
  const [form, setForm] = useState({
    name: '',
    hospital: '',
    specialization: '',
    email: '',
    phone: '',
    address: '',
    notes: '',
  });

  useEffect(() => {
    dispatch(fetchDoctors({ page, page_size: 20, search }));
  }, [dispatch, page, search]);

  const handleAdd = () => {
    setEditingDoctor(null);
    setForm({ name: '', hospital: '', specialization: '', email: '', phone: '', address: '', notes: '' });
    setOpenDialog(true);
  };

  const handleEdit = (doctor) => {
    setEditingDoctor(doctor);
    setForm({
      name: doctor.name,
      hospital: doctor.hospital,
      specialization: doctor.specialization,
      email: doctor.email || '',
      phone: doctor.phone || '',
      address: doctor.address || '',
      notes: doctor.notes || '',
    });
    setOpenDialog(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this doctor?')) {
      try {
        await dispatch(deleteDoctor(id));
        dispatch(addNotification({ message: 'Doctor deleted successfully', type: 'success' }));
      } catch (e) {
        dispatch(addNotification({ message: 'Failed to delete doctor', type: 'error' }));
      }
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingDoctor) {
        await dispatch(updateDoctor({ id: editingDoctor.id, ...form }));
        dispatch(addNotification({ message: 'Doctor updated successfully', type: 'success' }));
      } else {
        await dispatch(createDoctor(form));
        dispatch(addNotification({ message: 'Doctor created successfully', type: 'success' }));
      }
      setOpenDialog(false);
    } catch (e) {
      dispatch(addNotification({ message: `Failed to ${editingDoctor ? 'update' : 'create'} doctor`, type: 'error' }));
    }
  };

  const columns = [
    { field: 'name', headerName: 'Doctor Name', flex: 1 },
    { field: 'hospital', headerName: 'Hospital', flex: 1 },
    { field: 'specialization', headerName: 'Specialization', flex: 1 },
    { field: 'email', headerName: 'Email', flex: 1 },
    {
      field: 'actions',
      headerName: 'Actions',
      sortable: false,
      width: 150,
      renderCell: (params) => (
        <Box>
          <Tooltip title="Edit">
            <IconButton onClick={() => handleEdit(params.row)} size="small">
              <EditIcon />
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
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" fontWeight={700}>Doctors (HCPs)</Typography>
        <Button variant="contained" startIcon={<AddIcon />} onClick={handleAdd}>
          Add Doctor
        </Button>
      </Box>

      <Card sx={{ mb: 3 }}>
        <CardContent>
          <TextField
            fullWidth
            placeholder="Search doctors by name, hospital, or specialization..."
            value={search}
            onChange={(e) => dispatch(setSearch(e.target.value))}
          />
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

      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>{editingDoctor ? 'Edit Doctor' : 'Add Doctor'}</DialogTitle>
        <form onSubmit={handleSubmit}>
          <DialogContent>
            <Grid container spacing={2} mt={1}>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Doctor Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Hospital" value={form.hospital} onChange={(e) => setForm({ ...form, hospital: e.target.value })} required />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Specialization" value={form.specialization} onChange={(e) => setForm({ ...form, specialization: e.target.value })} required />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Email" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Address" multiline rows={2} value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Notes" multiline rows={3} value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
            <Button type="submit" variant="contained">
              {editingDoctor ? 'Update' : 'Create'}
            </Button>
          </DialogActions>
        </form>
      </Dialog>
    </Box>
  );
}
