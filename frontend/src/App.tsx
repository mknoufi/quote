import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { useState } from 'react';
import NewQuotation from './components/NewQuotation';
import History from './components/History';
import Settings from './components/Settings';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState('new');

  const tabs = [
    { id: 'new', label: '➕ New Quotation', path: '/' },
    { id: 'history', label: '🗂️ History', path: '/history' },
    { id: 'settings', label: '⚙️ Settings', path: '/settings' },
  ];

  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <header className="bg-blue-600 text-white p-4">
          <h1 className="text-2xl font-bold">Lavanya Emart — Quotation System</h1>
        </header>
        <nav className="bg-white shadow-sm">
          <div className="flex space-x-4 p-4">
            {tabs.map((tab) => (
              <Link
                key={tab.id}
                to={tab.path}
                className={`px-4 py-2 rounded-lg transition-colors ${
                  activeTab === tab.id
                    ? 'bg-blue-100 text-blue-700'
                    : 'text-gray-700 hover:bg-gray-100'
                }`}
                onClick={() => setActiveTab(tab.id)}
              >
                {tab.label}
              </Link>
            ))}
          </div>
        </nav>
        <main className="p-6">
          <Routes>
            <Route path="/" element={<NewQuotation />} />
            <Route path="/history" element={<History />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
