import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { toast } from 'sonner';
import { Sparkles as SparklesIcon, TrendingUp, Plus, Check, Award, Trash2, Star, X } from 'lucide-react';
import { Link } from 'react-router-dom';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ACTIVITY_ICONS = [
  { id: 'star', icon: '⭐', label: 'Star' },
  { id: 'heart', icon: '❤️', label: 'Heart' },
  { id: 'pray', icon: '🤲', label: 'Dua' },
  { id: 'book', icon: '📖', label: 'Book' },
  { id: 'moon', icon: '🌙', label: 'Moon' },
  { id: 'sun', icon: '☀️', label: 'Sun' },
  { id: 'plant', icon: '🌱', label: 'Plant' },
  { id: 'gift', icon: '🎁', label: 'Gift' },
  { id: 'handshake', icon: '🤝', label: 'Help' },
  { id: 'family', icon: '👨‍👩‍👧', label: 'Family' },
];

export default function Bereket({ user }) {
  const { t, i18n } = useTranslation();
  const [activities, setActivities] = useState([]);
  const [customActivities, setCustomActivities] = useState([]);
  const [todayData, setTodayData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedActivity, setSelectedActivity] = useState(null);
  const [isSecret, setIsSecret] = useState(false);
  const [showAddModal, setShowAddModal] = useState(false);
  const [newActivity, setNewActivity] = useState({
    name_en: '',
    name_hr: '',
    description_en: '',
    description_hr: '',
    base_points: 1,
    max_daily_points: null,
    icon: 'star'
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [activitiesRes, customRes, todayRes] = await Promise.all([
        axios.get(`${API}/bereket/activities`, { withCredentials: true }),
        axios.get(`${API}/bereket/custom-activities`, { withCredentials: true }),
        axios.get(`${API}/bereket/today`, { withCredentials: true }),
      ]);
      setActivities(activitiesRes.data);
      setCustomActivities(customRes.data || []);
      setTodayData(todayRes.data);
    } catch (error) {
      console.error('Error fetching bereket data:', error);
    }
  };

  const logActivity = async (activity) => {
    setLoading(true);
    try {
      await axios.post(
        `${API}/bereket/log`,
        {
          activity_id: activity.activity_id,
          points_earned: activity.base_points,
          is_secret: isSecret,
        },
        { withCredentials: true }
      );
      setIsSecret(false);
      setSelectedActivity(null);
      toast.success(lang === 'hr' ? `+${activity.base_points} bodova!` : `+${activity.base_points} points!`);
      fetchData();
    } catch (error) {
      console.error('Error logging activity:', error);
      toast.error(error.response?.data?.detail || 'Failed to log activity');
    } finally {
      setLoading(false);
    }
  };

  const addCustomActivity = async () => {
    if (!newActivity.name_en || !newActivity.name_hr) {
      toast.error(lang === 'hr' ? 'Unesite naziv aktivnosti' : 'Enter activity name');
      return;
    }

    try {
      await axios.post(`${API}/bereket/custom-activities`, newActivity, { withCredentials: true });
      toast.success(lang === 'hr' ? 'Aktivnost dodana!' : 'Activity added!');
      setShowAddModal(false);
      setNewActivity({
        name_en: '',
        name_hr: '',
        description_en: '',
        description_hr: '',
        base_points: 1,
        max_daily_points: null,
        icon: 'star'
      });
      fetchData();
    } catch (error) {
      console.error('Error adding custom activity:', error);
      toast.error(lang === 'hr' ? 'Greška pri dodavanju' : 'Error adding activity');
    }
  };

  const deleteCustomActivity = async (activityId) => {
    if (!confirm(lang === 'hr' ? 'Obriši aktivnost?' : 'Delete activity?')) return;

    try {
      await axios.delete(`${API}/bereket/custom-activities/${activityId}`, { withCredentials: true });
      toast.success(lang === 'hr' ? 'Aktivnost obrisana!' : 'Activity deleted!');
      fetchData();
    } catch (error) {
      console.error('Error deleting activity:', error);
    }
  };

  const isActivityLogged = (activityId) => {
    return todayData?.activities_logged?.[activityId] > 0;
  };

  const getActivityPoints = (activityId) => {
    return todayData?.activities_logged?.[activityId] || 0;
  };

  const basicActivities = activities.filter((a) => a.category === 'basic');
  const mediumActivities = activities.filter((a) => a.category === 'medium');
  const advancedActivities = activities.filter((a) => a.category === 'advanced');

  const lang = i18n.language;

  return (
    <Layout user={user}>
      <div className="max-w-6xl mx-auto px-6 py-8 md:py-12">
        <div className="mb-8 flex items-center justify-between">
          <div>
            <h1 className="text-3xl md:text-4xl font-heading font-bold text-[#292524] mb-2">
              {lang === 'hr' ? 'Bereket Bodovi' : 'Barakah Points'}
            </h1>
            <p className="text-[#57534E] font-body">
              {lang === 'hr'
                ? '21 jednostavan način za postizanje bereketa'
                : '21 Simple Ways to Increase Barakah'}
            </p>
          </div>
          <Link
            to="/bereket/stats"
            data-testid="bereket-stats-link"
            className="flex items-center gap-2 px-6 py-3 bg-accent text-white rounded-full font-medium hover:bg-accent/90 transition-all active:scale-95 shadow-md"
          >
            <TrendingUp className="w-5 h-5" />
            {lang === 'hr' ? 'Statistika' : 'Stats'}
          </Link>
        </div>

        <div className="bg-gradient-to-r from-primary/10 to-accent/10 border border-primary/20 rounded-2xl p-6 mb-8">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-[#57534E] mb-1">
                {lang === 'hr' ? 'Današnji Bodovi' : "Today's Points"}
              </p>
              <p
                className="text-5xl font-heading font-bold text-primary"
                data-testid="today-points-display"
              >
                {todayData?.today_points || 0}
              </p>
            </div>
            <div className="text-right">
              <div
                className="text-5xl mb-2"
                data-testid="today-level-emoji"
              >
                {todayData?.today_level_emoji || '🌾'}
              </div>
              <p className="text-sm font-medium text-[#292524]">
                {lang === 'hr'
                  ? todayData?.today_level
                      ?.replace('Day of Spiritual Breakthrough', 'Dan duhovnog proboja')
                      .replace('Day of Barakah', 'Dan bereketa')
                      .replace('Day of Growth', 'Dan rasta')
                      .replace('Day of Awareness', 'Dan svjesnosti')
                      .replace('Starting the Journey', 'Početak puta')
                  : todayData?.today_level || 'Starting the Journey'}
              </p>
            </div>
          </div>
          <div className="mt-4 pt-4 border-t border-primary/20">
            <div className="flex items-center justify-between text-sm">
              <span className="text-[#57534E]">
                {lang === 'hr' ? 'Napredak prema sljedećoj razini' : 'Progress to Next Level'}
              </span>
              <span className="font-medium text-[#292524]">
                {todayData?.today_points >= 36
                  ? '✨ Max'
                  : todayData?.today_points >= 21
                  ? `${36 - todayData?.today_points} ${lang === 'hr' ? 'do proboja' : 'to breakthrough'}`
                  : todayData?.today_points >= 11
                  ? `${21 - todayData?.today_points} ${lang === 'hr' ? 'do bereketa' : 'to barakah'}`
                  : todayData?.today_points >= 5
                  ? `${11 - todayData?.today_points} ${lang === 'hr' ? 'do rasta' : 'to growth'}`
                  : `${5 - (todayData?.today_points || 0)} ${lang === 'hr' ? 'do svjesnosti' : 'to awareness'}`}
              </span>
            </div>
          </div>
        </div>

        <div className="space-y-8">
          <section>
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
                <span className="text-xl">🟢</span>
              </div>
              <div>
                <h2 className="text-xl font-heading font-semibold text-[#292524]">
                  {lang === 'hr' ? 'Osnovni Bereket' : 'Basic Barakah'}
                </h2>
                <p className="text-sm text-[#57534E]">
                  1-3 {lang === 'hr' ? 'boda po aktivnosti' : 'points per activity'}
                </p>
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {basicActivities.map((activity) => (
                <div
                  key={activity.activity_id}
                  className={`bg-white border-2 rounded-xl p-5 transition-all hover:shadow-md ${
                    isActivityLogged(activity.activity_id)
                      ? 'border-primary bg-primary/5'
                      : 'border-stone-200'
                  }`}
                  data-testid={`activity-card-${activity.activity_id}`}
                >
                  <div className="flex items-start justify-between mb-3">
                    <h3 className="font-heading font-semibold text-[#292524] flex-1">
                      {lang === 'hr' ? activity.name_hr : activity.name_en}
                    </h3>
                    {isActivityLogged(activity.activity_id) ? (
                      <div className="flex items-center gap-1 text-primary">
                        <Check className="w-5 h-5" />
                        <span className="font-bold">
                          {getActivityPoints(activity.activity_id)}
                        </span>
                      </div>
                    ) : (
                      <button
                        onClick={() => logActivity(activity)}
                        disabled={loading}
                        data-testid={`log-activity-${activity.activity_id}`}
                        className="p-2 rounded-full bg-primary/10 hover:bg-primary/20 text-primary transition-all active:scale-95"
                      >
                        <Plus className="w-5 h-5" />
                      </button>
                    )}
                  </div>
                  <p className="text-sm text-[#57534E] mb-3">
                    {lang === 'hr'
                      ? activity.description_hr
                      : activity.description_en}
                  </p>
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-[#A8A29E]">
                      {lang === 'hr' ? 'Do' : 'Up to'} {activity.max_daily_points}{' '}
                      {lang === 'hr' ? 'bodova/dan' : 'pts/day'}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </section>

          <section>
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                <span className="text-xl">🔵</span>
              </div>
              <div>
                <h2 className="text-xl font-heading font-semibold text-[#292524]">
                  {lang === 'hr' ? 'Srednji Bereket' : 'Medium Barakah'}
                </h2>
                <p className="text-sm text-[#57534E]">
                  3 {lang === 'hr' ? 'boda po aktivnosti' : 'points per activity'}
                </p>
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {mediumActivities.map((activity) => (
                <div
                  key={activity.activity_id}
                  className={`bg-white border-2 rounded-xl p-5 transition-all hover:shadow-md ${
                    isActivityLogged(activity.activity_id)
                      ? 'border-accent bg-accent/5'
                      : 'border-stone-200'
                  }`}
                  data-testid={`activity-card-${activity.activity_id}`}
                >
                  <div className="flex items-start justify-between mb-3">
                    <h3 className="font-heading font-semibold text-[#292524] flex-1">
                      {lang === 'hr' ? activity.name_hr : activity.name_en}
                    </h3>
                    {isActivityLogged(activity.activity_id) ? (
                      <div className="flex items-center gap-1 text-accent">
                        <Check className="w-5 h-5" />
                        <span className="font-bold">3</span>
                      </div>
                    ) : (
                      <button
                        onClick={() => logActivity(activity)}
                        disabled={loading}
                        data-testid={`log-activity-${activity.activity_id}`}
                        className="p-2 rounded-full bg-accent/10 hover:bg-accent/20 text-accent transition-all active:scale-95"
                      >
                        <Plus className="w-5 h-5" />
                      </button>
                    )}
                  </div>
                  <p className="text-sm text-[#57534E]">
                    {lang === 'hr'
                      ? activity.description_hr
                      : activity.description_en}
                  </p>
                </div>
              ))}
            </div>
          </section>

          <section>
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 bg-purple-100 rounded-full flex items-center justify-center">
                <span className="text-xl">🟣</span>
              </div>
              <div>
                <h2 className="text-xl font-heading font-semibold text-[#292524]">
                  {lang === 'hr' ? 'Veliki Bereket' : 'Advanced Barakah'}
                </h2>
                <p className="text-sm text-[#57534E]">
                  5 {lang === 'hr' ? 'bodova po aktivnosti' : 'points per activity'}
                </p>
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {advancedActivities.map((activity) => (
                <div
                  key={activity.activity_id}
                  className={`bg-white border-2 rounded-xl p-5 transition-all hover:shadow-md ${
                    isActivityLogged(activity.activity_id)
                      ? 'border-purple-500 bg-purple-50'
                      : 'border-stone-200'
                  }`}
                  data-testid={`activity-card-${activity.activity_id}`}
                >
                  <div className="flex items-start justify-between mb-3">
                    <h3 className="font-heading font-semibold text-lg text-[#292524] flex-1">
                      {lang === 'hr' ? activity.name_hr : activity.name_en}
                    </h3>
                    {isActivityLogged(activity.activity_id) ? (
                      <div className="flex items-center gap-1 text-purple-600">
                        <Award className="w-6 h-6" />
                        <span className="font-bold text-lg">5</span>
                      </div>
                    ) : (
                      <button
                        onClick={() => logActivity(activity)}
                        disabled={loading}
                        data-testid={`log-activity-${activity.activity_id}`}
                        className="p-2 rounded-full bg-purple-100 hover:bg-purple-200 text-purple-600 transition-all active:scale-95"
                      >
                        <Plus className="w-6 h-6" />
                      </button>
                    )}
                  </div>
                  <p className="text-sm text-[#57534E]">
                    {lang === 'hr'
                      ? activity.description_hr
                      : activity.description_en}
                  </p>
                </div>
              ))}
            </div>
          </section>
        </div>

        <div className="mt-8 bg-accent/10 border border-accent/20 rounded-2xl p-6">
          <h3 className="font-heading font-semibold text-lg text-[#292524] mb-3">
            {lang === 'hr' ? '💎 Bonus Bodovi (+2)' : '💎 Bonus Points (+2)'}
          </h3>
          <ul className="space-y-2 text-sm text-[#57534E]">
            <li className="flex items-start gap-2">
              <span className="text-accent mt-1">•</span>
              <span>
                {lang === 'hr'
                  ? 'Učini nešto u tajnosti (neka nitko ne zna)'
                  : 'Do something in secret (let no one know)'}
              </span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-accent mt-1">•</span>
              <span>
                {lang === 'hr'
                  ? 'Oprosti nekome od srca'
                  : 'Forgive someone from the heart'}
              </span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-accent mt-1">•</span>
              <span>
                {lang === 'hr' ? 'Savladaj svoj ego' : 'Overcome your ego'}
              </span>
            </li>
          </ul>
        </div>

        {/* Custom Activities Section */}
        <div className="mt-8">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-yellow-100 rounded-full flex items-center justify-center">
                <Star className="w-5 h-5 text-yellow-600" />
              </div>
              <div>
                <h2 className="text-xl font-heading font-semibold text-[#292524]">
                  {lang === 'hr' ? 'Moje Aktivnosti' : 'My Activities'}
                </h2>
                <p className="text-sm text-[#57534E]">
                  {lang === 'hr' ? 'Prilagođene aktivnosti' : 'Custom activities'}
                </p>
              </div>
            </div>
            <button
              onClick={() => setShowAddModal(true)}
              className="flex items-center gap-2 px-4 py-2 bg-yellow-100 text-yellow-700 rounded-lg font-medium hover:bg-yellow-200 transition-all"
            >
              <Plus className="w-4 h-4" />
              {lang === 'hr' ? 'Dodaj' : 'Add'}
            </button>
          </div>

          {customActivities.length === 0 ? (
            <div className="text-center py-8 bg-stone-50 rounded-xl border-2 border-dashed border-stone-200">
              <Star className="w-10 h-10 text-stone-300 mx-auto mb-3" />
              <p className="text-[#57534E]">
                {lang === 'hr' ? 'Dodaj vlastite aktivnosti za praćenje' : 'Add your own activities to track'}
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {customActivities.map((activity) => (
                <div
                  key={activity.activity_id}
                  className={`bg-white border-2 rounded-xl p-5 transition-all hover:shadow-md ${
                    isActivityLogged(activity.activity_id)
                      ? 'border-yellow-500 bg-yellow-50'
                      : 'border-stone-200'
                  }`}
                >
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <span className="text-2xl">
                        {ACTIVITY_ICONS.find(i => i.id === activity.icon)?.icon || '⭐'}
                      </span>
                      <h3 className="font-heading font-semibold text-[#292524]">
                        {lang === 'hr' ? activity.name_hr : activity.name_en}
                      </h3>
                    </div>
                    {isActivityLogged(activity.activity_id) ? (
                      <div className="flex items-center gap-1 text-yellow-600">
                        <Check className="w-5 h-5" />
                        <span className="font-bold">{getActivityPoints(activity.activity_id)}</span>
                      </div>
                    ) : (
                      <button
                        onClick={() => logActivity(activity)}
                        disabled={loading}
                        className="p-2 rounded-full bg-yellow-100 hover:bg-yellow-200 text-yellow-600 transition-all active:scale-95"
                      >
                        <Plus className="w-5 h-5" />
                      </button>
                    )}
                  </div>
                  {(activity.description_hr || activity.description_en) && (
                    <p className="text-sm text-[#57534E] mb-3">
                      {lang === 'hr' ? activity.description_hr : activity.description_en}
                    </p>
                  )}
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-[#A8A29E]">+{activity.base_points} {lang === 'hr' ? 'bodova' : 'pts'}</span>
                    <button
                      onClick={() => deleteCustomActivity(activity.activity_id)}
                      className="p-1 text-stone-400 hover:text-red-500 transition-colors"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Add Custom Activity Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4" onClick={() => setShowAddModal(false)}>
          <div 
            className="bg-white rounded-2xl w-full max-w-md p-6"
            onClick={e => e.stopPropagation()}
          >
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-heading font-bold text-[#292524]">
                {lang === 'hr' ? 'Nova Aktivnost' : 'New Activity'}
              </h2>
              <button onClick={() => setShowAddModal(false)} className="p-2 hover:bg-stone-100 rounded-lg">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-4">
              {/* Icon Selection */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Ikona' : 'Icon'}
                </label>
                <div className="flex flex-wrap gap-2">
                  {ACTIVITY_ICONS.map(icon => (
                    <button
                      key={icon.id}
                      onClick={() => setNewActivity(prev => ({ ...prev, icon: icon.id }))}
                      className={`w-10 h-10 rounded-lg flex items-center justify-center text-xl transition-all ${
                        newActivity.icon === icon.id 
                          ? 'bg-yellow-100 ring-2 ring-yellow-500' 
                          : 'bg-stone-100 hover:bg-stone-200'
                      }`}
                    >
                      {icon.icon}
                    </button>
                  ))}
                </div>
              </div>

              {/* Name HR */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Naziv (HR)' : 'Name (HR)'}
                </label>
                <input
                  type="text"
                  value={newActivity.name_hr}
                  onChange={(e) => setNewActivity(prev => ({ ...prev, name_hr: e.target.value }))}
                  className="w-full px-4 py-3 border border-stone-200 rounded-lg text-[#292524]"
                  placeholder="npr. Posjeta rodbine"
                />
              </div>

              {/* Name EN */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Naziv (EN)' : 'Name (EN)'}
                </label>
                <input
                  type="text"
                  value={newActivity.name_en}
                  onChange={(e) => setNewActivity(prev => ({ ...prev, name_en: e.target.value }))}
                  className="w-full px-4 py-3 border border-stone-200 rounded-lg text-[#292524]"
                  placeholder="e.g. Visit relatives"
                />
              </div>

              {/* Points */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Bodovi' : 'Points'}
                </label>
                <select
                  value={newActivity.base_points}
                  onChange={(e) => setNewActivity(prev => ({ ...prev, base_points: parseInt(e.target.value) }))}
                  className="w-full px-4 py-3 border border-stone-200 rounded-lg text-[#292524]"
                >
                  {[1, 2, 3, 4, 5].map(n => (
                    <option key={n} value={n}>{n} {lang === 'hr' ? 'bodova' : 'points'}</option>
                  ))}
                </select>
              </div>

              {/* Description (optional) */}
              <div>
                <label className="block text-sm font-medium text-[#292524] mb-2">
                  {lang === 'hr' ? 'Opis (opcionalno)' : 'Description (optional)'}
                </label>
                <textarea
                  value={newActivity.description_hr}
                  onChange={(e) => setNewActivity(prev => ({ ...prev, description_hr: e.target.value, description_en: e.target.value }))}
                  className="w-full px-4 py-3 border border-stone-200 rounded-lg resize-none h-20 text-[#292524]"
                />
              </div>
            </div>

            <div className="flex gap-3 mt-6">
              <button
                onClick={() => setShowAddModal(false)}
                className="flex-1 py-3 bg-stone-100 text-[#57534E] rounded-lg font-medium"
              >
                {lang === 'hr' ? 'Odustani' : 'Cancel'}
              </button>
              <button
                onClick={addCustomActivity}
                className="flex-1 py-3 bg-primary text-white rounded-lg font-medium"
              >
                {lang === 'hr' ? 'Dodaj' : 'Add'}
              </button>
            </div>
          </div>
        </div>
      )}
    </Layout>
  );
}