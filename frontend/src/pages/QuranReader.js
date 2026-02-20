import { useState, useEffect, useRef, useCallback } from 'react';
import { useTranslation } from 'react-i18next';
import Layout from '../components/Layout';
import axios from 'axios';
import { toast } from 'sonner';
import { 
  Book, ChevronLeft, ChevronRight, Play, Pause, 
  Settings, Eye, EyeOff, BookOpen, Check, BookMarked,
  Volume2, Headphones, Type, Repeat, Repeat1, Infinity as InfinityIcon,
  CheckCircle
} from 'lucide-react';

// AlQuran.cloud CDN base URL for faster audio loading
const ALQURAN_CDN_BASE = "https://cdn.islamic.network/quran/audio";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const READING_MODES = {
  ayah: { label_en: 'Single Ayah', label_hr: 'Jedan ajet' },
  custom: { label_en: 'Multiple Ayahs', label_hr: 'Više ajeta' },
  surah: { label_en: 'Full Surah', label_hr: 'Cijela sura' },
};

const FONT_STYLES = {
  uthmani: { name: 'Uthmani (Medina)', className: 'font-uthmani' },
  indopak: { name: 'IndoPak (Nastaliq)', className: 'font-indopak' },
  simple: { name: 'Simple Arabic', className: 'font-arabic' },
};

const REPEAT_OPTIONS = [
  { value: 0, label_en: 'No Repeat', label_hr: 'Bez ponavljanja' },
  { value: 1, label_en: '1 Time', label_hr: '1 put' },
  { value: 3, label_en: '3 Times', label_hr: '3 puta' },
  { value: 5, label_en: '5 Times', label_hr: '5 puta' },
  { value: 10, label_en: '10 Times', label_hr: '10 puta' },
  { value: -1, label_en: 'Infinite', label_hr: 'Beskonačno' },
];

