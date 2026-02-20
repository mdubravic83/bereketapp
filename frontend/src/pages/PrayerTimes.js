import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { Clock, MapPin, Sun, Sunrise, Moon, CloudSun, Sunset } from 'lucide-react';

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
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [useGeolocation, setUseGeolocation] = useState(false);

  const lang = i18n.language;

  useEffect(() => {
    fetchPrayerTimes();
  }, []);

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
    setUseGeolocation(true);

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
    setUseGeolocation(false);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    fetchPrayerTimes();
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

  return (
    <Layout user={user}>
      <div className="max-w-4xl mx-auto px-6 py-8 md:py-12">
        <div className="mb-8">
          <h1 className="text-3xl md:text-4xl font-heading font-bold text-[#292524] mb-2">
            {lang === 'hr' ? 'Vaktija' : 'Prayer Times'}
          </h1>
          <p className="text-[#57534E] font-body">
            {lang === 'hr'
              ? 'Dnevna vremena namaza za tvoju lokaciju'
              : 'Daily prayer times for your location'}
          </p>
        </div>

        {/* Location Selection */}
        <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card mb-6">
          <h2 className="text-lg font-heading font-semibold text-[#292524] mb-4 flex items-center gap-2">
            <MapPin className="w-5 h-5 text-primary" />
            {lang === 'hr' ? 'Odaberi lokaciju' : 'Select Location'}
          </h2>

          <form onSubmit={handleSubmit} className="flex flex-col md:flex-row gap-4 mb-4">
            <input
              type="text"
              value={city}
              onChange={(e) => setCity(e.target.value)}
              placeholder={lang === 'hr' ? 'Grad' : 'City'}
              data-testid="city-input"
              className="flex-1 px-4 py-3 bg-white border border-stone-200 rounded-lg outline-none focus:border-primary focus:ring-2 focus:ring-primary/20 transition-all"
            />
            <input
              type="text"
              value={country}
              onChange={(e) => setCountry(e.target.value)}
              placeholder={lang === 'hr' ? 'Država' : 'Country'}
              data-testid="country-input"
              className="flex-1 px-4 py-3 bg-white border border-stone-200 rounded-lg outline-none focus:border-primary focus:ring-2 focus:ring-primary/20 transition-all"
            />
            <button
              type="submit"
              data-testid="search-prayer-times"
              className="px-6 py-3 bg-primary text-white rounded-lg font-medium hover:bg-primary/90 transition-all active:scale-95"
            >
              {lang === 'hr' ? 'Traži' : 'Search'}
            </button>
          </form>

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
                {prayerData.city || (lang === 'hr' ? 'Vaša lokacija' : 'Your Location')}
              </h2>
              <p className="text-[#57534E]">{prayerData.date}</p>
              {prayerData.hijri_date && (
                <p className="text-sm text-primary mt-1">{prayerData.hijri_date}</p>
              )}
            </div>

            {/* Prayer Times Grid */}
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
              {Object.entries(prayerData.timings).map(([prayer, time]) => {
                const Icon = PRAYER_ICONS[prayer] || Clock;
                const isCurrentPrayer = prayer === currentPrayer;
                
                return (
                  <div
                    key={prayer}
                    data-testid={`prayer-time-${prayer}`}
                    className={`relative p-4 rounded-xl transition-all ${
                      isCurrentPrayer
                        ? 'bg-primary text-white shadow-lg scale-105'
                        : 'bg-stone-50 hover:bg-stone-100'
                    }`}
                  >
                    {isCurrentPrayer && (
                      <div className="absolute -top-2 -right-2 w-4 h-4 bg-accent rounded-full animate-pulse"></div>
                    )}
                    <div className="flex items-center gap-3">
                      <div className={`p-2 rounded-lg ${isCurrentPrayer ? 'bg-white/20' : 'bg-primary/10'}`}>
                        <Icon className={`w-5 h-5 ${isCurrentPrayer ? 'text-white' : 'text-primary'}`} />
                      </div>
                      <div>
                        <p className={`text-sm font-medium ${isCurrentPrayer ? 'text-white/80' : 'text-[#57534E]'}`}>
                          {PRAYER_NAMES[lang]?.[prayer] || prayer}
                        </p>
                        <p className={`text-xl font-bold ${isCurrentPrayer ? 'text-white' : 'text-[#292524]'}`}>
                          {time}
                        </p>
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
