import { useEffect, useState } from 'react';
import './App.css';

// the command I used to create vite react: npm create vite@latest react-with-flask -- --template react

function App() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [dailyLogs, setDailyLogs] = useState([]);
  const [dailyLogReport, setDailyLogReport] = useState({
    average_steps: null,
    average_water_liters: null,
    average_mood: null,
  });
  const [filterQuery, setFilterQuery] = useState('');
  const [sortOrder, setSortOrder] = useState('date_desc');

  useEffect(() => {
    let cancelled = false;
    const fetchDailyLogs = async () => {
      setLoading(true);
      setError(null);
      const searchParams = new URLSearchParams(filterQuery);
      searchParams.set('sort', sortOrder);

      try {
        const response = await fetch(`/api/daily_logs?${searchParams.toString()}`);
        if (!response.ok) {
          const responseError = await response.json();
          throw new Error(responseError.error || `Error fetching daily logs: ${response.statusText}`);
        }
        const data = await response.json();
        if (!Array.isArray(data.daily_logs) || !data.report) {
          throw new Error('Invalid response from daily logs API.');
        }
        if (!cancelled) {
          setDailyLogs(data.daily_logs);
          setDailyLogReport(data.report);
        }
      } catch (error) {
        console.error('Error fetching daily logs:', error);
        if (!cancelled) {
          setError(error.message);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }
    fetchDailyLogs();
    return () => {
      cancelled = true;
    };
  }, [filterQuery, sortOrder]);

  
  async function handleAddLog(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    const logData = {
      date: formData.get('date'),
      mood: formData.get('mood'),
      steps: parseInt(formData.get('steps'), 10),
      water_liters: parseFloat(formData.get('water_liters')),
      note: formData.get('note'),
    };

    try {
      const res = await fetch(`/api/daily_logs`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(logData),
      });
      if (!res.ok) {
        throw new Error(`Error adding daily log: ${res.statusText}`);
      }
      e.target.reset();
    } catch (error) {
      console.error('Error adding daily log:', error);
      setError(error.message);
    }
  }

  function handleFilterChange(e) {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const searchParams = new URLSearchParams();
    ['start_date', 'end_date', 'min_steps', 'max_steps', 'min_water', 'max_water']
      .forEach((name) => {
        const value = formData.get(name)?.toString().trim();
        if (value) {
          searchParams.set(name, value);
        }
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
        <div className="add-log-container">
          <h2>Add Daily Log</h2>
          <form className="add-log-form" onSubmit={handleAddLog}>
            <div className="add-log-regular">
              <label>
                Date:
                <input type="date" name="date" required />
              </label>
              <label>
                Mood:
                <select name="mood" required>
                  <option value="">Select mood</option>
                  <option value="bad">Bad</option>
                  <option value="poor">Poor</option>
                  <option value="average">Average</option>
                  <option value="good">Good</option>
                  <option value="great">Great</option>
                </select>
              </label>
              <label>
                Steps:
                <input type="number" min="0" name="steps" required />
              </label>
              <label>
                Water Intake (liters):
                <input type="number" min="0" step="0.1" name="water_liters" required />
              </label>
              <label>
                Note:
                <textarea name="note" />
              </label>
            </div>
            <div className="add-log-sleep">
              <button type="button" onClick={(e) => {
                e.preventDefault();
                const sleepFields = document.querySelector('.add-log-sleep-fields');
                sleepFields.style.display = sleepFields.style.display === 'none' ? 'block' : 'none';
              }}>
                Add Sleep Log
              </button>
              <div className="add-log-sleep-fields" style={{ display: 'none' }}>
                <label>
                  Sleep Quality:
                  <select name="sleep_quality">
                    <option value="">Select quality</option>
                    <option value="bad">Bad</option>
                    <option value="poor">Poor</option>
                    <option value="average">Average</option>
                    <option value="good">Good</option>
                    <option value="great">Great</option>
                  </select>
                </label>
                <label>
                  Sleep Start:
                  <input type="time" name="sleep_start" />
                </label>
                <label>
                  Sleep End:
                  <input type="time" name="sleep_end" />
                </label>
              </div>
            </div>
            <button type="submit">Add Log</button>
          </form>
        </div>
        <div className="daily-logs-container">
          <div className="daily-logs-header">
            <h2>Daily Logs</h2>
            <select
              className="sort-dropdown"
              value={sortOrder}
              onChange={(e) => setSortOrder(e.target.value)}
            >
              <option value="date_desc">Sort by Date (Newest First)</option>
              <option value="date_asc">Sort by Date (Oldest First)</option>
            </select>
          </div>
          {error && <p className="error">{error}</p>}
          <div className="daily-logs-results">
            <div className="daily-logs-listing">
              <form className="daily-logs-filter" onSubmit={handleFilterChange}>
                <label>
                  From:
                  <input className="filter-dropdown" type="date" name="start_date" />
                </label>
                <label>
                  To:
                  <input className="filter-dropdown" type="date" name="end_date" />
                </label>
                <label>
                  Minimum steps:
                  <input className="filter-dropdown" type="number" min="0" name="min_steps" />
                </label>
                <label>
                  Maximum steps:
                  <input className="filter-dropdown" type="number" min="0" name="max_steps" />
                </label>
                <label>
                  Minimum water (liters):
                  <input className="filter-dropdown" type="number" min="0" step="0.1" name="min_water" />
                </label>
                <label>
                  Maximum water (liters):
                  <input className="filter-dropdown" type="number" min="0" step="0.1" name="max_water"/>
                </label>
                <button type="submit">Apply Filters</button>
                <button type="button" onClick={(e) => {e.currentTarget.form.reset(); setFilterQuery('');}}>Clear Filters</button>
              </form>
              {loading ? <p>Loading daily logs...</p> : dailyLogs.length === 0 ? (
                <p>No daily logs match these filters.</p>
              ) : dailyLogs.map((log) => (
                <div className="daily-log" key={log.date}>
                  <h3>{log.date}</h3>
                  <div className="daily-log-details">
                    <p>Mood: {log.mood}</p>
                    <p>Steps: {log.steps}</p>
                    <p>Water Intake: {log.water_liters} liters</p>
                    <p>Note: {log.note || "No note added."}</p>
                  </div>
                </div>
              ))}
            </div>
            <div className="daily-logs-report">
              <h3>Filtered Summary</h3>
              <p>
                Average steps:{' '}
                {dailyLogReport.average_steps === null
                  ? 'N/A'
                  : dailyLogReport.average_steps.toLocaleString()}
              </p>
              <p>
                Average water:{' '}
                {dailyLogReport.average_water_liters === null
                  ? 'N/A'
                  : `${dailyLogReport.average_water_liters} liters`}
              </p>
              <p>
                Average mood (1 = bad, 5 = great):{' '}
                {dailyLogReport.average_mood === null
                  ? 'N/A'
                  : `${dailyLogReport.average_mood} / 5`}
              </p>
            </div>
          </div>
        </div>
      </div>

    </>
  )
}

export default App;
