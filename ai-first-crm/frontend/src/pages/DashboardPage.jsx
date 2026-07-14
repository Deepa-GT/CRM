import { useEffect } from 'react';
import { Grid, Typography, Card, CardContent, Box, List, ListItem, ListItemText, Chip } from '@mui/material';
import PeopleIcon from '@mui/icons-material/People';
import EventNoteIcon from '@mui/icons-material/EventNote';
import NotificationsActiveIcon from '@mui/icons-material/NotificationsActive';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import LightbulbIcon from '@mui/icons-material/Lightbulb';
import { useDispatch, useSelector } from 'react-redux';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { fetchDashboard } from '../../store/slices/dashboardSlice';
import StatCard, { SentimentChip } from '../components/common/StatCard';
import LoadingSpinner from '../components/common/LoadingSpinner';

const PIE_COLORS = ['#22C55E', '#64748B', '#EF4444', '#F59E0B'];
const statIcons = [EventNoteIcon, PeopleIcon, TrendingUpIcon, NotificationsActiveIcon];

export default function DashboardPage() {
  const dispatch = useDispatch();
  const { stats, recentInteractions, todaysVisits, upcomingFollowups, aiSuggestions, chartData, loading } =
    useSelector((state) => state.dashboard);

  useEffect(() => { dispatch(fetchDashboard()); }, [dispatch]);

  if (loading && !stats.length) return <LoadingSpinner fullScreen />;

  const monthlyData = chartData?.monthly_interactions || [];
  const sentimentData = chartData?.sentiment_breakdown
    ? Object.entries(chartData.sentiment_breakdown).map(([name, value]) => ({ name, value }))
    : [];

  return (
    <Box>
      <Typography variant="h4" fontWeight={700} gutterBottom>Dashboard</Typography>
      <Typography variant="body1" color="text.secondary" mb={3}>
        Welcome back! Here&apos;s your HCP interaction overview.
      </Typography>

      <Grid container spacing={3} mb={3}>
        {stats.map((stat, i) => (
          <Grid item xs={12} sm={6} md={3} key={stat.label}>
            <StatCard {...stat} icon={statIcons[i]} color={i === 0 ? 'primary' : i === 1 ? 'secondary' : 'info'} />
          </Grid>
        ))}
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" fontWeight={600} gutterBottom>Monthly Interactions</Typography>
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={monthlyData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#2563EB" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={4}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" fontWeight={600} gutterBottom>Sentiment Breakdown</Typography>
              <ResponsiveContainer width="100%" height={220}>
                <PieChart>
                  <Pie data={sentimentData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                    {sentimentData.map((_, i) => (
                      <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" fontWeight={600} gutterBottom>Recent Interactions</Typography>
              <List dense>
                {recentInteractions.map((item) => (
                  <ListItem key={item.id} divider>
                    <ListItemText
                      primary={item.doctor_name}
                      secondary={`${item.visit_date} — ${item.summary || 'No summary'}`}
                    />
                    <SentimentChip sentiment={item.sentiment} />
                  </ListItem>
                ))}
                {!recentInteractions.length && (
                  <Typography variant="body2" color="text.secondary" p={2}>No recent interactions</Typography>
                )}
              </List>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" fontWeight={600} gutterBottom>Today&apos;s Visits</Typography>
              <List dense>
                {todaysVisits.map((item) => (
                  <ListItem key={item.id} divider>
                    <ListItemText primary={item.doctor_name} secondary={`${item.hospital} — ${item.visit_type}`} />
                  </ListItem>
                ))}
                {!todaysVisits.length && (
                  <Typography variant="body2" color="text.secondary" p={2}>No visits logged today</Typography>
                )}
              </List>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" fontWeight={600} gutterBottom>Upcoming Follow-ups</Typography>
              <List dense>
                {upcomingFollowups.map((item) => (
                  <ListItem key={item.id} divider>
                    <ListItemText primary={item.doctor_name} secondary={item.scheduled_date} />
                    <Chip label={item.priority} size="small" color={item.priority === 'high' ? 'error' : 'default'} />
                  </ListItem>
                ))}
                {!upcomingFollowups.length && (
                  <Typography variant="body2" color="text.secondary" p={2}>No upcoming follow-ups</Typography>
                )}
              </List>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card sx={{ bgcolor: 'primary.main', color: 'white' }}>
            <CardContent>
              <Box display="flex" alignItems="center" gap={1} mb={2}>
                <LightbulbIcon />
                <Typography variant="h6" fontWeight={600}>AI Suggestions</Typography>
              </Box>
              <List dense>
                {aiSuggestions.map((suggestion, i) => (
                  <ListItem key={i} sx={{ color: 'white' }}>
                    <ListItemText primary={suggestion} />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}
