import { useEffect, useState, useRef } from 'react';
import {
  Box, Typography, Tabs, Tab, Card, CardContent, TextField, Button,
  FormControl, InputLabel, Select, MenuItem, Grid, Chip, Stack, Avatar,
  Divider, Alert,
} from '@mui/material';
import SmartToyIcon from '@mui/icons-material/SmartToy';
import PersonIcon from '@mui/icons-material/Person';
import SendIcon from '@mui/icons-material/Send';
import SaveIcon from '@mui/icons-material/Save';
import ClearIcon from '@mui/icons-material/Clear';
import AutoFixHighIcon from '@mui/icons-material/AutoFixHigh';
import { useDispatch, useSelector } from 'react-redux';
import { fetchDoctors } from '../store/slices/doctorSlice.js';
import {
  setFormField, resetForm, createInteraction, generateSummary,
} from '../store/slices/interactionSlice.js';
import {
  sendChatMessage, clearChat, updateExtractedData, addUserMessage, runLangGraph,
} from '../store/slices/chatSlice.js';
import LoadingSpinner from '../components/common/LoadingSpinner.jsx';
import { addNotification } from '../store/slices/notificationSlice.js';

export default function LogInteractionPage() {
  const dispatch = useDispatch();
  const [tab, setTab] = useState(0);
  const { items: doctors } = useSelector((state) => state.doctors);
  const { currentForm, loading } = useSelector((state) => state.interactions);
  const {
    messages: chatMessages, loading: chatLoading, extractedData, sessionId,
  } = useSelector((state) => state.chat);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    dispatch(fetchDoctors({ page: 1, page_size: 100 }));
  }, [dispatch]);

  useEffect(() => {
    if (extractedData) {
      if (extractedData.doctor_id) dispatch(setFormField({ doctor_id: extractedData.doctor_id }));
      if (extractedData.hospital) dispatch(setFormField({ hospital: extractedData.hospital }));
      if (extractedData.specialization) dispatch(setFormField({ specialization: extractedData.specialization }));
      if (extractedData.products_discussed) dispatch(setFormField({ products_discussed: extractedData.products_discussed }));
      if (extractedData.summary) dispatch(setFormField({ summary: extractedData.summary }));
      if (extractedData.sentiment) dispatch(setFormField({ sentiment: extractedData.sentiment }));
      if (extractedData.outcome) dispatch(setFormField({ outcome: extractedData.outcome }));
      if (extractedData.follow_up_date) dispatch(setFormField({ follow_up_date: extractedData.follow_up_date }));
      if (extractedData.discussion) dispatch(setFormField({ discussion: extractedData.discussion }));
    }
  }, [extractedData, dispatch]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatMessages]);

  const selectedDoctor = doctors.find((d) => d.id === parseInt(currentForm.doctor_id, 10));

  const handleDoctorChange = (doctorId) => {
    const doctor = doctors.find((d) => d.id === parseInt(doctorId, 10));
    dispatch(setFormField({
      doctor_id: doctorId,
      hospital: doctor?.hospital || '',
      specialization: doctor?.specialization || '',
    }));
  };

  const handleGenerateSummary = async () => {
    try {
      await dispatch(generateSummary({
        discussion: currentForm.discussion,
        products_discussed: currentForm.products_discussed,
      }));
      dispatch(addNotification({ message: 'Summary generated successfully', type: 'success' }));
    } catch (e) {
      dispatch(addNotification({ message: 'Failed to generate summary', type: 'error' }));
    }
  };

  const handleSave = async () => {
    try {
      const data = { ...currentForm };
      if (data.doctor_id) data.doctor_id = parseInt(data.doctor_id, 10);
      await dispatch(createInteraction(data));
      dispatch(addNotification({ message: 'Interaction logged successfully', type: 'success' }));
      dispatch(resetForm());
      dispatch(clearChat());
    } catch (e) {
      dispatch(addNotification({ message: 'Failed to log interaction', type: 'error' }));
    }
  };

  const handleSendChat = async (message) => {
    try {
      dispatch(addUserMessage(message));
      await dispatch(sendChatMessage({
        message,
        session_id: sessionId,
      }));
    } catch (e) {
      dispatch(addNotification({ message: 'Failed to send message to AI', type: 'error' }));
    }
  };

  const [chatInput, setChatInput] = useState('');

  return (
    <Box>
      <Box mb={3}>
        <Typography variant="h4" fontWeight={700}>Log Interaction</Typography>
      </Box>

      <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 3 }}>
        <Tab label="Structured Form" />
        <Tab label="AI Conversation" />
      </Tabs>

      {tab === 0 ? (
        <StructuredForm
          form={currentForm}
          doctors={doctors}
          onDoctorChange={handleDoctorChange}
          onFieldChange={(field, value) => dispatch(setFormField({ [field]: value }))}
          onGenerateSummary={handleGenerateSummary}
          onSave={handleSave}
          onClear={() => { dispatch(resetForm()); dispatch(clearChat()); }}
          saving={loading}
          selectedDoctor={selectedDoctor}
        />
      ) : (
        <AIConversation
          messages={chatMessages}
          loading={chatLoading}
          extractedData={extractedData}
          onSendMessage={handleSendChat}
          chatInput={chatInput}
          setChatInput={setChatInput}
          onUpdateExtractedData={(data) => dispatch(updateExtractedData(data))}
          messagesEndRef={messagesEndRef}
          form={currentForm}
          onSave={handleSave}
          saving={loading}
        />
      )}
    </Box>
  );
}

