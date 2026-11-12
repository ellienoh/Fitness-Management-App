import { useEffect, useState } from 'react';
import './App.css';
import { apiRequest } from './api.js';
import DailyLogsView from './components/DailyLogsView.jsx';
import ExerciseMovesView from './components/ExerciseMovesView.jsx';
import FoodItemsView from './components/FoodItemsView.jsx';

function App() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [dailyLogs, setDailyLogs] = useState([]);
  const [dailyLogReport, setDailyLogReport] = useState({
    average_steps: null,
    average_water_liters: null,
    average_mood: null,
  });
  const [todayExists, setTodayExists] = useState(false);
  const [foods, setFoods] = useState([]);
  const [exerciseMoves, setExerciseMoves] = useState([]);
  const [filterQuery, setFilterQuery] = useState('');
  const [sortOrder, setSortOrder] = useState('date_desc');
  const [refreshes, setRefreshes] = useState(0);
  const [activeView, setActiveView] = useState('daily_logs');

  useEffect(() => {
    let cancelled = false;
    const fetchDailyLogs = async () => {
      setLoading(true);
      setError(null);
      const searchParams = new URLSearchParams(filterQuery);
      searchParams.set('sort', sortOrder);

      try {
        const data = await apiRequest(`/api/daily_logs?${searchParams.toString()}`);
        if (!Array.isArray(data.daily_logs) || !data.report) {
          throw new Error('Invalid response from daily logs API.');
        }
        if (!cancelled) {
          setDailyLogs(data.daily_logs);
          setDailyLogReport(data.report);
          setTodayExists(data.today_exists);
        }
      } catch (fetchError) {
        console.error('Error fetching daily logs:', fetchError);
        if (!cancelled) setError(fetchError.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    };
    fetchDailyLogs();
    return () => {
      cancelled = true;
    };
  }, [filterQuery, sortOrder, refreshes]);

  useEffect(() => {
    let cancelled = false;
    async function fetchCatalogs() {
      try {
        const [foodData, moveData] = await Promise.all([
          apiRequest('/api/foods'),
          apiRequest('/api/exercise_moves'),
        ]);
        if (!cancelled) {
          setFoods(foodData.foods);
          setExerciseMoves(moveData.exercise_moves);
        }
      } catch (fetchError) {
        console.error('Error fetching foods and exercise moves:', fetchError);
        if (!cancelled) setError(fetchError.message);
      }
    }
    fetchCatalogs();
    return () => {
      cancelled = true;
    };
  }, [refreshes]);

  async function runMutation(action) {
    setError(null);
    try {
      await action();
      setRefreshes((previousRefresh) => previousRefresh + 1);
      return true;
    } catch (mutationError) {
      console.error('Error updating daily log details:', mutationError);
      setError(mutationError.message);
      return false;
    }
  }

  async function handleAddLog(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const saved = await runMutation(() => apiRequest('/api/daily_logs', 'POST', {
      mood: data.get('mood'),
      steps: Number(data.get('steps')),
      water_liters: Number(data.get('water_liters')),
      note: data.get('note'),
    }));
    if (saved) form.reset();
  }

  function handleFilterChange(event) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const searchParams = new URLSearchParams();
    [
      'start_date',
      'end_date',
      'min_steps',
      'max_steps',
      'min_water',
      'max_water',
      'mood',
      'min_sleep_duration',
      'max_sleep_duration',
      'min_exercise_duration',
      'max_exercise_duration',
    ]
      .forEach((name) => {
        const value = data.get(name)?.toString().trim();
        if (value) searchParams.set(name, value);
      });
    setFilterQuery(searchParams.toString());
  }

  return (
    <>
      <div className="navbar">
        <h2>Fitness Tracker</h2>
      </div>
      <div className="header-container">
        <h1>Track your fitness and health!</h1>
        <p>CSS and UI is not very good, will improve later</p>
      </div>
      <div className="content-container">
        <nav className="view-navigation" aria-label="Fitness tracker views">
          <button
            type="button"
            className="view-button"
            aria-pressed={activeView === 'daily_logs'}
            onClick={() => setActiveView('daily_logs')}
          >
            Daily Logs
          </button>
          <button
            type="button"
            className="view-button"
            aria-pressed={activeView === 'exercise_moves'}
            onClick={() => setActiveView('exercise_moves')}
          >
            Exercise Moves
          </button>
          <button
            type="button"
            className="view-button"
            aria-pressed={activeView === 'food_items'}
            onClick={() => setActiveView('food_items')}
          >
            Food Items
          </button>
        </nav>
        {error && <p className="error">{error}</p>}
        {activeView === 'daily_logs' && (
          <DailyLogsView
            todayExists={todayExists}
            dailyLogs={dailyLogs}
            dailyLogReport={dailyLogReport}
            loading={loading}
            foods={foods}
            exerciseMoves={exerciseMoves}
            runMutation={runMutation}
            sortOrder={sortOrder}
            onSortOrderChange={setSortOrder}
            onAddLog={handleAddLog}
            onFilterChange={handleFilterChange}
            onClearFilters={() => setFilterQuery('')}
          />
        )}
        {activeView === 'exercise_moves' && (
          <ExerciseMovesView exerciseMoves={exerciseMoves} runMutation={runMutation} />
        )}
        {activeView === 'food_items' && (
          <FoodItemsView foods={foods} runMutation={runMutation} />
        )}
      </div>
    </>
  );
}

export default App;
