import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { toast } from 'sonner';
import { 
  Calendar, Plus, Trash2, Check, Clock, Download,
  ChevronLeft, ChevronRight, Bell, Repeat, Link2, Sun, Moon, Sunrise
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const EVENT_TYPES = [
  { id: 'prayer', label_en: 'Prayer', label_hr: 'Namaz', color: 'bg-green-500', icon: '🕌' },
  { id: 'quran', label_en: 'Quran', label_hr: 'Kuran', color: 'bg-blue-500', icon: '📖' },
  { id: 'dhikr', label_en: 'Dhikr', label_hr: 'Zikr', color: 'bg-purple-500', icon: '📿' },
  { id: 'sadaqah', label_en: 'Sadaqah', label_hr: 'Sadaka', color: 'bg-pink-500', icon: '💝' },
  { id: 'learning', label_en: 'Learning', label_hr: 'Učenje', color: 'bg-yellow-500', icon: '📚' },
  { id: 'general', label_en: 'General', label_hr: 'Općenito', color: 'bg-stone-500', icon: '📌' },
];

const PRAYER_NAMES = {
  Fajr: { en: 'Fajr', hr: 'Sabah', icon: '🌅' },
  Sunrise: { en: 'Sunrise', hr: 'Izlazak sunca', icon: '☀️' },
  Dhuhr: { en: 'Dhuhr', hr: 'Podne', icon: '🌞' },
  Asr: { en: 'Asr', hr: 'Ikindija', icon: '🌤️' },
  Maghrib: { en: 'Maghrib', hr: 'Akšam', icon: '🌅' },
  Isha: { en: 'Isha', hr: 'Jacija', icon: '🌙' },
};

const RECURRENCE_OPTIONS = [
  { value: '', label_en: 'No repeat', label_hr: 'Bez ponavljanja' },
  { value: 'FREQ=DAILY', label_en: 'Daily', label_hr: 'Dnevno' },
  { value: 'FREQ=WEEKLY', label_en: 'Weekly', label_hr: 'Tjedno' },
  { value: 'FREQ=MONTHLY', label_en: 'Monthly', label_hr: 'Mjesečno' },
];

export default function Planner({ user }) {
  const { i18n } = useTranslation();
  const lang = i18n.language;
  
  const [events, setEvents] = useState([]);
  const [prayerTimes, setPrayerTimes] = useState(null);
  const [prayerLog, setPrayerLog] = useState(null);
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);
  const [showModal, setShowModal] = useState(false);
  const [editingEvent, setEditingEvent] = useState(null);
  const [customActivities, setCustomActivities] = useState([]);
  const [viewMode, setViewMode] = useState('day'); // 'day', 'week', 'month'
  const [showPrayerTimes, setShowPrayerTimes] = useState(true);
  
  const [newEvent, setNewEvent] = useState({
    title: '',
    description: '',
    start_time: '',
    end_time: '',
    event_type: 'general',
    is_recurring: false,
    recurrence_rule: '',
    reminder_minutes: null,
    bereket_activity_id: null
  });

  useEffect(() => {
    fetchEvents();
    fetchCustomActivities();
    fetchPrayerTimes();
    fetchPrayerLog();
  }, []);

  useEffect(() => {
    fetchEvents();
    fetchPrayerTimes(); // Always fetch prayer times for the add prayers button
    if (viewMode === 'day') {
      fetchPrayerLog();
    }
  }, [selectedDate, viewMode]);

  const fetchPrayerTimes = async () => {
    try {
      // Get user's prayer settings for city
      const settingsRes = await axios.get(`${API}/prayertimes/settings`, { withCredentials: true });
      const city = settingsRes.data?.city || 'Sarajevo';
      const country = settingsRes.data?.country || 'Bosnia and Herzegovina';
      const adjustments = settingsRes.data?.adjustments || {};
      
      // Parse date for API
      const dateObj = new Date(selectedDate);
      const day = dateObj.getDate();
      const month = dateObj.getMonth() + 1;
      const year = dateObj.getFullYear();
      
      // Fetch prayer times for that city and date
      const response = await axios.get(`${API}/prayer-times/city`, {
        params: { city, country, day, month, year },
        withCredentials: true
      });
      
      if (response.data?.timings) {
        // Apply adjustments
        const timings = { ...response.data.timings };
        Object.keys(adjustments).forEach(prayer => {
          if (timings[prayer] && adjustments[prayer]) {
            const [hours, minutes] = timings[prayer].split(':').map(Number);
            const totalMinutes = hours * 60 + minutes + adjustments[prayer];
            const newHours = Math.floor(totalMinutes / 60) % 24;
            const newMinutes = totalMinutes % 60;
            timings[prayer] = `${String(newHours).padStart(2, '0')}:${String(newMinutes).padStart(2, '0')}`;
          }
        });
        setPrayerTimes(timings);
        console.log('Prayer times loaded:', timings);
      }
    } catch (error) {
      console.error('Error fetching prayer times:', error);
      // Fallback - try without settings
      try {
        const dateObj = new Date(selectedDate);
        const response = await axios.get(`${API}/prayer-times/city`, {
          params: { 
            city: 'Sarajevo', 
            country: 'Bosnia and Herzegovina',
            day: dateObj.getDate(),
            month: dateObj.getMonth() + 1,
            year: dateObj.getFullYear()
          },
          withCredentials: true
        });
        if (response.data?.timings) {
          setPrayerTimes(response.data.timings);
          console.log('Prayer times loaded (fallback):', response.data.timings);
        }
      } catch (fallbackError) {
        console.error('Fallback also failed:', fallbackError);
      }
    }
  };

  const fetchPrayerLog = async () => {
    try {
      const response = await axios.get(`${API}/prayers/today`, { withCredentials: true });
      setPrayerLog(response.data);
    } catch (error) {
      console.error('Error fetching prayer log:', error);
    }
  };

  const isPrayerCompleted = (prayerName) => {
    return prayerLog?.completed_prayers?.includes(prayerName.toLowerCase());
  };

  const togglePrayer = async (prayerName) => {
    try {
      await axios.post(`${API}/prayers/toggle`, {
        prayer: prayerName.toLowerCase()
      }, { withCredentials: true });
      toast.success(
        isPrayerCompleted(prayerName) 
          ? (lang === 'hr' ? `${prayerName} uklonjen` : `${prayerName} removed`)
          : (lang === 'hr' ? `${prayerName} obavljen!` : `${prayerName} completed!`)
      );
      fetchPrayerLog();
    } catch (error) {
      console.error('Error toggling prayer:', error);
    }
  };

  const fetchEvents = async () => {
    try {
      let startDate = selectedDate;
      let endDate = selectedDate;
      
      if (viewMode === 'week') {
        const start = new Date(selectedDate);
        start.setDate(start.getDate() - start.getDay());
        const end = new Date(start);
        end.setDate(end.getDate() + 6);
        startDate = start.toISOString().split('T')[0];
        endDate = end.toISOString().split('T')[0];
      } else if (viewMode === 'month') {
        const start = new Date(selectedDate);
        start.setDate(1);
        const end = new Date(start.getFullYear(), start.getMonth() + 1, 0);
        startDate = start.toISOString().split('T')[0];
        endDate = end.toISOString().split('T')[0];
      }
      
      const response = await axios.get(`${API}/planner/events?start_date=${startDate}&end_date=${endDate}`, { 
        withCredentials: true 
      });
      setEvents(response.data || []);
    } catch (error) {
      console.error('Error fetching events:', error);
    }
  };

  const fetchCustomActivities = async () => {
    try {
      const response = await axios.get(`${API}/bereket/custom-activities`, { withCredentials: true });
      setCustomActivities(response.data || []);
    } catch (error) {
      console.error('Error fetching custom activities:', error);
    }
  };

  const addPrayersToPlanner = async () => {
    if (!prayerTimes) {
      toast.error(lang === 'hr' ? 'Vaktija nije učitana' : 'Prayer times not loaded');
      return;
    }

    const prayersToAdd = ['Fajr', 'Dhuhr', 'Asr', 'Maghrib', 'Isha'];
    const prayerLabels = {
      Fajr: { en: 'Fajr Prayer', hr: 'Sabah namaz' },
      Dhuhr: { en: 'Dhuhr Prayer', hr: 'Podne namaz' },
      Asr: { en: 'Asr Prayer', hr: 'Ikindija namaz' },
      Maghrib: { en: 'Maghrib Prayer', hr: 'Akšam namaz' },
      Isha: { en: 'Isha Prayer', hr: 'Jacija namaz' },
    };

    let addedCount = 0;
    
    for (const prayer of prayersToAdd) {
      const timeKey = prayer.toLowerCase();
      const prayerTime = prayerTimes[timeKey];
      
      if (!prayerTime) continue;
      
      // Create event for each prayer
      const eventData = {
        title: lang === 'hr' ? prayerLabels[prayer].hr : prayerLabels[prayer].en,
        description: lang === 'hr' ? 'Dnevni namaz' : 'Daily prayer',
        start_time: `${selectedDate}T${prayerTime}`,
        end_time: `${selectedDate}T${prayerTime}`,
        event_type: 'prayer',
        is_recurring: false,
        recurrence_rule: '',
        reminder_minutes: 15,
        bereket_activity_id: null
      };

      try {
        await axios.post(`${API}/planner/events`, eventData, { withCredentials: true });
        addedCount++;
      } catch (error) {
        console.error(`Error adding ${prayer}:`, error);
      }
    }

    if (addedCount > 0) {
      toast.success(
        lang === 'hr' 
          ? `${addedCount} namaza dodano u planer!` 
          : `${addedCount} prayers added to planner!`
      );
      fetchEvents();
    } else {
      toast.error(lang === 'hr' ? 'Greška pri dodavanju namaza' : 'Error adding prayers');
    }
  };

  const saveEvent = async () => {
    if (!newEvent.title) {
      toast.error(lang === 'hr' ? 'Dodaj naslov' : 'Add a title');
      return;
    }

    try {
      if (editingEvent) {
        await axios.put(`${API}/planner/events/${editingEvent.event_id}`, newEvent, { withCredentials: true });
        toast.success(lang === 'hr' ? 'Događaj ažuriran!' : 'Event updated!');
      } else {
        await axios.post(`${API}/planner/events`, newEvent, { withCredentials: true });
        toast.success(lang === 'hr' ? 'Događaj dodan!' : 'Event added!');
      }
      
      setShowModal(false);
      setEditingEvent(null);
      resetNewEvent();
      fetchEvents();
    } catch (error) {
      console.error('Error saving event:', error);
      toast.error(lang === 'hr' ? 'Greška pri spremanju' : 'Error saving');
    }
  };

  const deleteEvent = async (eventId) => {
    if (!confirm(lang === 'hr' ? 'Obriši događaj?' : 'Delete event?')) return;
    
    try {
      await axios.delete(`${API}/planner/events/${eventId}`, { withCredentials: true });
      toast.success(lang === 'hr' ? 'Događaj obrisan!' : 'Event deleted!');
      fetchEvents();
    } catch (error) {
      console.error('Error deleting event:', error);
    }
  };

  const toggleComplete = async (eventId) => {
    try {
      const response = await axios.put(`${API}/planner/events/${eventId}/complete`, {}, { withCredentials: true });
      if (response.data.completed) {
        toast.success(lang === 'hr' ? 'Označeno kao završeno! +bodovi' : 'Marked complete! +points');
      }
      fetchEvents();
    } catch (error) {
      console.error('Error toggling complete:', error);
    }
  };

  const exportIcal = async () => {
    try {
      const response = await axios.get(`${API}/planner/export/ical`, { 
        withCredentials: true,
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'bereket-planner.ics');
      document.body.appendChild(link);
      link.click();
      link.remove();
      
      toast.success(lang === 'hr' ? 'Kalendar izvezen!' : 'Calendar exported!');
    } catch (error) {
      console.error('Error exporting:', error);
      toast.error(lang === 'hr' ? 'Greška pri izvozu' : 'Error exporting');
    }
  };

  const resetNewEvent = () => {
    setNewEvent({
      title: '',
      description: '',
      start_time: `${selectedDate}T09:00`,
      end_time: `${selectedDate}T10:00`,
      event_type: 'general',
      is_recurring: false,
      recurrence_rule: '',
      reminder_minutes: null,
      bereket_activity_id: null
    });
  };

  const openNewEventModal = () => {
    resetNewEvent();
    setNewEvent(prev => ({
      ...prev,
      start_time: `${selectedDate}T09:00`,
      end_time: `${selectedDate}T10:00`
    }));
    setShowModal(true);
  };

  const openEditModal = (event) => {
    setEditingEvent(event);
    setNewEvent({
      title: event.title,
      description: event.description || '',
      start_time: event.start_time,
      end_time: event.end_time || '',
      event_type: event.event_type,
      is_recurring: event.is_recurring,
      recurrence_rule: event.recurrence_rule || '',
      reminder_minutes: event.reminder_minutes,
      bereket_activity_id: event.bereket_activity_id
    });
    setShowModal(true);
  };

  const navigateDate = (direction) => {
    const current = new Date(selectedDate);
    if (viewMode === 'day') {
      current.setDate(current.getDate() + direction);
    } else if (viewMode === 'week') {
      current.setDate(current.getDate() + (direction * 7));
    } else {
      current.setMonth(current.getMonth() + direction);
    }
    setSelectedDate(current.toISOString().split('T')[0]);
  };

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString(lang === 'hr' ? 'hr-HR' : 'en-US', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  const formatTime = (timeStr) => {
    if (!timeStr) return '';
    const date = new Date(timeStr);
    return date.toLocaleTimeString(lang === 'hr' ? 'hr-HR' : 'en-US', {
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getEventTypeInfo = (typeId) => EVENT_TYPES.find(t => t.id === typeId) || EVENT_TYPES[5];

  const todayEvents = events.filter(e => e.start_time?.startsWith(selectedDate));

  return (
    <Layout user={user}>
      <div className="max-w-4xl mx-auto px-6 py-8 md:py-12">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <div className="w-12 h-12 bg-accent/10 rounded-xl flex items-center justify-center">
                <Calendar className="w-6 h-6 text-accent" />
              </div>
              <h1 className="text-3xl font-heading font-bold text-[#292524]">
                {lang === 'hr' ? 'Bereket Planer' : 'Barakah Planner'}
              </h1>
            </div>
            <p className="text-[#57534E]">
              {lang === 'hr' ? 'Planiraj svoje duhovne aktivnosti' : 'Plan your spiritual activities'}
            </p>
          </div>
          
          <div className="flex gap-2">
            <button
              onClick={exportIcal}
              className="px-4 py-2 bg-stone-100 text-[#57534E] rounded-lg hover:bg-stone-200 flex items-center gap-2"
            >
              <Download className="w-4 h-4" />
              <span className="hidden sm:inline">iCal</span>
            </button>
            <button
              onClick={openNewEventModal}
              className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 flex items-center gap-2"
            >
              <Plus className="w-4 h-4" />
              {lang === 'hr' ? 'Novi' : 'New'}
            </button>
          </div>
        </div>

        {/* View Mode Toggle */}
        <div className="flex justify-center mb-6">
          <div className="inline-flex bg-stone-100 p-1 rounded-xl">
            {['day', 'week', 'month'].map(mode => (
              <button
                key={mode}
                onClick={() => setViewMode(mode)}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                  viewMode === mode ? 'bg-white text-primary shadow-sm' : 'text-[#57534E]'
                }`}
              >
                {mode === 'day' ? (lang === 'hr' ? 'Dan' : 'Day') :
                 mode === 'week' ? (lang === 'hr' ? 'Tjedan' : 'Week') :
                 (lang === 'hr' ? 'Mjesec' : 'Month')}
              </button>
            ))}
          </div>
        </div>

        {/* Date Navigator */}
        <div className="flex items-center justify-center gap-4 bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-xl p-4 mb-6">
          <button onClick={() => navigateDate(-1)} className="p-2 hover:bg-stone-100 rounded-lg">
            <ChevronLeft className="w-5 h-5" />
          </button>
          <div className="text-center">
            <p className="text-lg font-semibold text-[#292524]">{formatDate(selectedDate)}</p>
            <input
              type="date"
              value={selectedDate}
              onChange={(e) => setSelectedDate(e.target.value)}
              className="text-sm text-primary bg-transparent cursor-pointer"
            />
          </div>
          <button onClick={() => navigateDate(1)} className="p-2 hover:bg-stone-100 rounded-lg">
            <ChevronRight className="w-5 h-5" />
          </button>
        </div>

        {/* Prayer Times Section (Day View Only) */}
        {viewMode === 'day' && prayerTimes && (
          <div className="mb-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-heading font-semibold text-[#292524] flex items-center gap-2">
                🕌 {lang === 'hr' ? 'Dnevni namazi' : 'Daily Prayers'}
              </h3>
              <button
                onClick={() => setShowPrayerTimes(!showPrayerTimes)}
                className="text-sm text-primary"
              >
                {showPrayerTimes 
                  ? (lang === 'hr' ? 'Sakrij' : 'Hide') 
                  : (lang === 'hr' ? 'Prikaži' : 'Show')}
              </button>
            </div>
            
            {showPrayerTimes && (
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
                {Object.entries(PRAYER_NAMES).filter(([key]) => key !== 'Sunrise').map(([key, prayer]) => (
                  <button
                    key={key}
                    onClick={() => togglePrayer(key)}
                    className={`p-4 rounded-xl text-center transition-all ${
                      isPrayerCompleted(key)
                        ? 'bg-green-100 border-2 border-green-500'
                        : 'bg-white/80 border border-stone-200 hover:border-green-300'
                    }`}
                  >
                    <span className="text-2xl mb-1 block">{prayer.icon}</span>
                    <p className="font-medium text-[#292524]">
                      {lang === 'hr' ? prayer.hr : prayer.en}
                    </p>
                    <p className="text-sm text-[#57534E]">
                      {prayerTimes[key] || '--:--'}
                    </p>
                    {isPrayerCompleted(key) && (
                      <Check className="w-4 h-4 text-green-500 mx-auto mt-1" />
                    )}
                  </button>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Events List */}
        <div className="space-y-4">
          <h3 className="font-heading font-semibold text-[#292524] flex items-center gap-2">
            📋 {viewMode === 'day' 
              ? (lang === 'hr' ? 'Današnji događaji' : "Today's Events")
              : viewMode === 'week'
                ? (lang === 'hr' ? 'Tjedni događaji' : "Week's Events")
                : (lang === 'hr' ? 'Mjesečni događaji' : "Month's Events")}
          </h3>
          
          {(viewMode === 'day' ? todayEvents : events).length === 0 ? (
            <div className="text-center py-8 bg-white/80 rounded-xl border-2 border-dashed border-stone-200">
              <Calendar className="w-10 h-10 text-stone-300 mx-auto mb-3" />
              <p className="text-[#57534E] mb-3">
                {lang === 'hr' ? 'Nema planiranih događaja' : 'No scheduled events'}
              </p>
              <button
                onClick={openNewEventModal}
                className="px-4 py-2 bg-primary text-white rounded-lg text-sm"
              >
                <Plus className="w-4 h-4 inline mr-1" />
                {lang === 'hr' ? 'Dodaj događaj' : 'Add event'}
              </button>
            </div>
          ) : (
            (viewMode === 'day' ? todayEvents : events).map(event => {
              const typeInfo = getEventTypeInfo(event.event_type);
              return (
                <div 
                  key={event.event_id}
                  className={`bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-xl p-5 transition-all hover:shadow-md ${
                    event.completed ? 'opacity-60' : ''
                  }`}
                >
                  <div className="flex items-start gap-4">
                    {/* Time */}
                    <div className="text-center min-w-[60px]">
                      <div className={`w-10 h-10 ${typeInfo.color} rounded-lg flex items-center justify-center text-white mx-auto mb-1`}>
                        {typeInfo.icon}
                      </div>
                      <p className="text-xs text-[#57534E]">{formatTime(event.start_time)}</p>
                    </div>

                    {/* Content */}
                    <div className="flex-1">
                      <div className="flex items-start justify-between">
                        <div>
                          <h3 className={`font-heading font-semibold text-[#292524] ${event.completed ? 'line-through' : ''}`}>
                            {event.title}
                          </h3>
                          {event.description && (
                            <p className="text-sm text-[#57534E] mt-1">{event.description}</p>
                          )}
                        </div>
                        
                        <div className="flex items-center gap-2">
                          {event.is_recurring && <Repeat className="w-4 h-4 text-accent" />}
                          {event.reminder_minutes && <Bell className="w-4 h-4 text-yellow-500" />}
                          {event.bereket_activity_id && <Link2 className="w-4 h-4 text-primary" />}
                        </div>
                      </div>

                      {/* Actions */}
                      <div className="flex items-center gap-2 mt-3">
                        <button
                          onClick={() => toggleComplete(event.event_id)}
                          className={`p-2 rounded-lg transition-all ${
                            event.completed 
                              ? 'bg-green-100 text-green-600' 
                              : 'bg-stone-100 text-[#57534E] hover:bg-green-50 hover:text-green-600'
                          }`}
                        >
                          <Check className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => openEditModal(event)}
                          className="p-2 bg-stone-100 text-[#57534E] rounded-lg hover:bg-stone-200"
                        >
                          <Clock className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => deleteEvent(event.event_id)}
                          className="p-2 bg-stone-100 text-[#57534E] rounded-lg hover:bg-red-50 hover:text-red-500"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })
          )}
        </div>

        {/* Export Info */}
        <div className="mt-8 p-4 bg-blue-50 border border-blue-200 rounded-xl">
          <h3 className="font-semibold text-blue-800 mb-2">
            📅 {lang === 'hr' ? 'Sinkronizacija s kalendarom' : 'Calendar Sync'}
          </h3>
          <p className="text-sm text-blue-700">
            {lang === 'hr' 
              ? 'Izvezi .ics datoteku i uvezi ju u Outlook, Google Calendar, Apple Calendar ili bilo koji drugi kalendar koji podržava iCal format.'
              : 'Export .ics file and import it into Outlook, Google Calendar, Apple Calendar, or any other calendar that supports iCal format.'}
          </p>
        </div>

        {/* Auto-add Prayers Button */}
        <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-xl">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
              <h3 className="font-semibold text-green-800 mb-1">
                🕌 {lang === 'hr' ? 'Dodaj namaze u kalendar' : 'Add prayers to calendar'}
              </h3>
              <p className="text-sm text-green-700">
                {lang === 'hr' 
                  ? `Automatski dodaj sve namaze za ${formatDate(selectedDate)} s vremenima iz Vaktije`
                  : `Automatically add all prayers for ${formatDate(selectedDate)} with times from Vaktija`}
              </p>
              {prayerTimes && (
                <p className="text-xs text-green-600 mt-1">
                  Fajr: {prayerTimes.fajr}, Dhuhr: {prayerTimes.dhuhr}, Asr: {prayerTimes.asr}, Maghrib: {prayerTimes.maghrib}, Isha: {prayerTimes.isha}
                </p>
              )}
              {!prayerTimes && (
                <p className="text-xs text-orange-600 mt-1">
                  {lang === 'hr' ? 'Učitavanje vremena namaza...' : 'Loading prayer times...'}
                </p>
              )}
            </div>
            <button
              onClick={addPrayersToPlanner}
              disabled={!prayerTimes}
              className="px-6 py-3 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center gap-2 whitespace-nowrap"
            >
              <Plus className="w-5 h-5" />
              {lang === 'hr' ? 'Dodaj namaze' : 'Add prayers'}
            </button>
          </div>
        </div>
      </div>

      {/* Event Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4" onClick={() => setShowModal(false)}>
          <div 
            className="bg-white rounded-2xl w-full max-w-lg max-h-[90vh] overflow-y-auto p-6"
            onClick={e => e.stopPropagation()}
          >
            <h2 className="text-xl font-heading font-bold text-[#292524] mb-6">
              {editingEvent ? (lang === 'hr' ? 'Uredi događaj' : 'Edit Event') : (lang === 'hr' ? 'Novi događaj' : 'New Event')}
            </h2>

            <div className="space-y-4">
              {/* Title */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Naslov' : 'Title'}
                </label>
                <input
                  type="text"
                  value={newEvent.title}
                  onChange={(e) => setNewEvent(prev => ({ ...prev, title: e.target.value }))}
                  className="w-full px-4 py-3 border border-stone-200 rounded-lg text-[#292524]"
                  placeholder={lang === 'hr' ? 'Npr. Sabah namaz' : 'E.g. Fajr prayer'}
                />
              </div>

              {/* Event Type */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Vrsta' : 'Type'}
                </label>
                <div className="grid grid-cols-3 gap-2">
                  {EVENT_TYPES.map(type => (
                    <button
                      key={type.id}
                      onClick={() => setNewEvent(prev => ({ ...prev, event_type: type.id }))}
                      className={`p-3 rounded-lg text-center transition-all ${
                        newEvent.event_type === type.id 
                          ? `${type.color} text-white` 
                          : 'bg-stone-100 text-[#57534E]'
                      }`}
                    >
                      <span className="text-lg">{type.icon}</span>
                      <p className="text-xs mt-1">{lang === 'hr' ? type.label_hr : type.label_en}</p>
                    </button>
                  ))}
                </div>
              </div>

              {/* Date/Time */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-[#292524] mb-2">
                    {lang === 'hr' ? 'Početak' : 'Start'}
                  </label>
                  <input
                    type="datetime-local"
                    value={newEvent.start_time}
                    onChange={(e) => setNewEvent(prev => ({ ...prev, start_time: e.target.value }))}
                    className="w-full px-4 py-3 border border-stone-200 rounded-lg text-[#292524]"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[#292524] mb-2">
                    {lang === 'hr' ? 'Kraj' : 'End'}
                  </label>
                  <input
                    type="datetime-local"
                    value={newEvent.end_time}
                    onChange={(e) => setNewEvent(prev => ({ ...prev, end_time: e.target.value }))}
                    className="w-full px-4 py-3 border border-stone-200 rounded-lg text-[#292524]"
                  />
                </div>
              </div>

              {/* Recurrence */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Ponavljanje' : 'Repeat'}
                </label>
                <select
                  value={newEvent.recurrence_rule}
                  onChange={(e) => setNewEvent(prev => ({ 
                    ...prev, 
                    recurrence_rule: e.target.value,
                    is_recurring: !!e.target.value
                  }))}
                  className="w-full px-4 py-3 border border-stone-200 rounded-lg text-[#292524]"
                >
                  {RECURRENCE_OPTIONS.map(opt => (
                    <option key={opt.value} value={opt.value}>
                      {lang === 'hr' ? opt.label_hr : opt.label_en}
                    </option>
                  ))}
                </select>
              </div>

              {/* Reminder */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Podsjetnik (minute prije)' : 'Reminder (minutes before)'}
                </label>
                <select
                  value={newEvent.reminder_minutes || ''}
                  onChange={(e) => setNewEvent(prev => ({ ...prev, reminder_minutes: e.target.value ? parseInt(e.target.value) : null }))}
                  className="w-full px-4 py-3 border border-stone-200 rounded-lg text-[#292524]"
                >
                  <option value="">{lang === 'hr' ? 'Bez podsjetnika' : 'No reminder'}</option>
                  <option value="5">5 min</option>
                  <option value="10">10 min</option>
                  <option value="15">15 min</option>
                  <option value="30">30 min</option>
                  <option value="60">1 {lang === 'hr' ? 'sat' : 'hour'}</option>
                </select>
              </div>

              {/* Link to Bereket Activity */}
              {customActivities.length > 0 && (
                <div>
                  <label className="block text-sm font-medium text-[#292524] mb-2">
                    {lang === 'hr' ? 'Poveži s Bereket aktivnosti' : 'Link to Barakah Activity'}
                  </label>
                  <select
                    value={newEvent.bereket_activity_id || ''}
                    onChange={(e) => setNewEvent(prev => ({ ...prev, bereket_activity_id: e.target.value || null }))}
                    className="w-full px-4 py-3 border border-stone-200 rounded-lg text-[#292524]"
                  >
                    <option value="">{lang === 'hr' ? 'Nije povezano' : 'Not linked'}</option>
                    {customActivities.map(activity => (
                      <option key={activity.activity_id} value={activity.activity_id}>
                        {lang === 'hr' ? activity.name_hr : activity.name_en} (+{activity.base_points})
                      </option>
                    ))}
                  </select>
                </div>
              )}

              {/* Description */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Opis (opcionalno)' : 'Description (optional)'}
                </label>
                <textarea
                  value={newEvent.description}
                  onChange={(e) => setNewEvent(prev => ({ ...prev, description: e.target.value }))}
                  className="w-full px-4 py-3 border border-stone-200 rounded-lg resize-none h-20 text-[#292524]"
                />
              </div>
            </div>

            {/* Modal Actions */}
            <div className="flex gap-3 mt-6">
              <button
                onClick={() => {
                  setShowModal(false);
                  setEditingEvent(null);
                }}
                className="flex-1 py-3 bg-stone-100 text-[#57534E] rounded-lg font-medium"
              >
                {lang === 'hr' ? 'Odustani' : 'Cancel'}
              </button>
              <button
                onClick={saveEvent}
                className="flex-1 py-3 bg-primary text-white rounded-lg font-medium"
              >
                {lang === 'hr' ? 'Spremi' : 'Save'}
              </button>
            </div>
          </div>
        </div>
      )}
    </Layout>
  );
}