function StructuredForm({
  form,
  doctors,
  onDoctorChange,
  onFieldChange,
  onGenerateSummary,
  onSave,
  onClear,
  saving,
  selectedDoctor,
}) {
  return (
    <Grid container spacing={3}>
      <Grid item xs={12} lg={8}>
        <Card>
          <CardContent>
            <Typography variant="h6" fontWeight={600} mb={3}>Interaction Details</Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={6}>
                <FormControl fullWidth>
                  <InputLabel>Doctor</InputLabel>
                  <Select
                    value={form.doctor_id}
                    label="Doctor"
                    onChange={(e) => onDoctorChange(e.target.value)}
                    required
                  >
                    {doctors.map((doc) => (
                      <MenuItem key={doc.id} value={doc.id}>{doc.name} - {doc.hospital}</MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Hospital"
                  value={form.hospital}
                  onChange={(e) => onFieldChange('hospital', e.target.value)}
                  required
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Specialization"
                  value={form.specialization}
                  onChange={(e) => onFieldChange('specialization', e.target.value)}
                  required
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Visit Date"
                  type="date"
                  InputLabelProps={{ shrink: true }}
                  value={form.visit_date}
                  onChange={(e) => onFieldChange('visit_date', e.target.value)}
                  required
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <FormControl fullWidth>
                  <InputLabel>Visit Type</InputLabel>
                  <Select
                    value={form.visit_type}
                    label="Visit Type"
                    onChange={(e) => onFieldChange('visit_type', e.target.value)}
                  >
                    <MenuItem value="detail">Detail Visit</MenuItem>
                    <MenuItem value="sample_drop">Sample Drop</MenuItem>
                    <MenuItem value="follow_up">Follow Up</MenuItem>
                    <MenuItem value="meeting">Meeting</MenuItem>
                    <MenuItem value="conference">Conference</MenuItem>
                    <MenuItem value="other">Other</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Samples Given"
                  value={form.samples_given}
                  onChange={(e) => onFieldChange('samples_given', e.target.value)}
                  placeholder="e.g., Glucare 10 packs"
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Products Discussed"
                  placeholder="e.g., Glucare, CardioX"
                  value={form.products_discussed.join(', ')}
                  onChange={(e) => onFieldChange('products_discussed', e.target.value.split(',').map((s) => s.trim()).filter(Boolean))}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Discussion Notes"
                  multiline
                  rows={4}
                  value={form.discussion}
                  onChange={(e) => onFieldChange('discussion', e.target.value)}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Summary"
                  multiline
                  rows={3}
                  value={form.summary}
                  onChange={(e) => onFieldChange('summary', e.target.value)}
                />
              </Grid>
              <Grid item xs={12} sm={4}>
                <FormControl fullWidth>
                  <InputLabel>Outcome</InputLabel>
                  <Select
                    value={form.outcome}
                    label="Outcome"
                    onChange={(e) => onFieldChange('outcome', e.target.value)}
                  >
                    <MenuItem value="pending">Pending</MenuItem>
                    <MenuItem value="successful">Successful</MenuItem>
                    <MenuItem value="partial">Partial</MenuItem>
                    <MenuItem value="unsuccessful">Unsuccessful</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} sm={4}>
                <FormControl fullWidth>
                  <InputLabel>Sentiment</InputLabel>
                  <Select
                    value={form.sentiment}
                    label="Sentiment"
                    onChange={(e) => onFieldChange('sentiment', e.target.value)}
                  >
                    <MenuItem value="positive">Positive</MenuItem>
                    <MenuItem value="neutral">Neutral</MenuItem>
                    <MenuItem value="negative">Negative</MenuItem>
                    <MenuItem value="mixed">Mixed</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} sm={4}>
                <TextField
                  fullWidth
                  label="Follow Up Date"
                  type="date"
                  InputLabelProps={{ shrink: true }}
                  value={form.follow_up_date}
                  onChange={(e) => onFieldChange('follow_up_date', e.target.value)}
                />
              </Grid>
            </Grid>
            <Stack direction="row" spacing={2} mt={4}>
              <Button
                variant="outlined"
                startIcon={<AutoFixHighIcon />}
                onClick={onGenerateSummary}
              >
                Generate Summary
              </Button>
              <Button
                variant="contained"
                startIcon={<SaveIcon />}
                onClick={onSave}
                disabled={saving}
              >
                {saving ? <LoadingSpinner size={20} /> : 'Save Interaction'}
              </Button>
              <Button variant="outlined" color="inherit" startIcon={<ClearIcon />} onClick={onClear}>
                Clear
              </Button>
            </Stack>
          </CardContent>
        </Card>
      </Grid>
      <Grid item xs={12} lg={4}>
        {selectedDoctor && (
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" fontWeight={600}>Selected Doctor</Typography>
              <Box mt={2}>
                <Typography variant="body1" fontWeight={500}>{selectedDoctor.name}</Typography>
                <Typography variant="body2" color="text.secondary">{selectedDoctor.hospital}</Typography>
                <Typography variant="body2" color="text.secondary">{selectedDoctor.specialization}</Typography>
                {selectedDoctor.email && <Typography variant="body2" color="text.secondary">{selectedDoctor.email}</Typography>}
              </Box>
            </CardContent>
          </Card>
        )}
        <Card>
          <CardContent>
            <Typography variant="h6" fontWeight={600}>Tips</Typography>
            <Typography variant="body2" color="text.secondary" mt={1}>
              Try the AI Conversation tab to log interactions using natural language!
            </Typography>
          </CardContent>
        </Card>
      </Grid>
    </Grid>
  );
}

function AIConversation({
  messages,
  loading,
  extractedData,
  onSendMessage,
  chatInput,
  setChatInput,
  onUpdateExtractedData,
  messagesEndRef,
  form,
  onSave,
  saving,
}) {
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (chatInput.trim()) {
        onSendMessage(chatInput);
        setChatInput('');
      }
    }
  };

  return (
    <Grid container spacing={3}>
      <Grid item xs={12} lg={8}>
        <Card sx={{ display: 'flex', flexDirection: 'column', height: { lg: '70vh', xs: '60vh' } }}>
          <CardContent sx={{ flexGrow: 1, overflow: 'auto', p: 2 }}>
            {messages.length === 0 && (
              <Box textAlign="center" mt={4}>
                <SmartToyIcon sx={{ fontSize: 64, color: 'primary.main', mb: 2, opacity: 0.7 }} />
                <Typography variant="h6" color="text.primary">Chat with AI Assistant</Typography>
                <Typography variant="body2" color="text.secondary" mt={1} maxWidth={400} mx="auto">
                  Describe your interaction naturally, e.g., "Visited Dr. Sharma today, discussed Glucare. Doctor liked efficacy, requested samples. Follow up in 2 weeks."
                </Typography>
              </Box>
            )}
            {messages.map((msg, idx) => (
              <Box
                key={idx}
                display="flex"
                flexDirection={msg.role === 'user' ? 'row-reverse' : 'row'}
                gap={2}
                mb={2}
              >
                <Avatar sx={{ bgcolor: msg.role === 'user' ? 'secondary.main' : 'primary.main' }}>
                  {msg.role === 'user' ? <PersonIcon /> : <SmartToyIcon />}
                </Avatar>
                <Box
                  sx={{
                    p: 2,
                    borderRadius: 2,
                    maxWidth: '70%',
                    bgcolor: msg.role === 'user' ? 'secondary.light' : 'background.paper',
                    boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
                  }}
                >
                  <Typography variant="body1">{msg.content}</Typography>
                </Box>
              </Box>
            ))}
            {loading && (
              <Box display="flex" gap={2} mb={2}>
                <Avatar sx={{ bgcolor: 'primary.main' }}><SmartToyIcon /></Avatar>
                <Box sx={{ p: 2, borderRadius: 2, bgcolor: 'background.paper' }}>
                  <LoadingSpinner size={24} />
                </Box>
              </Box>
            )}
            <div ref={messagesEndRef} />
          </CardContent>
          <Divider />
          <CardContent sx={{ p: 2 }}>
            <Box display="flex" gap={2}>
              <TextField
                fullWidth
                placeholder="Describe your interaction..."
                multiline
                maxRows={4}
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                onKeyDown={handleKeyDown}
              />
              <Button
                variant="contained"
                disabled={!chatInput.trim() || loading}
                onClick={() => { if (chatInput.trim()) { onSendMessage(chatInput); setChatInput(''); } }}
              >
                <SendIcon />
              </Button>
            </Box>
          </CardContent>
        </Card>
      </Grid>
      <Grid item xs={12} lg={4}>
        <Card sx={{ mb: 3 }}>
          <CardContent>
            <Box display="flex" justifyContent="space-between" alignItems="center">
              <Typography variant="h6" fontWeight={600}>Extracted Data</Typography>
              {extractedData && (
                <Chip
                  label={extractedData.sentiment ? extractedData.sentiment.charAt(0).toUpperCase() + extractedData.sentiment.slice(1) : 'Neutral'}
                  color="primary"
                  size="small"
                />
              )}
            </Box>
            {extractedData ? (
              <Box mt={2}>
                {Object.entries(extractedData).filter(([_, v]) => v).map(([key, value]) => (
                  <Box key={key} mb={1.5}>
                    <Typography variant="caption" color="text.secondary" display="block" textTransform="capitalize">
                      {key.replace(/_/g, ' ')}
                    </Typography>
                    <TextField
                      fullWidth
                      size="small"
                      value={Array.isArray(value) ? value.join(', ') : value || ''}
                      onChange={(e) => onUpdateExtractedData({ [key]: e.target.value })}
                      variant="outlined"
                    />
                  </Box>
                ))}
              </Box>
            ) : (
              <Alert severity="info" sx={{ mt: 2 }}>
                Start chatting to extract interaction details automatically!
              </Alert>
            )}
          </CardContent>
        </Card>
        {extractedData && (
          <Card>
            <CardContent>
              <Typography variant="h6" fontWeight={600} mb={2}>Save Interaction</Typography>
              <Button
                fullWidth
                variant="contained"
                startIcon={<SaveIcon />}
                onClick={onSave}
                disabled={saving}
              >
                {saving ? <LoadingSpinner size={20} /> : 'Save Interaction'}
              </Button>
            </CardContent>
          </Card>
        )}
      </Grid>
    </Grid>
  );
}
