import React from 'react';
import ReactDOM from 'react-dom/client';
import { Provider } from 'react-redux';
import { BrowserRouter } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import App from './App';
import store from './store/store';
import { createAppTheme } from './theme/theme';

const rootElement = document.getElementById('root');
const root = ReactDOM.createRoot(rootElement);

function Main() {
  const [darkMode, setDarkMode] = React.useState(false);
  const theme = createTheme(createAppTheme(darkMode ? 'dark' : 'light'));

  return (
    <Provider store={store}>
      <BrowserRouter>
        <ThemeProvider theme={theme}>
          <CssBaseline />
          <App darkMode={darkMode} onToggleDarkMode={() => setDarkMode(!darkMode)} />
        </ThemeProvider>
      </BrowserRouter>
    </Provider>
  );
}

root.render(<Main />);