export default function QuranReader({ user }) {
  const { i18n } = useTranslation();
  const lang = i18n.language;
  const audioRef = useRef(null);

  // Surah data
  const [surahs, setSurahs] = useState([]);
  const [selectedSura, setSelectedSura] = useState(1);
  const [selectedAya, setSelectedAya] = useState(1);
  
  // Content
  const [ayahData, setAyahData] = useState(null);
  const [multipleAyahs, setMultipleAyahs] = useState(null);
  const [loading, setLoading] = useState(false);
  
  // Preferences
  const [preferences, setPreferences] = useState({
    preferred_reciter: 'ar.alafasy',
    show_translation: true,
    show_arabic: true,
    reading_mode: 'ayah',
    ayahs_per_view: 5,
    arabic_font_style: 'uthmani',
  });
  const [showSettings, setShowSettings] = useState(false);
  const [showSurahPicker, setShowSurahPicker] = useState(false);
  const [surahSearchQuery, setSurahSearchQuery] = useState('');
  
  // Reciters
  const [reciters, setReciters] = useState([]);
  
  // Audio
  const [audioUrl, setAudioUrl] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [audioLoading, setAudioLoading] = useState(false);
  const [currentPlayingAyah, setCurrentPlayingAyah] = useState(null); // Track which ayah is playing
  const [preloadedAudio, setPreloadedAudio] = useState({}); // Cache preloaded audio URLs
  
  // Hifz Mode (Repeat)
  const [repeatMode, setRepeatMode] = useState(0); // 0 = no repeat, -1 = infinite, N = N times
  const [currentRepeat, setCurrentRepeat] = useState(0);
  
  // Progress tracking
  const [surahProgress, setSurahProgress] = useState({ read_ayahs: [], memorized_ayahs: [] });
  const [listenedToday, setListenedToday] = useState([]);
  const [markingProgress, setMarkingProgress] = useState(false);
  
  // Refs for scrolling
  const ayahRefs = useRef({});

  useEffect(() => {
    fetchSurahs();
    fetchReciters();
    fetchPreferences();
    fetchListenedToday();
  }, []);

  useEffect(() => {
    if (surahs.length > 0) {
      fetchContent();
      fetchSurahProgress();
    }
  }, [selectedSura, selectedAya, preferences.reading_mode, preferences.ayahs_per_view, surahs, lang]);

  // Enhanced Audio Effect
  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;

    const handlePlayback = async () => {
      try {
        if (audioUrl && isPlaying) {
          // Only set src if it's different to avoid reloading
          if (audio.src !== audioUrl) {
            audio.src = audioUrl;
            audio.load(); // Explicitly load
          }
          await audio.play();
        } else {
          audio.pause();
        }
      } catch (error) {
        if (error.name !== 'AbortError') {
          console.error('Audio playback error:', error);
        }
      }
    };

    handlePlayback();

    return () => {
      // Don't pause on cleanup to avoid interruptions during re-renders
      // Only pause if component unmounts completely or isPlaying becomes false
    };
  }, [audioUrl, isPlaying]);

  const fetchSurahs = async () => {
    try {
      const response = await axios.get(`${API}/quran/surahs-info`, { withCredentials: true });
      setSurahs(response.data);
    } catch (error) {
      console.error('Error fetching surahs:', error);
    }
  };

  const fetchReciters = async () => {
    try {
      const response = await axios.get(`${API}/quran/reciters`, { withCredentials: true });
      setReciters(response.data);
    } catch (error) {
      console.error('Error fetching reciters:', error);
    }
  };

  const fetchPreferences = async () => {
    try {
      const response = await axios.get(`${API}/quran/preferences`, { withCredentials: true });
      setPreferences(prev => ({ ...prev, ...response.data }));
      if (response.data.last_surah) setSelectedSura(response.data.last_surah);
      if (response.data.last_ayah) setSelectedAya(response.data.last_ayah);
    } catch (error) {
      console.error('Error fetching preferences:', error);
    }
  };

  const fetchListenedToday = async () => {
    try {
      const response = await axios.get(`${API}/quran/listened-today`, { withCredentials: true });
      setListenedToday(response.data.listened_ayahs || []);
    } catch (error) {
      console.error('Error fetching listened:', error);
    }
  };

  // Get reciter audio format/bitrate for CDN
  const getReciterCDNPath = (reciterId) => {
    // Map reciter IDs to their CDN folder paths
    const reciterCDNMap = {
      'ar.alafasy': '128/ar.alafasy',
      'ar.abdulbasit': '128/ar.abdulbasit',
      'ar.abdulsamad': '128/ar.abdulsamad',
      'ar.hudhaify': '128/ar.hudhaify',
      'ar.husary': '128/ar.husary',
      'ar.minshawi': '128/ar.minshawi',
      'ar.shaatree': '128/ar.shaatree',
      'ar.ahmedajamy': '128/ar.ahmedajamy',
    };
    return reciterCDNMap[reciterId] || null;
  };

  // Generate direct CDN audio URL (much faster than API call)
  const getDirectAudioUrl = (reciterId, surah, ayah) => {
    const cdnPath = getReciterCDNPath(reciterId);
    if (!cdnPath) return null;
    
    // Calculate global ayah number
    // This is a simplified calculation - each surah has different number of ayahs
    // AlQuran CDN uses global ayah numbering
    const ayahsPerSurah = [7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128, 111, 110, 98, 135, 112, 78, 118, 64, 77, 227, 93, 88, 69, 60, 34, 30, 73, 54, 45, 83, 182, 88, 75, 85, 54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60, 49, 62, 55, 78, 96, 29, 22, 24, 13, 14, 11, 11, 18, 12, 12, 30, 52, 52, 44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42, 29, 19, 36, 25, 22, 17, 19, 26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11, 11, 8, 3, 9, 5, 4, 7, 3, 6, 3, 5, 4, 5, 6];
    
    let globalAyah = ayah;
    for (let i = 0; i < surah - 1 && i < ayahsPerSurah.length; i++) {
      globalAyah += ayahsPerSurah[i];
    }
    
    return `${ALQURAN_CDN_BASE}/${cdnPath}/${globalAyah}.mp3`;
  };

  // Preload next ayah audio for seamless playback
  const preloadNextAudio = useCallback((surah, ayah) => {
    const currentSurahData = surahs.find(s => s.number === surah);
    if (!currentSurahData) return;

    let nextSurah = surah;
    let nextAyah = ayah + 1;
    
    if (nextAyah > currentSurahData.total_ayahs) {
      if (surah < 114) {
        nextSurah = surah + 1;
        nextAyah = 1;
      } else {
        return; // End of Quran
      }
    }

    const key = `${nextSurah}:${nextAyah}`;
    if (preloadedAudio[key]) return; // Already preloaded

    const directUrl = getDirectAudioUrl(preferences.preferred_reciter, nextSurah, nextAyah);
    if (directUrl) {
      // Create a new Audio element just to preload
      const preloadAudio = new Audio();
      preloadAudio.preload = 'auto';
      preloadAudio.src = directUrl;
      
      setPreloadedAudio(prev => ({
        ...prev,
        [key]: directUrl
      }));
    }
  }, [surahs, preferences.preferred_reciter, preloadedAudio]);

  // Auto-scroll to currently playing ayah
  const scrollToAyah = useCallback((ayahNumber) => {
    const ayahElement = ayahRefs.current[ayahNumber];
    if (ayahElement) {
      ayahElement.scrollIntoView({ 
        behavior: 'smooth', 
        block: 'center' 
      });
    }
  }, []);

  const savePreferences = async (updates) => {
    try {
      await axios.post(`${API}/quran/preferences`, updates, { withCredentials: true });
      setPreferences(prev => ({ ...prev, ...updates }));
    } catch (error) {
      console.error('Error saving preferences:', error);
    }
  };

  const fetchContent = async () => {
    setLoading(true);
    try {
      if (preferences.reading_mode === 'ayah') {
        const response = await axios.get(
          `${API}/quran/ayah-translation/${selectedSura}/${selectedAya}`,
          { params: { language: lang === 'hr' ? 'bosnian' : 'en' }, withCredentials: true }
        );
        setAyahData(response.data);
        setMultipleAyahs(null);
      } else {
        const count = preferences.reading_mode === 'surah' ? 300 : preferences.ayahs_per_view;
        const response = await axios.get(
          `${API}/quran/ayahs/${selectedSura}`,
          { 
            params: { start_ayah: selectedAya, count, language: lang === 'hr' ? 'bosnian' : 'en' },
            withCredentials: true 
          }
        );
        setMultipleAyahs(response.data);
        setAyahData(null);
      }
    } catch (error) {
      console.error('Error fetching content:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchSurahProgress = async () => {
    try {
      const response = await axios.get(
        `${API}/quran/reading-progress/surah/${selectedSura}`,
        { withCredentials: true }
      );
      setSurahProgress(response.data);
    } catch (error) {
      console.error('Error fetching progress:', error);
    }
  };

  const fetchAudio = async (surah, ayah) => {
    if (preferences.preferred_reciter === 'aziz_alili') {
      return null;
    }
    
    // Check if we have a preloaded URL
    const key = `${surah}:${ayah}`;
    if (preloadedAudio[key]) {
      return preloadedAudio[key];
    }
    
    // Try direct CDN URL first (much faster, no API call)
    const directUrl = getDirectAudioUrl(preferences.preferred_reciter, surah, ayah);
    if (directUrl) {
      // Preload next ayah for seamless transition
      preloadNextAudio(surah, ayah);
      return directUrl;
    }
    
    // Fallback to API call for reciters not in CDN map
    setAudioLoading(true);
    try {
      const response = await axios.get(
        `${API}/quran/audio/${preferences.preferred_reciter}/${surah}/${ayah}`,
        { withCredentials: true }
      );
      return response.data.audio_url;
    } catch (error) {
      console.error('Error fetching audio:', error);
      return null;
    } finally {
      setAudioLoading(false);
    }
  };

  // Fixed toggleAudio to accept target ayah directly and track playing ayah
  const toggleAudio = async (targetSura = selectedSura, targetAya = selectedAya) => {
    if (isPlaying && currentPlayingAyah?.surah === targetSura && currentPlayingAyah?.ayah === targetAya) {
      setIsPlaying(false);
      setCurrentPlayingAyah(null);
    } else {
      const url = await fetchAudio(targetSura, targetAya);
      if (url) {
        setAudioUrl(url);
        setIsPlaying(true);
        setCurrentRepeat(0);
        setCurrentPlayingAyah({ surah: targetSura, ayah: targetAya });
        
        // Scroll to the ayah being played
        setTimeout(() => scrollToAyah(targetAya), 100);
      }
    }
  };

  const handleAudioEnded = async () => {
    logListened();

    // Hifz/Repeat Logic
    if (repeatMode !== 0) {
      if (repeatMode === -1 || currentRepeat < repeatMode - 1) {
        setCurrentRepeat(prev => prev + 1);
        const audio = audioRef.current;
        if (audio) {
            audio.currentTime = 0;
            try {
                await audio.play();
            } catch (e) {
                console.error("Replay error", e);
            }
        }
        return; 
      }
    }
    
    setCurrentRepeat(0);

    const currentSurah = surahs.find(s => s.number === selectedSura);
    if (!currentSurah) return;

    const playingAyah = currentPlayingAyah?.ayah || selectedAya;
    const playingSurah = currentPlayingAyah?.surah || selectedSura;

    if (preferences.reading_mode === 'ayah') {
      if (playingAyah < currentSurah.total_ayahs) {
        const nextAyah = playingAyah + 1;
        
        // Fetch audio for next ayah (will use preloaded if available)
        const nextUrl = await fetchAudio(playingSurah, nextAyah);
        
        if (nextUrl) {
           setSelectedAya(nextAyah); 
           setAudioUrl(nextUrl);
           setCurrentPlayingAyah({ surah: playingSurah, ayah: nextAyah });
           // isPlaying remains true, so effect will trigger play
        } else {
           setIsPlaying(false);
           setCurrentPlayingAyah(null);
        }
      } else if (playingSurah < 114) {
        const nextSurah = playingSurah + 1;
        const nextUrl = await fetchAudio(nextSurah, 1);
        
        if (nextUrl) {
           setSelectedSura(nextSurah);
           setSelectedAya(1);
           setAudioUrl(nextUrl);
           setCurrentPlayingAyah({ surah: nextSurah, ayah: 1 });
        } else {
           setIsPlaying(false);
           setCurrentPlayingAyah(null);
        }
      } else {
        setIsPlaying(false);
        setCurrentPlayingAyah(null);
      }
    } else {
      // Logic for multi-ayah/surah view - auto-scroll and highlight
      if (playingAyah < currentSurah.total_ayahs) {
         const nextAyah = playingAyah + 1;
         const nextUrl = await fetchAudio(playingSurah, nextAyah);
         if (nextUrl) {
            setSelectedAya(nextAyah);
            setAudioUrl(nextUrl);
            setCurrentPlayingAyah({ surah: playingSurah, ayah: nextAyah });
            // Auto-scroll to next ayah
            setTimeout(() => scrollToAyah(nextAyah), 100);
         } else {
            setIsPlaying(false);
            setCurrentPlayingAyah(null);
         }
      } else {
         setIsPlaying(false);
         setCurrentPlayingAyah(null);
      }
    }
  };

  const logListened = async () => {
    try {
      await axios.post(`${API}/quran/listened`, {
        surah_number: selectedSura,
        ayah_number: selectedAya,
        reciter_id: preferences.preferred_reciter
      }, { withCredentials: true });
      fetchListenedToday();
    } catch (error) {
      console.error('Error logging listened:', error);
    }
  };

  const handleNext = () => {
    const currentSurah = surahs.find(s => s.number === selectedSura);
    if (!currentSurah) return;

    setIsPlaying(false);
    setAudioUrl(null);

    if (preferences.reading_mode === 'ayah') {
      if (selectedAya < currentSurah.total_ayahs) {
        setSelectedAya(selectedAya + 1);
      } else if (selectedSura < 114) {
        setSelectedSura(selectedSura + 1);
        setSelectedAya(1);
      }
    } else if (preferences.reading_mode === 'custom') {
      const nextStart = selectedAya + preferences.ayahs_per_view;
      if (nextStart <= currentSurah.total_ayahs) {
        setSelectedAya(nextStart);
      } else if (selectedSura < 114) {
        setSelectedSura(selectedSura + 1);
        setSelectedAya(1);
      }
    } else {
      if (selectedSura < 114) {
        setSelectedSura(selectedSura + 1);
        setSelectedAya(1);
      }
    }
  };

  const handlePrevious = () => {
    setIsPlaying(false);
    setAudioUrl(null);

    if (preferences.reading_mode === 'ayah') {
      if (selectedAya > 1) {
        setSelectedAya(selectedAya - 1);
      } else if (selectedSura > 1) {
        const prevSurah = surahs.find(s => s.number === selectedSura - 1);
        setSelectedSura(selectedSura - 1);
        setSelectedAya(prevSurah?.total_ayahs || 1);
      }
    } else if (preferences.reading_mode === 'custom') {
      const prevStart = selectedAya - preferences.ayahs_per_view;
      if (prevStart >= 1) {
        setSelectedAya(prevStart);
      } else if (selectedSura > 1) {
        setSelectedSura(selectedSura - 1);
        setSelectedAya(1);
      }
    } else {
      if (selectedSura > 1) {
        setSelectedSura(selectedSura - 1);
        setSelectedAya(1);
      }
    }
  };

  const markAsRead = async (startAyah, endAyah, isMemorized = false) => {
    setMarkingProgress(true);
    
    // Optimistic update - immediately update UI
    setSurahProgress(prev => {
      const newReadAyahs = [...(prev.read_ayahs || [])];
      const newMemorizedAyahs = [...(prev.memorized_ayahs || [])];
      
      for (let ayah = startAyah; ayah <= endAyah; ayah++) {
        if (!newReadAyahs.includes(ayah)) {
          newReadAyahs.push(ayah);
        }
        if (isMemorized && !newMemorizedAyahs.includes(ayah)) {
          newMemorizedAyahs.push(ayah);
        }
      }
      
      return {
        ...prev,
        read_ayahs: newReadAyahs.sort((a, b) => a - b),
        memorized_ayahs: newMemorizedAyahs.sort((a, b) => a - b),
        total_read: newReadAyahs.length,
        total_memorized: newMemorizedAyahs.length
      };
    });
    
    try {
      const response = await axios.post(`${API}/quran/reading-progress`, {
        surah_number: selectedSura,
        ayah_start: startAyah,
        ayah_end: endAyah,
        is_memorized: isMemorized
      }, { withCredentials: true });
      
      // Show success toast
      const points = response.data.bereket_points_earned || 0;
      const message = isMemorized 
        ? (lang === 'hr' ? `Ajet ${startAyah} označen kao naučen! +${points} bodova` : `Ayah ${startAyah} marked as memorized! +${points} points`)
        : (lang === 'hr' ? `Ajet ${startAyah} označen kao pročitan! +${points} bodova` : `Ayah ${startAyah} marked as read! +${points} points`);
      
      toast.success(message, {
        icon: <CheckCircle className="w-5 h-5 text-green-500" />,
        duration: 2000
      });
      
      // Refresh progress from server to ensure consistency
      await fetchSurahProgress();
    } catch (error) {
      console.error('Error marking progress:', error);
      toast.error(lang === 'hr' ? 'Greška pri spremanju napretka' : 'Error saving progress');
      // Revert optimistic update on error
      await fetchSurahProgress();
    } finally {
      setMarkingProgress(false);
    }
  };

  const isAyahListened = (surah, ayah) => {
    return listenedToday.some(l => l.surah === surah && l.ayah === ayah);
  };

  const currentSurah = surahs.find(s => s.number === selectedSura);
  const fontClass = FONT_STYLES[preferences.arabic_font_style]?.className || 'font-arabic';

  return (
    <Layout user={user}>
      {/* Hidden Audio Element */}
      <audio 
        ref={audioRef} 
        onEnded={handleAudioEnded}
        preload="auto"
      />

      <div className="max-w-4xl mx-auto px-6 py-8 md:py-12">
        {/* Header */}
        <div className="mb-8 flex items-center justify-between">
          <div>
            <h1 className="text-3xl md:text-4xl font-heading font-bold text-[#292524] mb-2">
              {lang === 'hr' ? 'Kuran' : 'Quran Reader'}
            </h1>
            <p className="text-[#57534E] font-body">
              {lang === 'hr' ? 'Čitaj i slušaj Kuran' : 'Read and listen to Quran'}
            </p>
          </div>
          <button
            onClick={() => setShowSettings(!showSettings)}
            className="p-3 bg-white border border-stone-200 rounded-xl hover:bg-stone-50 transition-all z-20 relative"
          >
            <Settings className="w-5 h-5 text-[#57534E]" />
          </button>
        </div>

        {/* Settings Panel */}
        {showSettings && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/20 backdrop-blur-sm" onClick={() => setShowSettings(false)}>
            <div className="bg-white rounded-2xl p-6 shadow-2xl w-full max-w-lg max-h-[90vh] overflow-y-auto animate-in scale-95" onClick={e => e.stopPropagation()}>
              <div className="flex justify-between items-center mb-6">
                <h2 className="text-xl font-heading font-semibold text-[#292524]">
                  {lang === 'hr' ? 'Postavke' : 'Settings'}
                </h2>
                <button onClick={() => setShowSettings(false)} className="text-stone-400 hover:text-stone-600">
                  X
                </button>
              </div>
              
              <div className="grid grid-cols-1 gap-6">
                {/* Reading Mode */}
                <div>
                  <label className="block text-sm font-medium text-[#292524] mb-2">
                    {lang === 'hr' ? 'Način čitanja' : 'Reading Mode'}
                  </label>
                  <div className="flex flex-wrap gap-2">
                    {Object.entries(READING_MODES).map(([mode, labels]) => (
                      <button
                        key={mode}
                        onClick={() => savePreferences({ reading_mode: mode })}
                        className={`flex-1 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                          preferences.reading_mode === mode
                            ? 'bg-primary text-white'
                            : 'bg-stone-100 text-[#57534E] hover:bg-stone-200'
                        }`}
                      >
                        {lang === 'hr' ? labels.label_hr : labels.label_en}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Hifz Mode / Repeat */}
                <div>
                   <label className="block text-sm font-medium text-[#292524] mb-2 flex items-center gap-2">
                     <Repeat className="w-4 h-4" />
                     {lang === 'hr' ? 'Hifz Mode (Ponavljanje)' : 'Hifz Mode (Repeat)'}
                   </label>
                   <div className="grid grid-cols-3 gap-2">
                     {REPEAT_OPTIONS.map(opt => (
                       <button
                         key={opt.value}
                         onClick={() => setRepeatMode(opt.value)}
                         className={`px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                           repeatMode === opt.value
                             ? 'bg-accent text-white'
                             : 'bg-stone-100 text-[#292524] hover:bg-stone-200'
                         }`}
                       >
                         {lang === 'hr' ? opt.label_hr : opt.label_en}
                       </button>
                     ))}
                   </div>
                </div>

                {/* Ayahs per view */}
                {preferences.reading_mode === 'custom' && (
                  <div>
                    <label className="block text-sm font-medium text-[#292524] mb-2">
                      {lang === 'hr' ? 'Broj ajeta' : 'Ayahs per view'}
                    </label>
                    <div className="flex flex-wrap gap-2">
                      {[3, 5, 10, 15, 20].map(n => (
                        <button
                          key={n}
                          onClick={() => savePreferences({ ayahs_per_view: n })}
                          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                            preferences.ayahs_per_view === n
                              ? 'bg-primary text-white'
                              : 'bg-stone-100 text-[#292524] hover:bg-stone-200'
                          }`}
                        >
                          {n}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {/* Show/Hide toggles */}
                <div>
                  <label className="block text-sm font-medium text-[#292524] mb-2">
                    {lang === 'hr' ? 'Prikaz' : 'Display'}
                  </label>
                  <div className="flex gap-3">
                    <button
                      onClick={() => savePreferences({ show_arabic: !preferences.show_arabic })}
                      className={`flex-1 flex items-center justify-center gap-2 px-3 py-3 rounded-lg text-sm font-medium transition-all ${
                        preferences.show_arabic
                          ? 'bg-primary/10 text-primary border-primary/20 border'
                          : 'bg-stone-100 text-[#57534E]'
                      }`}
                    >
                      {preferences.show_arabic ? <Eye className="w-4 h-4" /> : <EyeOff className="w-4 h-4" />}
                      {lang === 'hr' ? 'Arapski' : 'Arabic'}
                    </button>
                    <button
                      onClick={() => savePreferences({ show_translation: !preferences.show_translation })}
                      className={`flex-1 flex items-center justify-center gap-2 px-3 py-3 rounded-lg text-sm font-medium transition-all ${
                        preferences.show_translation
                          ? 'bg-primary/10 text-primary border-primary/20 border'
                          : 'bg-stone-100 text-[#57534E]'
                      }`}
                    >
                      {preferences.show_translation ? <Eye className="w-4 h-4" /> : <EyeOff className="w-4 h-4" />}
                      {lang === 'hr' ? 'Prijevod' : 'Translation'}
                    </button>
                  </div>
                </div>

                {/* Arabic Font Style */}
                <div>
                  <label className="block text-sm font-medium text-[#292524] mb-2 flex items-center gap-2">
                    <Type className="w-4 h-4" />
                    {lang === 'hr' ? 'Stil pisanja' : 'Arabic Font Style'}
                  </label>
                  <div className="grid grid-cols-2 gap-2">
                    {Object.entries(FONT_STYLES).map(([id, style]) => (
                      <button
                        key={id}
                        onClick={() => savePreferences({ arabic_font_style: id })}
                        className={`px-3 py-3 rounded-lg text-sm font-medium transition-all text-left ${
                          preferences.arabic_font_style === id
                            ? 'bg-primary text-white'
                            : 'bg-stone-100 text-[#292524] hover:bg-stone-200'
                        }`}
                      >
                        {style.name}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Reciter Selection */}
                <div>
                  <label className="block text-sm font-medium text-[#292524] mb-2 flex items-center gap-2">
                    <Headphones className="w-4 h-4" />
                    {lang === 'hr' ? 'Učač (Kari)' : 'Reciter (Qari)'}
                  </label>
                  <div className="space-y-2 max-h-48 overflow-y-auto">
                    {reciters.length === 0 ? (
                      <div className="text-center py-4 text-[#57534E]">
                        {lang === 'hr' ? 'Učitavanje...' : 'Loading...'}
                      </div>
                    ) : (
                      reciters.map(reciter => (
                        <button
                          key={reciter.id}
                          onClick={() => {
                            savePreferences({ preferred_reciter: reciter.id });
                            setAudioUrl(null);
                            setIsPlaying(false);
                          }}
                          className={`w-full px-4 py-3 rounded-lg text-sm font-medium transition-all text-left flex items-center justify-between ${
                            preferences.preferred_reciter === reciter.id
                              ? 'bg-primary text-white'
                              : 'bg-stone-100 text-[#292524] hover:bg-stone-200'
                          }`}
                        >
                          <span>{reciter.name}</span>
                          {reciter.is_bosnian && (
                            <span className={`text-xs px-2 py-0.5 rounded ${
                              preferences.preferred_reciter === reciter.id 
                                ? 'bg-white/20' 
                                : 'bg-accent/20 text-accent'
                            }`}>
                              Bošnjački
                            </span>
                          )}
                        </button>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Surah/Ayah Selector */}
        <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-4 md:p-6 shadow-card mb-6">
          <div className="flex flex-col gap-4">
             <div className="flex items-center gap-2 w-full">
                <button 
                    onClick={handlePrevious}
                    className="p-3 bg-stone-100 rounded-lg hover:bg-stone-200 transition-colors"
                >
                    <ChevronLeft className="w-5 h-5" />
                </button>
                
                {/* Surah Display - Custom Button instead of Select */}
                <button
                  onClick={() => setShowSurahPicker(true)}
                  className="flex-1 px-4 py-3 bg-white border border-stone-200 rounded-lg text-center hover:bg-stone-50 transition-colors"
                >
                  {surahs.length === 0 ? (
                    <span className="text-[#A8A29E]">{lang === 'hr' ? 'Učitavanje...' : 'Loading...'}</span>
                  ) : (
                    <span className="text-[#292524] font-medium">
                      {selectedSura}. {currentSurah?.name || ''}
                    </span>
                  )}
                </button>
                
                <button 
                    onClick={handleNext}
                    className="p-3 bg-stone-100 rounded-lg hover:bg-stone-200 transition-colors"
                >
                    <ChevronRight className="w-5 h-5" />
                </button>
            </div>

            <div className="flex items-center gap-2 w-full">
                {preferences.reading_mode !== 'surah' && currentSurah && (
                <div className="flex-1">
                    <input
                        type="number"
                        min="1"
                        max={currentSurah.total_ayahs}
                        value={selectedAya}
                        onChange={(e) => {
                          const val = parseInt(e.target.value) || 1;
                          setSelectedAya(Math.min(val, currentSurah.total_ayahs));
                          setAudioUrl(null);
                          setIsPlaying(false);
                        }}
                        className="w-full px-4 py-3 bg-white border border-stone-200 rounded-lg text-center text-[#292524]"
                        placeholder={lang === 'hr' ? 'Ajet' : 'Ayah'}
                    />
                    <p className="text-xs text-center text-[#A8A29E] mt-1">
                      {lang === 'hr' ? `od ${currentSurah.total_ayahs} ajeta` : `of ${currentSurah.total_ayahs} ayahs`}
                    </p>
                </div>
                )}

                {/* Audio Controls */}
                {preferences.preferred_reciter !== 'aziz_alili' && (
                <div className="flex items-center gap-2 ml-auto">
                    <div className={`flex items-center px-3 py-3 rounded-lg border ${repeatMode !== 0 ? 'bg-accent/10 border-accent/30 text-accent' : 'bg-stone-50 border-stone-200 text-stone-400'}`}>
                        {repeatMode === -1 ? <InfinityIcon className="w-4 h-4" /> : <Repeat1 className="w-4 h-4" />}
                        {repeatMode > 0 && <span className="ml-1 text-xs font-bold">{repeatMode}x</span>}
                    </div>

                    <button
                    onClick={() => toggleAudio(selectedSura, selectedAya)}
                    disabled={audioLoading}
                    className={`p-3 rounded-lg transition-all ${
                        isPlaying
                        ? 'bg-primary text-white shadow-lg scale-105'
                        : 'bg-stone-100 text-[#57534E] hover:bg-stone-200'
                    }`}
                    >
                    {audioLoading ? (
                        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-current" />
                    ) : isPlaying ? (
                        <Pause className="w-5 h-5 fill-current" />
                    ) : (
                        <Play className="w-5 h-5 fill-current" />
                    )}
                    </button>
                </div>
                )}
            </div>
          </div>

          {/* Progress indicator */}
          <div className="mt-4 flex flex-wrap items-center gap-4 text-sm text-[#57534E]">
            <span className="flex items-center gap-1">
              <BookOpen className="w-4 h-4 text-primary" />
              {lang === 'hr' ? 'Pročitano:' : 'Read:'} {surahProgress.total_read || 0}
            </span>
            <span className="flex items-center gap-1">
              <BookMarked className="w-4 h-4 text-accent" />
              {lang === 'hr' ? 'Napamet:' : 'Memorized:'} {surahProgress.total_memorized || 0}
            </span>
            <span className="flex items-center gap-1">
              <Headphones className="w-4 h-4 text-blue-500" />
              {lang === 'hr' ? 'Preslušano danas:' : 'Listened today:'} {listenedToday.length}
            </span>
          </div>
        </div>

        {/* Content Display */}
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary" />
          </div>
        ) : preferences.reading_mode === 'ayah' && ayahData ? (
          /* Single Ayah View */
          <div className="bg-white/80 backdrop-blur-sm border border-stone-200/60 rounded-2xl p-6 shadow-card animate-in fade-in duration-500">
            <div className="text-center mb-6">
              <h2 className="text-2xl font-heading font-bold text-[#292524] mb-1">
                {currentSurah?.name} - {currentSurah?.name_arabic}
              </h2>
              <p className="text-sm text-[#57534E]">
                {lang === 'hr' ? 'Ajet' : 'Ayah'} {ayahData.aya}
                {surahProgress.read_ayahs?.includes(ayahData.aya) && (
                  <span className="ml-2 text-primary font-medium">✓ {lang === 'hr' ? 'pročitano' : 'read'}</span>
                )}
                {surahProgress.memorized_ayahs?.includes(ayahData.aya) && (
                  <span className="ml-2 text-accent font-medium">★ {lang === 'hr' ? 'napamet' : 'memorized'}</span>
                )}
                {isAyahListened(selectedSura, ayahData.aya) && (
                  <span className="ml-2 text-blue-500 font-medium">🎧 {lang === 'hr' ? 'preslušano' : 'listened'}</span>
                )}
              </p>
            </div>

            {preferences.show_arabic && ayahData.arabic_text && (
              <div className="bg-primary/5 rounded-xl p-8 text-center mb-6">
                <p className={`text-3xl md:text-4xl ${fontClass} leading-[2.5] text-[#292524]`} dir="rtl">
                  {ayahData.arabic_text}
                </p>
              </div>
            )}

            {preferences.show_translation && (
              <div className="bg-white rounded-xl p-6 border-l-4 border-primary mb-6 shadow-sm">
                <p className="text-lg text-[#292524] leading-relaxed font-serif">
                  {ayahData.translation}
                </p>
                {ayahData.translator_name && (
                  <p className="text-sm text-[#A8A29E] mt-4 italic">— {ayahData.translator_name}</p>
                )}
              </div>
            )}

            {/* Mark Progress Buttons */}
            <div className="flex flex-wrap gap-3 mb-6 justify-center">
              <button
                onClick={() => markAsRead(ayahData.aya, ayahData.aya, false)}
                disabled={markingProgress}
                className="flex items-center gap-2 px-4 py-2 bg-primary/10 text-primary rounded-lg font-medium hover:bg-primary/20 transition-all disabled:opacity-50"
              >
                <Check className="w-4 h-4" />
                {lang === 'hr' ? 'Označi kao pročitano' : 'Mark as Read'}
              </button>
              <button
                onClick={() => markAsRead(ayahData.aya, ayahData.aya, true)}
                disabled={markingProgress}
                className="flex items-center gap-2 px-4 py-2 bg-accent/10 text-accent rounded-lg font-medium hover:bg-accent/20 transition-all disabled:opacity-50"
              >
                <BookMarked className="w-4 h-4" />
                {lang === 'hr' ? 'Označi kao naučeno' : 'Mark as Memorized'}
              </button>
            </div>
          </div>
        ) : (
          /* Multiple Ayahs / Surah View */
          <div className="space-y-6">
            {multipleAyahs?.ayahs.map((ayah) => {
              const isCurrentlyPlaying = currentPlayingAyah?.surah === selectedSura && currentPlayingAyah?.ayah === ayah.aya;
              const isRead = surahProgress.read_ayahs?.includes(ayah.aya);
              const isMemorized = surahProgress.memorized_ayahs?.includes(ayah.aya);
              const isListened = isAyahListened(selectedSura, ayah.aya);
              
              return (
              <div 
                key={ayah.aya}
                ref={el => ayahRefs.current[ayah.aya] = el}
                id={`ayah-${ayah.aya}`} 
                className={`bg-white/80 backdrop-blur-sm border rounded-2xl p-6 shadow-card transition-all duration-500 ${
                  isCurrentlyPlaying 
                    ? 'border-primary ring-2 ring-primary/50 bg-primary/5 scale-[1.02]' 
                    : ayah.aya === selectedAya 
                      ? 'border-primary/50 ring-1 ring-primary/30' 
                      : 'border-stone-200/60'
                }`}
              >
                {/* Header with ayah number and status icons */}
                <div className="flex justify-between items-start mb-4">
                  <div className="flex items-center gap-3">
                    <span className={`inline-flex items-center justify-center w-10 h-10 rounded-full text-sm font-bold transition-colors ${
                      isCurrentlyPlaying 
                        ? 'bg-primary text-white animate-pulse' 
                        : 'bg-stone-100 text-[#57534E]'
                    }`}>
                      {ayah.aya}
                    </span>
                    {isCurrentlyPlaying && (
                      <span className="flex items-center gap-1 text-xs font-medium text-primary bg-primary/10 px-2 py-1 rounded-full">
                        <Volume2 className="w-3 h-3 animate-pulse" />
                        {lang === 'hr' ? 'Sada svira' : 'Now playing'}
                      </span>
                    )}
                  </div>
                  <div className="flex gap-2">
                     {isListened && <Headphones className="w-4 h-4 text-blue-400" title={lang === 'hr' ? 'Preslušano' : 'Listened'} />}
                     {isRead && <Check className="w-4 h-4 text-primary" title={lang === 'hr' ? 'Pročitano' : 'Read'} />}
                     {isMemorized && <BookMarked className="w-4 h-4 text-accent" title={lang === 'hr' ? 'Naučeno' : 'Memorized'} />}
                  </div>
                </div>

                {/* Arabic text */}
                {preferences.show_arabic && (
                  <p className={`text-2xl md:text-3xl ${fontClass} leading-[2.2] text-right mb-4 ${
                    isCurrentlyPlaying ? 'text-primary' : ''
                  }`} dir="rtl">
                    {ayah.arabic_text}
                  </p>
                )}

                {/* Translation */}
                {preferences.show_translation && (
                  <p className={`text-lg leading-relaxed border-t border-stone-100 pt-4 mt-4 ${
                    isCurrentlyPlaying ? 'text-[#292524] font-medium' : 'text-[#292524]'
                  }`}>
                    {ayah.translation}
                  </p>
                )}
                
                {/* Action buttons row */}
                <div className="mt-4 pt-4 border-t border-stone-100 flex flex-wrap items-center justify-between gap-2">
                  {/* Progress marking buttons */}
                  <div className="flex gap-2">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        markAsRead(ayah.aya, ayah.aya, false);
                      }}
                      disabled={markingProgress}
                      className={`flex items-center gap-1 px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${
                        isRead 
                          ? 'bg-primary/20 text-primary' 
                          : 'bg-stone-100 text-stone-500 hover:bg-primary/10 hover:text-primary'
                      }`}
                    >
                      <Check className="w-4 h-4" />
                      {lang === 'hr' ? 'Pročitano' : 'Read'}
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        markAsRead(ayah.aya, ayah.aya, true);
                      }}
                      disabled={markingProgress}
                      className={`flex items-center gap-1 px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${
                        isMemorized 
                          ? 'bg-accent/20 text-accent' 
                          : 'bg-stone-100 text-stone-500 hover:bg-accent/10 hover:text-accent'
                      }`}
                    >
                      <BookMarked className="w-4 h-4" />
                      {lang === 'hr' ? 'Hifz' : 'Memorized'}
                    </button>
                  </div>

                  {/* Audio play button */}
                  {preferences.preferred_reciter !== 'aziz_alili' && (
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedAya(ayah.aya);
                        toggleAudio(selectedSura, ayah.aya);
                      }}
                      className={`p-2 rounded-lg transition-all ${
                        isCurrentlyPlaying
                          ? 'bg-primary text-white shadow-lg'
                          : 'bg-stone-100 text-stone-500 hover:bg-primary/10 hover:text-primary'
                      }`}
                    >
                      {isCurrentlyPlaying && isPlaying ? (
                        <Pause className="w-5 h-5" />
                      ) : (
                        <Play className="w-5 h-5" />
                      )}
                    </button>
                  )}
                </div>
              </div>
            )})}
            
            {/* Pagination for Custom Mode */}
            {preferences.reading_mode === 'custom' && (
                <div className="flex justify-between mt-8">
                     <button 
                        onClick={handlePrevious}
                        className="flex items-center gap-2 px-4 py-2 bg-white border border-stone-200 rounded-lg hover:bg-stone-50"
                     >
                        <ChevronLeft className="w-4 h-4" />
                        {lang === 'hr' ? 'Prethodno' : 'Previous'}
                     </button>
                     <button 
                        onClick={handleNext}
                        className="flex items-center gap-2 px-4 py-2 bg-white border border-stone-200 rounded-lg hover:bg-stone-50"
                     >
                        {lang === 'hr' ? 'Sljedeće' : 'Next'}
                        <ChevronRight className="w-4 h-4" />
                     </button>
                </div>
            )}
          </div>
        )}

        {/* Fixed Audio Player Bar - Shows when playing in multi-ayah view */}
        {isPlaying && currentPlayingAyah && preferences.reading_mode !== 'ayah' && (
          <div className="fixed bottom-20 md:bottom-4 left-0 right-0 z-40 px-4">
            <div className="max-w-2xl mx-auto bg-white/95 backdrop-blur-xl border border-stone-200 rounded-2xl shadow-xl p-4">
              <div className="flex items-center gap-4">
                {/* Ayah info */}
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-[#292524] truncate">
                    {currentSurah?.name} - {lang === 'hr' ? 'Ajet' : 'Ayah'} {currentPlayingAyah.ayah}
                  </p>
                  <p className="text-xs text-[#57534E]">
                    {reciters.find(r => r.id === preferences.preferred_reciter)?.name || preferences.preferred_reciter}
                  </p>
                </div>

                {/* Controls */}
                <div className="flex items-center gap-2">
                  {/* Previous Ayah */}
                  <button
                    onClick={() => {
                      const prevAyah = currentPlayingAyah.ayah - 1;
                      if (prevAyah >= 1) {
                        toggleAudio(currentPlayingAyah.surah, prevAyah);
                      }
                    }}
                    className="p-2 rounded-full bg-stone-100 hover:bg-stone-200 transition-colors"
                    disabled={currentPlayingAyah.ayah <= 1}
                  >
                    <ChevronLeft className="w-5 h-5 text-[#57534E]" />
                  </button>

                  {/* Play/Pause */}
                  <button
                    onClick={() => setIsPlaying(!isPlaying)}
                    className="p-3 rounded-full bg-primary text-white shadow-lg hover:bg-primary/90 transition-all"
                  >
                    {isPlaying ? (
                      <Pause className="w-6 h-6" />
                    ) : (
                      <Play className="w-6 h-6" />
                    )}
                  </button>

                  {/* Next Ayah */}
                  <button
                    onClick={() => {
                      const nextAyah = currentPlayingAyah.ayah + 1;
                      if (nextAyah <= (currentSurah?.total_ayahs || 999)) {
                        toggleAudio(currentPlayingAyah.surah, nextAyah);
                      }
                    }}
                    className="p-2 rounded-full bg-stone-100 hover:bg-stone-200 transition-colors"
                  >
                    <ChevronRight className="w-5 h-5 text-[#57534E]" />
                  </button>

                  {/* Stop */}
                  <button
                    onClick={() => {
                      setIsPlaying(false);
                      setCurrentPlayingAyah(null);
                      setAudioUrl(null);
                    }}
                    className="p-2 rounded-full bg-stone-100 hover:bg-red-100 hover:text-red-500 transition-colors ml-2"
                  >
                    <span className="text-sm font-medium">✕</span>
                  </button>
                </div>
              </div>

              {/* Repeat indicator */}
              {repeatMode !== 0 && (
                <div className="mt-2 flex items-center gap-2 text-xs text-accent">
                  <Repeat1 className="w-3 h-3" />
                  <span>
                    {repeatMode === -1 
                      ? (lang === 'hr' ? 'Beskonačno ponavljanje' : 'Infinite repeat')
                      : `${currentRepeat + 1}/${repeatMode}`}
                  </span>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Surah Picker Modal */}
        {showSurahPicker && (
          <div 
            className="fixed inset-0 bg-black/50 z-50 flex items-end sm:items-center justify-center"
            onClick={() => {
              setShowSurahPicker(false);
              setSurahSearchQuery('');
            }}
          >
            <div 
              className="bg-white rounded-t-2xl sm:rounded-2xl w-full sm:max-w-md max-h-[80vh] overflow-hidden"
              onClick={e => e.stopPropagation()}
            >
              <div className="p-4 border-b border-stone-200">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-lg font-heading font-bold text-[#292524]">
                    {lang === 'hr' ? 'Odaberi suru' : 'Select Surah'}
                  </h3>
                  <button 
                    onClick={() => {
                      setShowSurahPicker(false);
                      setSurahSearchQuery('');
                    }}
                    className="p-2 hover:bg-stone-100 rounded-lg"
                  >
                    ✕
                  </button>
                </div>
                <input
                  type="text"
                  value={surahSearchQuery}
                  onChange={(e) => setSurahSearchQuery(e.target.value)}
                  placeholder={lang === 'hr' ? 'Pretraži sure...' : 'Search surahs...'}
                  className="w-full px-4 py-3 bg-stone-50 border border-stone-200 rounded-lg text-[#292524]"
                  autoFocus
                />
              </div>
              
              <div className="overflow-y-auto max-h-[60vh]">
                {surahs
                  .filter(surah => 
                    surah.name.toLowerCase().includes(surahSearchQuery.toLowerCase()) ||
                    surah.number.toString().includes(surahSearchQuery)
                  )
                  .map(surah => (
                    <button
                      key={surah.number}
                      onClick={() => {
                        setSelectedSura(surah.number);
                        setSelectedAya(1);
                        setAudioUrl(null);
                        setIsPlaying(false);
                        setShowSurahPicker(false);
                        setSurahSearchQuery('');
                      }}
                      className={`w-full px-4 py-3 text-left flex items-center justify-between hover:bg-stone-50 transition-colors ${
                        selectedSura === surah.number ? 'bg-primary/10' : ''
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <span className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
                          selectedSura === surah.number 
                            ? 'bg-primary text-white' 
                            : 'bg-stone-100 text-[#57534E]'
                        }`}>
                          {surah.number}
                        </span>
                        <div>
                          <p className={`font-medium ${selectedSura === surah.number ? 'text-primary' : 'text-[#292524]'}`}>
                            {surah.name}
                          </p>
                          <p className="text-xs text-[#A8A29E]">
                            {surah.total_ayahs} {lang === 'hr' ? 'ajeta' : 'ayahs'}
                          </p>
                        </div>
                      </div>
                      {selectedSura === surah.number && (
                        <Check className="w-5 h-5 text-primary" />
                      )}
                    </button>
                  ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
