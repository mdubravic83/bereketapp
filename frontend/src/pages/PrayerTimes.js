import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { Clock, MapPin, Sun, Sunrise, Moon, CloudSun, Sunset, Settings, Plus, Minus } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const PRAYER_ICONS = {
  fajr: Sunrise,
  sunrise: Sun,
  dhuhr: CloudSun,
  asr: Sun,
  maghrib: Sunset,
  isha: Moon,
};

const PRAYER_NAMES = {
  en: {
    fajr: 'Fajr',
    sunrise: 'Sunrise',
    dhuhr: 'Dhuhr',
    asr: 'Asr',
    maghrib: 'Maghrib',
    isha: 'Isha',
  },
  hr: {
    fajr: 'Sabah',
    sunrise: 'Izlazak sunca',
    dhuhr: 'Podne',
    asr: 'Ikindija',
    maghrib: 'Akšam',
    isha: 'Jacija',
  },
};

const POPULAR_CITIES = [
  { city: 'Sarajevo', country: 'Bosnia and Herzegovina' },
  { city: 'Zagreb', country: 'Croatia' },
  { city: 'Mostar', country: 'Bosnia and Herzegovina' },
  { city: 'Tuzla', country: 'Bosnia and Herzegovina' },
  { city: 'Rijeka', country: 'Croatia' },
  { city: 'Split', country: 'Croatia' },
];

