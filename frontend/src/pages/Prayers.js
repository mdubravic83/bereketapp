import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { BookMarked, Check, Clock, Settings, MapPin, Plus, Minus } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const PRAYER_NAMES = {
  en: { fajr: 'Fajr', dhuhr: 'Dhuhr', asr: 'Asr', maghrib: 'Maghrib', isha: 'Isha' },
  hr: { fajr: 'Sabah', dhuhr: 'Podne', asr: 'Ikindija', maghrib: 'Akšam', isha: 'Jacija' },
};

export default function Prayers({ user }) {
  const { t, i18n } = useTranslation();
  const lang = i18n.language;
  
  const [prayers, setPrayers] = useState(null);
  const [prayerTimes, setPrayerTimes] = useState(null);
  const [settings, setSettings] = useState(null);
  const [updating, setUpdating] = useState(null);
  const [showSettings, setShowSettings] = useState(false);
  const [loadingTimes, setLoadingTimes] = useState(false);

  useEffect(() => {
    fetchPrayers();
    fetchSettings();
  }, []);

  useEffect(() => {
    if (settings) {
      fetchPrayerTimes();
    }
  }, [settings]);

  const fetchPrayers = async () => {
    try {
      const response = await axios.get(`${API}/prayers/today`, { withCredentials: true });
      setPrayers(response.data);
    } catch (error) {
      console.error('Error fetching prayers:', error);
    }
  };

  const fetchSettings = async () => {
    try {
      const response = await axios.get(`${API}/prayer-settings`, { withCredentials: true });
      setSettings(response.data);
    } catch (error) {
      console.error('Error fetching settings:', error);
    }
  };

  const fetchPrayerTimes = async () => {
    if (!settings) return;
    setLoadingTimes(true);
    try {
      const response = await axios.get(`${API}/prayer-times/city`, {
        params: { city: settings.default_city, country: settings.default_country },
        withCredentials: true,
      });
      setPrayerTimes(response.data);
    } catch (error) {
      console.error('Error fetching prayer times:', error);
    } finally {
      setLoadingTimes(false);
    }
  };

  const updateSettings = async (updates) => {
    try {
      const response = await axios.post(`${API}/prayer-settings`, updates, { withCredentials: true });
      setSettings(response.data);
    } catch (error) {
      console.error('Error updating settings:', error);
    }
  };

  const togglePrayer = async (prayerName) => {
    if (!prayers) return;
    setUpdating(prayerName);
    try {
      const response = await axios.post(
        `${API}/prayers/update`,
        { prayer_name: prayerName, completed: !prayers[prayerName] },
        { withCredentials: true }
      );
      setPrayers(response.data);
    } catch (error) {
      console.error('Error updating prayer:', error);
    } finally {
      setUpdating(null);
    }
  };

  const adjustTime = (timeStr, minutes) => {
    if (!timeStr) return '--:--';
    const [hours, mins] = timeStr.split(':').map(Number);
    const totalMinutes = hours * 60 + mins + minutes;
    const newHours = Math.floor(totalMinutes / 60) % 24;
    const newMins = totalMinutes % 60;
    return `${String(newHours).padStart(2, '0')}:${String(newMins < 0 ? 60 + newMins : newMins).padStart(2, '0')}`;
  };

  const prayersList = [
    { name: 'fajr', key: 'fajr_adjustment' },
    { name: 'dhuhr', key: 'dhuhr_adjustment' },
    { name: 'asr', key: 'asr_adjustment' },
    { name: 'maghrib', key: 'maghrib_adjustment' },
    { name: 'isha', key: 'isha_adjustment' },
  ];

  const completedCount = prayers
    ? ['fajr', 'dhuhr', 'asr', 'maghrib', 'isha'].filter(p => prayers[p] === true).length
    : 0;

  return (
    <Layout user={user}>
      <div className="max-w-4xl mx-auto px-6 py-8 md:py-12">
        {/* Header */}
        <div
          className="mb-8 relative rounded-2xl overflow-hidden"
          style={{
            backgroundImage: 'url(https://images.pexels.com/photos/12947246/pexels-photo-12947246.jpeg)',
            backgroundSize: 'cover',
            backgroundPosition: 'center',
            minHeight: '200px',
          }}
        >
          <div className="absolute inset-0 bg-gradient-to-r from-[#292524]/80 to-[#292524]/40 backdrop-blur-sm"></div>
          <div className="relative z-10 p-8">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-12 h-12 bg-white/20 backdrop-blur-sm rounded-full flex items-center justify-center">
                  <BookMarked className="w-6 h-6 text-white" />
                </div>
                <h1 className="text-3xl md:text-4xl font-heading font-bold text-white">
                  {lang === 'hr' ? 'Namaz' : 'Prayers'}
                </h1>
              </div>
              <button
                onClick={() => setShowSettings(!showSettings)}
                data-testid="prayer-settings-toggle"
                className="p-3 bg-white/20 backdrop-blur-sm rounded-full hover:bg-white/30 transition-all"
              >
                <Settings className="w-5 h-5 text-white" />
              </button>
            </div>
            <p className="text-white/90 font-body">
              {lang === 'hr' ? 'Prati svojih 5 dnevnih namaza' : 'Track your 5 daily prayers'}
            </p>
            <div className="mt-4 flex items-center gap-4">
              <div className="inline-flex items-center gap-2 bg-white/20 backdrop-blur-sm px-4 py-2 rounded-full">
                <span className="text-white font-medium">{lang === 'hr' ? 'Danas:' : 'Today:'}</span>
                <span className="text-white font-bold" data-testid="prayers-completed-count">
                  {completedCount}/5
                </span>
              </div>
              {prayerTimes && (
                <div className="inline-flex items-center gap-2 bg-white/20 backdrop-blur-sm px-4 py-2 rounded-full">
                  <MapPin className="w-4 h-4 text-white" />
                  <span className="text-white text-sm">{settings?.default_city}</span>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Settings Panel */}
        {showSettings && (
          <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card mb-6">
            <h2 className="text-lg font-heading font-semibold text-[#292524] mb-4 flex items-center gap-2">
              <Settings className="w-5 h-5 text-primary" />
              {lang === 'hr' ? 'Postavke vaktije' : 'Prayer Time Settings'}
            </h2>

            {/* City Selection */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-[#292524] mb-2">
                {lang === 'hr' ? 'Grad' : 'City'}
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={settings?.default_city || ''}
                  onChange={(e) => setSettings(prev => ({ ...prev, default_city: e.target.value }))}
                  data-testid="city-input"
                  className="flex-1 px-4 py-2 bg-white border border-stone-200 rounded-lg"
                />
                <input
                  type="text"
                  value={settings?.default_country || ''}
                  onChange={(e) => setSettings(prev => ({ ...prev, default_country: e.target.value }))}
                  data-testid="country-input"
                  className="flex-1 px-4 py-2 bg-white border border-stone-200 rounded-lg"
                />
                <button
                  onClick={() => updateSettings({ 
                    default_city: settings?.default_city, 
                    default_country: settings?.default_country 
                  })}
                  data-testid="save-location"
                  className="px-4 py-2 bg-primary text-white rounded-lg font-medium hover:bg-primary/90 transition-all"
                >
                  {lang === 'hr' ? 'Spremi' : 'Save'}
                </button>
              </div>
            </div>

            {/* Time Adjustments */}
            <div>
              <label className="block text-sm font-medium text-[#292524] mb-3">
                {lang === 'hr' ? 'Korekcija vremena (minuta)' : 'Time Adjustments (minutes)'}
              </label>
              <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                {prayersList.map(prayer => (
                  <div key={prayer.name} className="bg-stone-50 rounded-xl p-3">
                    <p className="text-sm font-medium text-[#292524] mb-2 text-center">
                      {PRAYER_NAMES[lang]?.[prayer.name] || prayer.name}
                    </p>
                    <div className="flex items-center justify-center gap-2">
                      <button
                        onClick={() => updateSettings({ 
                          [prayer.key]: (settings?.[prayer.key] || 0) - 1 
                        })}
                        data-testid={`decrease-${prayer.name}`}
                        className="w-8 h-8 bg-white border border-stone-200 rounded-full flex items-center justify-center hover:bg-stone-100 transition-all"
                      >
                        <Minus className="w-4 h-4" />
                      </button>
                      <span className="w-10 text-center font-semibold text-[#292524]">
                        {settings?.[prayer.key] || 0}
                      </span>
                      <button
                        onClick={() => updateSettings({ 
                          [prayer.key]: (settings?.[prayer.key] || 0) + 1 
                        })}
                        data-testid={`increase-${prayer.name}`}
                        className="w-8 h-8 bg-white border border-stone-200 rounded-full flex items-center justify-center hover:bg-stone-100 transition-all"
                      >
                        <Plus className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Prayer List with Times */}
        <div className="space-y-4">
          {prayersList.map((prayer) => {
            const rawTime = prayerTimes?.timings?.[prayer.name];
            const adjustment = settings?.[prayer.key] || 0;
            const adjustedTime = adjustTime(rawTime, adjustment);
            
            return (
              <div
                key={prayer.name}
                className={`prayer-card bg-white border-l-4 ${
                  prayers?.[prayer.name] ? 'border-primary' : 'border-stone-200'
                } rounded-xl p-6 shadow-card hover:shadow-md transition-all duration-300`}
                data-testid={`prayer-item-${prayer.name}`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-1">
                      <h3 className="text-xl font-heading font-semibold text-[#292524] capitalize">
                        {PRAYER_NAMES[lang]?.[prayer.name] || prayer.name}
                      </h3>
                      {adjustment !== 0 && (
                        <span className="text-xs px-2 py-0.5 bg-accent/10 text-accent rounded-full">
                          {adjustment > 0 ? '+' : ''}{adjustment} min
                        </span>
                      )}
                    </div>
                    <div className="flex items-center gap-2 text-[#57534E]">
                      <Clock className="w-4 h-4" />
                      <span className="text-lg font-medium">
                        {loadingTimes ? '...' : adjustedTime}
                      </span>
                      {rawTime && adjustment !== 0 && (
                        <span className="text-sm text-[#A8A29E]">
                          ({lang === 'hr' ? 'službeno' : 'official'}: {rawTime})
                        </span>
                      )}
                    </div>
                  </div>

                  <button
                    onClick={() => togglePrayer(prayer.name)}
                    disabled={updating === prayer.name}
                    data-testid={`toggle-prayer-${prayer.name}`}
                    className={`w-16 h-16 rounded-full flex items-center justify-center transition-all active:scale-95 ${
                      prayers?.[prayer.name]
                        ? 'bg-primary text-white'
                        : 'bg-stone-100 text-[#A8A29E] hover:bg-stone-200'
                    } disabled:opacity-50 disabled:cursor-not-allowed`}
                  >
                    {updating === prayer.name ? (
                      <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-current"></div>
                    ) : prayers?.[prayer.name] ? (
                      <Check className="w-8 h-8" />
                    ) : (
                      <div className="w-8 h-8 rounded-full border-2 border-current"></div>
                    )}
                  </button>
                </div>

                {prayers?.[prayer.name] && (
                  <div className="mt-4 pt-4 border-t border-stone-100">
                    <span className="text-sm text-primary font-medium flex items-center gap-2">
                      <Check className="w-4 h-4" />
                      {lang === 'hr' ? 'Obavljeno — Allah ti primio' : 'Completed — May Allah accept it'}
                    </span>
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {/* All Prayers Completed */}
        {completedCount === 5 && (
          <div className="mt-8 bg-accent/10 border border-accent/20 rounded-2xl p-6 text-center">
            <div className="text-4xl mb-2">✨</div>
            <h3 className="text-xl font-heading font-semibold text-[#292524] mb-2">
              {lang === 'hr' ? 'Elhamdulillah!' : 'Alhamdulillah!'}
            </h3>
            <p className="text-[#57534E] font-body">
              {lang === 'hr' 
                ? 'Obavio si svih 5 namaza danas. Allah te blagoslovio!' 
                : 'You have completed all 5 prayers today. May Allah bless you!'}
            </p>
          </div>
        )}
      </div>
    </Layout>
  );
}
