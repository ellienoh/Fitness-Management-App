import { useEffect, useState } from 'react';
import './App.css';

// the command I used to create vite react: npm create vite@latest react-with-flask -- --template react

function App() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [dailyLogs, setDailyLogs] = useState([]);

  useEffect(() => {
    const fetchDailyLogs = async () => {
      setLoading(true);
      try {
        const response = await fetch('/api/daily_logs');
        if (!response.ok) {
          throw new Error(`Error fetching daily logs: ${response.statusText}`);
        }
        const data = await response.json();
        setDailyLogs(Array.isArray(data.daily_logs) ? data.daily_logs : []);
      } catch (error) {
        console.error('Error fetching daily logs:', error);
        setError(error.message);
      } finally {
        setLoading(false);
      }
    }
    fetchDailyLogs();
  }, []);

  
  async function handleAddLog(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    const logData = {
      date: formData.get('date'),
      mood: formData.get('mood'),
      body_weight_kg: parseFloat(formData.get('body_weight_kg')),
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
      const data = await res.json();
      setDailyLogs((prevLogs) => [...prevLogs, data.daily_log]);
      e.target.reset(); // Reset the form after successful submission
    } catch (error) {
      console.error('Error adding daily log:', error);
      setError(error.message);
    }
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
          <form onSubmit={handleAddLog}>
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
              Body Weight (kg):
              <input type="number" step="0.1" name="body_weight_kg" required />
            </label>
            <label>
              Steps:
              <input type="number" name="steps" required />
            </label>
            <label>
              Water Intake (liters):
              <input type="number" step="0.1" name="water_liters" required />
            </label>
            <label>
              Note:
              <textarea name="note" />
            </label>
            <button type="submit">Add Log</button>
          </form>
        </div>
        <div className="daily-logs-container">
          <h2>Daily Logs</h2>
          {error && <p className="error">{error}</p>}
          {loading ? <p>Loading daily logs...</p> : dailyLogs.map((log) => (
            <div key={log.date}>
              <h3>{log.date}</h3>
              <p>Mood: {log.mood}</p>
              <p>Body Weight: {log.body_weight_kg} kg</p>
              <p>Steps: {log.steps}</p>
              <p>Water Intake: {log.water_liters} liters</p>
              <p>Note: {log.note || "No note added."}</p>
            </div>
          ))}
        </div>
      </div>

    </>
  )
}

export default App;
