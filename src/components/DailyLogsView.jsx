import { MOODS } from '../constants.js';
import DailyLogDetails from './DailyLogDetails.jsx';

function DailyLogsView({
  todayExists,
  dailyLogs,
  dailyLogReport,
  loading,
  foods,
  exerciseMoves,
  runMutation,
  sortOrder,
  onSortOrderChange,
  onAddLog,
  onFilterChange,
  onClearFilters,
}) {
  return (
    <>
        {todayExists === false && (
          <div className="add-log-container">
            <h2>Add Daily Log</h2>
            <form className="add-log-form" onSubmit={onAddLog}>
              <div className="add-log-regular">
                <label>
                  Date:
                  <input type="date" name="date" required />
                </label>
                <label>
                  Mood:
                  <select name="mood" required defaultValue="">
                    <option value="" disabled>Select mood</option>
                    {MOODS.map((mood) => <option key={mood} value={mood}>{mood}</option>)}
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
              <button type="submit">Add Log</button>
            </form>
          </div>
        )}
        <div className="daily-logs-container">
          <div className="daily-logs-header">
            <h2>Daily Logs</h2>
            <select
              className="sort-dropdown"
              value={sortOrder}
              onChange={(event) => onSortOrderChange(event.target.value)}
            >
              <option value="date_desc">Sort by Date (Newest First)</option>
              <option value="date_asc">Sort by Date (Oldest First)</option>
            </select>
          </div>
          {loading && <p>Loading daily logs...</p>}
          <div className="daily-logs-results">
            <div className="daily-logs-listing">
              <form className="daily-logs-filter" onSubmit={onFilterChange}>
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
                  <input className="filter-dropdown" type="number" min="0" step="0.1" name="max_water" />
                </label>
                <button type="submit">Apply Filters</button>
                <button
                  type="button"
                  onClick={(event) => {
                    event.currentTarget.form.reset();
                    onClearFilters();
                  }}
                >
                  Clear Filters
                </button>
              </form>
              {!loading && dailyLogs.length === 0 && <p>No daily logs match these filters.</p>}
              {dailyLogs.map((log) => (
                <details className="daily-log" key={log.date} style={{ display: 'block' }}>
                  <summary>
                    <h3>{log.date}</h3>
                    <div className="daily-log-details">
                      <p>Mood: {log.mood || 'Not set'}</p>
                      <p>Steps: {log.steps}</p>
                      <p>Water Intake: {log.water_liters} liters</p>
                    </div>
                  </summary>
                  <DailyLogDetails
                    log={log}
                    foods={foods}
                    exerciseMoves={exerciseMoves}
                    runMutation={runMutation}
                  />
                </details>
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
    </>
  );
}

export default DailyLogsView;
