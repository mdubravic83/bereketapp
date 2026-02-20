import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Home, Gem, Sparkles, LogOut, Globe, BookOpen, Clock, Compass, PenLine, Calendar } from 'lucide-react';
import axios from 'axios';
import { useLocation, useNavigate } from 'react-router-dom';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function Layout({ children, user }) {
  const location = useLocation();
  const navigate = useNavigate();
  const { t, i18n } = useTranslation();

  const handleLogout = async () => {
    try {
      await axios.post(`${API}/auth/logout`, {}, { withCredentials: true });
      navigate('/login', { replace: true });
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const toggleLanguage = () => {
    const newLang = i18n.language === 'en' ? 'hr' : 'en';
    i18n.changeLanguage(newLang);
    localStorage.setItem('language', newLang);
  };

  const navItems = [
    { path: '/dashboard', icon: Home, label: t('dashboard') },
    { path: '/prayer-times', icon: Clock, label: i18n.language === 'hr' ? 'Vaktija' : 'Prayer Times' },
    { path: '/quran-reader', icon: BookOpen, label: i18n.language === 'hr' ? 'Kuran' : 'Quran' },
    { path: '/dhikr', icon: Sparkles, label: i18n.language === 'hr' ? 'Zikr' : 'Dhikr' },
    { path: '/bereket', icon: Gem, label: i18n.language === 'hr' ? 'Bereket' : 'Barakah' },
    { path: '/journal', icon: PenLine, label: i18n.language === 'hr' ? 'Dnevnik' : 'Journal' },
    { path: '/planner', icon: Calendar, label: i18n.language === 'hr' ? 'Planer' : 'Planner' },
  ];

  return (
    <div className="min-h-screen bg-[#F5F5F4] grain-texture">
      {/* Desktop Header */}
      <header className="hidden md:block bg-white/80 backdrop-blur-sm border-b border-stone-200/60 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <Link to="/dashboard" className="flex items-center gap-3 hover:opacity-80 transition-opacity">
              <div className="w-10 h-10 bg-primary rounded-full flex items-center justify-center shadow-sm">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <h1 className="text-2xl font-heading font-semibold text-[#292524] tracking-tight">
                {t('app_name')}
              </h1>
            </Link>

            <nav className="flex items-center gap-1 bg-stone-100/50 p-1 rounded-full border border-stone-200/50">
              {navItems.map((item) => {
                 const isActive = location.pathname === item.path;
                 return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`flex items-center gap-2 px-4 py-2 rounded-full font-medium transition-all duration-300 ${
                      isActive
                        ? 'bg-primary text-white shadow-md transform scale-105'
                        : 'text-[#57534E] hover:bg-white hover:text-[#292524] hover:shadow-sm'
                    }`}
                  >
                    <item.icon className="w-4 h-4" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </nav>

            <div className="flex items-center gap-3">
              <button
                onClick={toggleLanguage}
                className="flex items-center gap-2 px-3 py-2 rounded-full hover:bg-stone-100 transition-all text-[#57534E] border border-transparent hover:border-stone-200"
                title={t('language')}
              >
                <Globe className="w-4 h-4" />
                <span className="text-sm font-medium">
                  {i18n.language.toUpperCase()}
                </span>
              </button>
              <button
                onClick={handleLogout}
                className="flex items-center gap-2 px-4 py-2 rounded-full bg-stone-100 text-[#292524] hover:bg-stone-200 transition-all font-medium text-sm"
              >
                <LogOut className="w-4 h-4" />
                <span>{t('logout')}</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="pb-24 md:pb-12 pt-4 md:pt-8 min-h-[calc(100vh-80px)]">{children}</main>

      {/* Mobile Bottom Navigation */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 bg-white/95 backdrop-blur-xl border-t border-stone-200/60 pb-safe z-50 shadow-[0_-4px_20px_rgba(0,0,0,0.05)]">
        <div className="flex justify-around items-center h-16 px-2">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex flex-col items-center justify-center w-full h-full gap-1 transition-all duration-300 ${
                  isActive ? 'text-primary' : 'text-stone-400 hover:text-stone-600'
                }`}
              >
                <div className={`p-1.5 rounded-xl transition-all duration-300 ${
                  isActive ? 'bg-primary/10 translate-y-[-2px]' : 'bg-transparent'
                }`}>
                  <item.icon className={`w-5 h-5 ${isActive ? 'fill-current' : ''}`} />
                </div>
                <span className={`text-[10px] font-medium tracking-wide transition-all ${
                  isActive ? 'text-primary font-bold' : ''
                }`}>
                  {item.label}
                </span>
              </Link>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
