import './App.css';
import './i18n';
import { BrowserRouter, Routes, Route, useLocation } from 'react-router-dom';
import Landing from './pages/Landing';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import Sadaqah from './pages/Sadaqah';
import GoodDeeds from './pages/GoodDeeds';
import Dhikr from './pages/Dhikr';
import Bereket from './pages/Bereket';
import BereketStats from './pages/BereketStats';
import Quran from './pages/Quran';
import QuranReader from './pages/QuranReader';
import PrayerTimes from './pages/PrayerTimes';
import Qibla from './pages/Qibla';
import Journal from './pages/Journal';
import Planner from './pages/Planner';
import AuthCallback from './components/AuthCallback';
import ProtectedRoute from './components/ProtectedRoute';

function AppRouter() {
  const location = useLocation();

  if (location.hash?.includes('session_id=') || location.search?.includes('session_id=')) {
    return <AuthCallback />;
  }

  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/auth-callback" element={<AuthCallback />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            {({ user }) => <Dashboard user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/sadaqah"
        element={
          <ProtectedRoute>
            {({ user }) => <Sadaqah user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/good-deeds"
        element={
          <ProtectedRoute>
            {({ user }) => <GoodDeeds user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/dhikr"
        element={
          <ProtectedRoute>
            {({ user }) => <Dhikr user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/bereket"
        element={
          <ProtectedRoute>
            {({ user }) => <Bereket user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/bereket/stats"
        element={
          <ProtectedRoute>
            {({ user }) => <BereketStats user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/quran"
        element={
          <ProtectedRoute>
            {({ user }) => <Quran user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/quran-reader"
        element={
          <ProtectedRoute>
            {({ user }) => <QuranReader user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/prayer-times"
        element={
          <ProtectedRoute>
            {({ user }) => <PrayerTimes user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/qibla"
        element={
          <ProtectedRoute>
            {({ user }) => <Qibla user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/journal"
        element={
          <ProtectedRoute>
            {({ user }) => <Journal user={user} />}
          </ProtectedRoute>
        }
      />
      <Route
        path="/planner"
        element={
          <ProtectedRoute>
            {({ user }) => <Planner user={user} />}
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <AppRouter />
      </BrowserRouter>
    </div>
  );
}

export default App;
