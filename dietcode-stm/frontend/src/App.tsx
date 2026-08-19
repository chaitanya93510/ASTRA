import { BrowserRouter, Routes, Route } from 'react-router-dom';
import DashboardLayout from './layouts/DashboardLayout';
import Overview from './pages/Overview';
import ConjunctionDetail from './pages/ConjunctionDetail';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<DashboardLayout />}>
          <Route index element={<Overview />} />
          <Route path="conjunctions" element={<Overview />} />
          <Route path="conjunctions/:id" element={<ConjunctionDetail />} />
          <Route path="analytics" element={<div className="panel"><h2 className="text-secondary">ANALYTICS (WIP)</h2></div>} />
          <Route path="system" element={<div className="panel"><h2 className="text-secondary">SYSTEM STATUS (WIP)</h2></div>} />
          <Route path="settings" element={<div className="panel"><h2 className="text-secondary">SETTINGS (WIP)</h2></div>} />
          <Route path="*" element={<div className="panel"><h2 className="text-danger">404 NOT FOUND</h2></div>} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