export default function PrayerTimes({ user }) {
  const { i18n } = useTranslation();
  const [city, setCity] = useState('Sarajevo');
  const [country, setCountry] = useState('Bosnia and Herzegovina');
  const [prayerData, setPrayerData] = useState(null);
  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showSettings, setShowSettings] = useState(false);

  const lang = i18n.language;

  useEffect(() => {
    fetchSettings();
  }, []);

  useEffect(() => {
    if (settings) {
      setCity(settings.default_city || 'Sarajevo');
      setCountry(settings.default_country || 'Bosnia and Herzegovina');
    }
  }, [settings]);

  useEffect(() => {
    if (city && country) {
      fetchPrayerTimes();
    }
  }, [city, country]);

  const fetchSettings = async () => {
    try {
      const response = await axios.get(`${API}/prayer-settings`, { withCredentials: true });
      setSettings(response.data);
    } catch (error) {
      console.error('Error fetching settings:', error);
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

  const fetchPrayerTimes = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(`${API}/prayer-times/city`, {
        params: { city, country },
        withCredentials: true,
      });
      setPrayerData(response.data);
    } catch (err) {
      console.error('Error fetching prayer times:', err);
      setError(lang === 'hr' ? 'Greška pri dohvaćanju vremena namaza' : 'Error fetching prayer times');
    } finally {
      setLoading(false);
    }
  };

  const fetchByGeolocation = async () => {
    if (!navigator.geolocation) {
      setError(lang === 'hr' ? 'Geolokacija nije podržana' : 'Geolocation not supported');
      return;
    }

    setLoading(true);
    setError(null);

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        try {
          const response = await axios.get(`${API}/prayer-times/coordinates`, {
            params: {
              latitude: position.coords.latitude,
              longitude: position.coords.longitude,
            },
            withCredentials: true,
          });
          setPrayerData(response.data);
        } catch (err) {
          console.error('Error fetching prayer times by coordinates:', err);
          setError(lang === 'hr' ? 'Greška pri dohvaćanju vremena namaza' : 'Error fetching prayer times');
        } finally {
          setLoading(false);
        }
      },
      (err) => {
        console.error('Geolocation error:', err);
        setError(lang === 'hr' ? 'Nije moguće dobiti lokaciju' : 'Unable to get location');
        setLoading(false);
      }
    );
  };

  const handleCitySelect = (selectedCity, selectedCountry) => {
    setCity(selectedCity);
    setCountry(selectedCountry);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    fetchPrayerTimes();
  };

  const adjustTime = (timeStr, minutes) => {
    if (!timeStr) return '--:--';
    const [hours, mins] = timeStr.split(':').map(Number);
    const totalMinutes = hours * 60 + mins + minutes;
    const newHours = Math.floor(totalMinutes / 60) % 24;
    const newMins = totalMinutes % 60;
    return `${String(newHours).padStart(2, '0')}:${String(newMins < 0 ? 60 + newMins : newMins).padStart(2, '0')}`;
  };

  const getCurrentPrayer = () => {
    if (!prayerData?.timings) return null;
    
    const now = new Date();
    const currentTime = now.getHours() * 60 + now.getMinutes();
    
    const prayers = ['fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha'];
    
    for (let i = prayers.length - 1; i >= 0; i--) {
      const timeStr = prayerData.timings[prayers[i]];
      if (timeStr) {
        const [hours, minutes] = timeStr.split(':').map(Number);
        const prayerTime = hours * 60 + minutes;
        if (currentTime >= prayerTime) {
          return prayers[i];
        }
      }
    }
    return 'isha';
  };

  const currentPrayer = getCurrentPrayer();
  const prayerOrder = ['fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha'];

  return (
    <Layout user={user}>
      <div className="max-w-4xl mx-auto px-6 py-8 md:py-12">
        <div className="mb-8 flex items-center justify-between">
          <div>
            <h1 className="text-3xl md:text-4xl font-heading font-bold text-[#292524] mb-2">
              {lang === 'hr' ? 'Vaktija' : 'Prayer Times'}
            </h1>
            <p className="text-[#57534E] font-body">
              {lang === 'hr'
                ? 'Dnevna vremena namaza za tvoju lokaciju'
                : 'Daily prayer times for your location'}
            </p>
          </div>
          <button
            onClick={() => setShowSettings(!showSettings)}
            data-testid="prayer-times-settings"
            className="p-3 bg-white border border-stone-200 rounded-xl hover:bg-stone-50 transition-all"
          >
            <Settings className="w-5 h-5 text-[#57534E]" />
          </button>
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
                {lang === 'hr' ? 'Lokacija' : 'Location'}
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={city}
                  onChange={(e) => setCity(e.target.value)}
                  data-testid="settings-city-input"
                  className="flex-1 px-4 py-2 bg-white border border-stone-200 rounded-lg"
                  placeholder={lang === 'hr' ? 'Grad' : 'City'}
                />
                <input
                  type="text"
                  value={country}
                  onChange={(e) => setCountry(e.target.value)}
                  data-testid="settings-country-input"
                  className="flex-1 px-4 py-2 bg-white border border-stone-200 rounded-lg"
                  placeholder={lang === 'hr' ? 'Država' : 'Country'}
                />
                <button
                  onClick={() => {
                    updateSettings({ default_city: city, default_country: country });
                    fetchPrayerTimes();
                  }}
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
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                {['fajr', 'dhuhr', 'asr', 'maghrib', 'isha'].map(prayer => {
                  const adjustmentKey = `${prayer}_adjustment`;
                  return (
                    <div key={prayer} className="bg-stone-50 rounded-xl p-3">
                      <p className="text-sm font-medium text-[#292524] mb-2 text-center">
                        {PRAYER_NAMES[lang]?.[prayer] || prayer}
                      </p>
                      <div className="flex items-center justify-center gap-2">
                        <button
                          onClick={() => updateSettings({ [adjustmentKey]: (settings?.[adjustmentKey] || 0) - 1 })}
                          data-testid={`decrease-${prayer}`}
                          className="w-8 h-8 bg-white border border-stone-200 rounded-full flex items-center justify-center hover:bg-stone-100 transition-all"
                        >
                          <Minus className="w-4 h-4" />
                        </button>
                        <span className="w-10 text-center font-semibold text-[#292524]">
                          {settings?.[adjustmentKey] || 0}
                        </span>
                        <button
                          onClick={() => updateSettings({ [adjustmentKey]: (settings?.[adjustmentKey] || 0) + 1 })}
                          data-testid={`increase-${prayer}`}
                          className="w-8 h-8 bg-white border border-stone-200 rounded-full flex items-center justify-center hover:bg-stone-100 transition-all"
                        >
                          <Plus className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {/* Location Selection */}
        <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card mb-6">
          <h2 className="text-lg font-heading font-semibold text-[#292524] mb-4 flex items-center gap-2">
            <MapPin className="w-5 h-5 text-primary" />
            {lang === 'hr' ? 'Odaberi lokaciju' : 'Select Location'}
          </h2>

          <div className="flex flex-wrap gap-2 mb-4">
            {POPULAR_CITIES.map((loc) => (
              <button
                key={`${loc.city}-${loc.country}`}
                onClick={() => handleCitySelect(loc.city, loc.country)}
                data-testid={`city-${loc.city.toLowerCase()}`}
                className={`px-3 py-1.5 rounded-full text-sm font-medium transition-all ${
                  city === loc.city && country === loc.country
                    ? 'bg-primary text-white'
                    : 'bg-stone-100 text-[#57534E] hover:bg-stone-200'
                }`}
              >
                {loc.city}
              </button>
            ))}
          </div>

          <button
            onClick={fetchByGeolocation}
            data-testid="use-geolocation"
            className="flex items-center gap-2 px-4 py-2 bg-accent/10 text-accent rounded-lg font-medium hover:bg-accent/20 transition-all"
          >
            <MapPin className="w-4 h-4" />
            {lang === 'hr' ? 'Koristi moju lokaciju' : 'Use my location'}
          </button>
        </div>

        {/* Prayer Times Display */}
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
          </div>
        ) : error ? (
          <div className="bg-red-50 border border-red-200 rounded-xl p-6 text-center">
            <p className="text-red-600">{error}</p>
          </div>
        ) : prayerData ? (
          <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card">
            {/* Header with date */}
            <div className="text-center mb-6 pb-6 border-b border-stone-200">
              <h2 className="text-2xl font-heading font-bold text-[#292524] mb-1">
                {prayerData.city || city}
              </h2>
              <p className="text-[#57534E]">{prayerData.date}</p>
              {prayerData.hijri_date && (
                <p className="text-sm text-primary mt-1">{prayerData.hijri_date}</p>
              )}
            </div>

            {/* Prayer Times Grid */}
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
              {prayerOrder.map((prayer) => {
                const Icon = PRAYER_ICONS[prayer] || Clock;
                const isCurrentPrayer = prayer === currentPrayer;
                const isSunrise = prayer === 'sunrise';
                const rawTime = prayerData.timings?.[prayer];
                const adjustmentKey = `${prayer}_adjustment`;
                const adjustment = settings?.[adjustmentKey] || 0;
                const displayTime = isSunrise ? rawTime : adjustTime(rawTime, adjustment);
                
                return (
                  <div
                    key={prayer}
                    data-testid={`prayer-time-${prayer}`}
                    className={`relative p-4 rounded-xl transition-all ${
                      isCurrentPrayer
                        ? 'bg-primary text-white shadow-lg scale-105'
                        : isSunrise
                        ? 'bg-amber-50 border border-amber-200'
                        : 'bg-stone-50 hover:bg-stone-100'
                    }`}
                  >
                    {isCurrentPrayer && (
                      <div className="absolute -top-2 -right-2 w-4 h-4 bg-accent rounded-full animate-pulse"></div>
                    )}
                    <div className="flex items-center gap-3">
                      <div className={`p-2 rounded-lg ${
                        isCurrentPrayer ? 'bg-white/20' : 
                        isSunrise ? 'bg-amber-100' : 'bg-primary/10'
                      }`}>
                        <Icon className={`w-5 h-5 ${
                          isCurrentPrayer ? 'text-white' : 
                          isSunrise ? 'text-amber-600' : 'text-primary'
                        }`} />
                      </div>
                      <div>
                        <p className={`text-sm font-medium ${
                          isCurrentPrayer ? 'text-white/80' : 
                          isSunrise ? 'text-amber-700' : 'text-[#57534E]'
                        }`}>
                          {PRAYER_NAMES[lang]?.[prayer] || prayer}
                        </p>
                        <p className={`text-xl font-bold ${
                          isCurrentPrayer ? 'text-white' : 
                          isSunrise ? 'text-amber-800' : 'text-[#292524]'
                        }`}>
                          {displayTime}
                        </p>
                        {!isSunrise && adjustment !== 0 && (
                          <p className="text-xs text-[#A8A29E]">
                            ({lang === 'hr' ? 'služb.' : 'official'}: {rawTime})
                          </p>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Info note */}
            <p className="text-center text-sm text-[#57534E] mt-6 pt-6 border-t border-stone-200">
              {lang === 'hr'
                ? 'Vremena su izračunata prema Islamic Society of North America (ISNA) metodi'
                : 'Times calculated using Islamic Society of North America (ISNA) method'}
            </p>
          </div>
        ) : null}
      </div>
    </Layout>
  );
}
