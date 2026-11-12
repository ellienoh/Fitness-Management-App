import { MOODS } from '../constants.js';
import { apiRequest } from '../api.js';
import DailyLogDetails from './DailyLogDetails.jsx';

function formatMetric(value, unit = '') {
  if (value === null || value === undefined) return 'N/A';
  return `${value.toLocaleString(undefined, { maximumFractionDigits: 2 })}${unit ? ` ${unit}` : ''}`;
}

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
  async function deleteDailyLog(event, logDate) {
    event.preventDefault();
    event.stopPropagation();
    if (window.confirm(`Delete the daily log for ${logDate} and all its details?`)) {
      await runMutation(() => apiRequest(`/api/daily_logs/${logDate}`, 'DELETE'));
    }
  }

  return (
    <>
        {!todayExists ? (
          <div className="add-log-container">
            <h2>Add Daily Log</h2>
            <form className="add-log-form" onSubmit={onAddLog}>
              <div className="add-log-regular">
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
        ) : <p>Today's log already exists.</p>}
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
                <label>
                  Mood:
                  <select className="filter-dropdown" name="mood" defaultValue="">
                    <option value="">Any mood</option>
                    {MOODS.map((mood) => <option key={mood} value={mood}>{mood}</option>)}
                  </select>
                </label>
                <label>
                  Minimum sleep duration (minutes):
                  <input
                    className="filter-dropdown"
                    type="number"
                    min="0"
                    name="min_sleep_duration"
                  />
                </label>
                <label>
                  Maximum sleep duration (minutes):
                  <input
                    className="filter-dropdown"
                    type="number"
                    min="0"
                    name="max_sleep_duration"
                  />
                </label>
                <label>
                  Minimum exercise duration (minutes):
                  <input
                    className="filter-dropdown"
                    type="number"
                    min="0"
                    name="min_exercise_duration"
                  />
                </label>
                <label>
                  Maximum exercise duration (minutes):
                  <input
                    className="filter-dropdown"
                    type="number"
                    min="0"
                    name="max_exercise_duration"
                  />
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
                    <button
                      type="button"
                      onClick={(event) => deleteDailyLog(event, log.date)}
                    >
                      Delete daily log
                    </button>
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
                Steps: average {formatMetric(dailyLogReport.average_steps)} · total{' '}
                {formatMetric(dailyLogReport.total_steps)}
              </p>
              <p>
                Water: average {formatMetric(dailyLogReport.average_water_liters, 'L')} · total{' '}
                {formatMetric(dailyLogReport.total_water_liters, 'L')}
              </p>
              <p>
                Mood average (1 = bad, 5 = great):{' '}
                {formatMetric(dailyLogReport.average_mood, '/ 5')}
              </p>
              <p>
                Sleep: average {formatMetric(dailyLogReport.average_sleep_minutes, 'min')} · total{' '}
                {formatMetric(dailyLogReport.total_sleep_minutes, 'min')}
              </p>
              <p>
                Sleep quality average (1 = bad, 5 = great):{' '}
                {formatMetric(dailyLogReport.average_sleep_quality, '/ 5')}
              </p>
              <p>
                Calories consumed: average{' '}
                {formatMetric(dailyLogReport.average_calories_consumed)} · total{' '}
                {formatMetric(dailyLogReport.total_calories_consumed)}
              </p>
              <p>
                Protein: average {formatMetric(dailyLogReport.average_protein_g, 'g')} · total{' '}
                {formatMetric(dailyLogReport.total_protein_g, 'g')}
              </p>
              <p>
                Carbs: average {formatMetric(dailyLogReport.average_carbs_g, 'g')} · total{' '}
                {formatMetric(dailyLogReport.total_carbs_g, 'g')}
              </p>
              <p>
                Fat: average {formatMetric(dailyLogReport.average_fat_g, 'g')} · total{' '}
                {formatMetric(dailyLogReport.total_fat_g, 'g')}
              </p>
              <p>
                Exercise calories burned: average{' '}
                {formatMetric(dailyLogReport.average_exercise_calories_burned)} · total{' '}
                {formatMetric(dailyLogReport.total_exercise_calories_burned)}
              </p>
              <p>
                Exercise duration: average{' '}
                {formatMetric(dailyLogReport.average_exercise_duration_minutes, 'min')} · total{' '}
                {formatMetric(dailyLogReport.total_exercise_duration_minutes, 'min')}
              </p>
            </div>
          </div>
        </div>
    </>
  );
}

export default DailyLogsView;
