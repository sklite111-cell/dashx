import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import MetalsHubPage from './pages/MetalsHubPage';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/miro" element={<MetalsHubPage />} />
        <Route path="/" element={<Navigate to="/miro?sym=GC&model=legacy" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
