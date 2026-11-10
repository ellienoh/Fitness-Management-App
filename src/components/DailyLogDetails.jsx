import { useState } from 'react';
import { apiRequest } from '../api.js';
import { MEAL_TYPES, MOODS, SLEEP_QUALITIES, SLEEP_TYPES } from '../constants.js';
import { exerciseTime, localDateTime } from '../dateTime.js';
import ExerciseMovePicker from './ExerciseMovePicker.jsx';
import MealFoodPicker from './MealFoodPicker.jsx';

function DailyLogDetails({ log, foods, exerciseMoves, runMutation }) {
  const [editingLog, setEditingLog] = useState(false);
  const [editingSleep, setEditingSleep] = useState(null);
  const [editingMeal, setEditingMeal] = useState(null);
  const [editingExercise, setEditingExercise] = useState(null);

  async function submitForm(event, url, method, buildBody, afterSave) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const saved = await runMutation(() => apiRequest(url, method, buildBody(data)));
    if (saved) {
      form.reset();
      afterSave?.();
    }
  }

  async function deleteRecord(url) {
    if (window.confirm('Delete this item?')) {
      await runMutation(() => apiRequest(url, 'DELETE'));
    }
  }

  const existingMealTypes = new Set(
    log.meals.filter((meal) => meal.meal_type !== 'snack').map((meal) => meal.meal_type),
  );
  const availableMealTypes = MEAL_TYPES.filter(
    (type) => type === 'snack' || !existingMealTypes.has(type),
  );

  function exerciseBody(data) {
    return {
      day_date: log.date,
      start_time: data.get('start_time'),
      duration_minutes: Number(data.get('duration_minutes')),
      move_ids: data.getAll('move_ids').map(Number),
    };
  }

  return (
    <div className="daily-log-expanded">
      <section>
        <h4>Daily log details</h4>
        {editingLog ? (
          <form onSubmit={(event) => submitForm(
            event,
            `/api/daily_logs/${log.date}`,
            'PUT',
            (data) => ({
              mood: data.get('mood'),
              steps: Number(data.get('steps')),
              water_liters: Number(data.get('water_liters')),
              note: data.get('note'),
            }),
            () => setEditingLog(false),
          )}>
            <label>
              Mood:
              <select name="mood" defaultValue={log.mood} required>
                {MOODS.map((mood) => <option key={mood} value={mood}>{mood}</option>)}
              </select>
            </label>
            <label>
              Steps:
              <input name="steps" type="number" min="0" defaultValue={log.steps} required />
            </label>
            <label>
              Water (liters):
              <input
                name="water_liters"
                type="number"
                min="0"
                step="0.1"
                defaultValue={log.water_liters}
                required
              />
            </label>
            <label>
              Note:
              <textarea name="note" defaultValue={log.note} />
            </label>
            <button type="submit">Save daily log</button>
            <button type="button" onClick={() => setEditingLog(false)}>Cancel</button>
          </form>
        ) : (
          <>
            <p>Mood: {log.mood || 'Not set'}</p>
            <p>Steps: {log.steps}</p>
            <p>Water: {log.water_liters} liters</p>
            <p>Note: {log.note || 'No note added.'}</p>
            <button type="button" onClick={() => setEditingLog(true)}>Edit daily log</button>
          </>
        )}
      </section>

      <section>
        <h4>Sleep logs</h4>
        {log.sleep_records.length === 0 && <p>No sleep logs.</p>}
        {log.sleep_records.map((sleep) => (
          <div key={sleep.id}>
            {editingSleep === sleep.id ? (
              <form onSubmit={(event) => submitForm(
                event,
                `/api/sleep_records/${sleep.id}`,
                'PUT',
                (data) => ({
                  sleep_type: data.get('sleep_type'),
                  sleep_quality: data.get('sleep_quality'),
                  start_time: data.get('start_time'),
                  end_time: data.get('end_time'),
                  day_date: log.date,
                }),
                () => setEditingSleep(null),
              )}>
                <label>
                  Type:
                  <select name="sleep_type" defaultValue={sleep.sleep_type}>
                    {SLEEP_TYPES.map((type) => <option key={type} value={type}>{type}</option>)}
                  </select>
                </label>
                <label>
                  Quality:
                  <select name="sleep_quality" defaultValue={sleep.sleep_quality}>
                    {SLEEP_QUALITIES.map((quality) => (
                      <option key={quality} value={quality}>{quality}</option>
                    ))}
                  </select>
                </label>
                <label>
                  Start:
                  <input
                    name="start_time"
                    type="datetime-local"
                    defaultValue={localDateTime(sleep.start_time)}
                    required
                  />
                </label>
                <label>
                  End:
                  <input
                    name="end_time"
                    type="datetime-local"
                    defaultValue={localDateTime(sleep.end_time)}
                    required
                  />
                </label>
                <button type="submit">Save sleep log</button>
                <button type="button" onClick={() => setEditingSleep(null)}>Cancel</button>
              </form>
            ) : (
              <>
                <p>
                  {sleep.sleep_type} · {sleep.sleep_quality} ·{' '}
                  {localDateTime(sleep.start_time)} to {localDateTime(sleep.end_time)}
                </p>
                <button type="button" onClick={() => setEditingSleep(sleep.id)}>Edit</button>
                <button
                  type="button"
                  onClick={() => deleteRecord(`/api/sleep_records/${sleep.id}`)}
                >
                  Delete
                </button>
              </>
            )}
          </div>
        ))}
        <form onSubmit={(event) => submitForm(
          event,
          '/api/sleep_records',
          'POST',
          (data) => ({
            day_date: log.date,
            sleep_type: data.get('sleep_type'),
            sleep_quality: data.get('sleep_quality'),
            start_time: data.get('start_time'),
            end_time: data.get('end_time'),
          }),
        )}>
          <h5>Add sleep log</h5>
          <label>
            Type:
            <select name="sleep_type" required defaultValue="night">
              {SLEEP_TYPES.map((type) => <option key={type} value={type}>{type}</option>)}
            </select>
          </label>
          <label>
            Quality:
            <select name="sleep_quality" required defaultValue="good">
              {SLEEP_QUALITIES.map((quality) => (
                <option key={quality} value={quality}>{quality}</option>
              ))}
            </select>
          </label>
          <label>
            Start:
            <input name="start_time" type="datetime-local" required />
          </label>
          <label>
            End:
            <input name="end_time" type="datetime-local" required />
          </label>
          <button type="submit">Add sleep log</button>
        </form>
      </section>

      <section>
        <h4>Meals</h4>
        {log.meals.length === 0 && <p>No meals logged.</p>}
        {log.meals.map((meal) => (
          <div key={meal.id}>
            {editingMeal === meal.id ? (
              <form onSubmit={(event) => submitForm(
                event,
                `/api/meals/${meal.id}`,
                'PUT',
                (data) => ({ meal_type: data.get('meal_type'), day_date: log.date }),
                () => setEditingMeal(null),
              )}>
                <label>
                  Meal:
                  <select name="meal_type" defaultValue={meal.meal_type}>
                    {MEAL_TYPES.map((type) => (
                      <option
                        key={type}
                        value={type}
                        disabled={type !== meal.meal_type
                          && type !== 'snack'
                          && existingMealTypes.has(type)}
                      >
                        {type}
                      </option>
                    ))}
                  </select>
                </label>
                <button type="submit">Save meal</button>
                <button type="button" onClick={() => setEditingMeal(null)}>Cancel</button>
              </form>
            ) : (
              <>
                <h5>{meal.meal_type}</h5>
                <button type="button" onClick={() => setEditingMeal(meal.id)}>Edit meal</button>
                <button
                  type="button"
                  onClick={() => deleteRecord(`/api/meals/${meal.id}`)}
                >
                  Delete meal
                </button>
              </>
            )}
            {meal.food_items.map((food) => (
              <div key={food.id}>
                <p>
                  {food.name} · {food.calories} cal · Protein {food.protein_g}g ·{' '}
                  Carbs {food.carbs_g}g · Fat {food.fat_g}g
                </p>
              </div>
            ))}
            <MealFoodPicker meal={meal} foods={foods} runMutation={runMutation} />
          </div>
        ))}
        {availableMealTypes.length > 0 && <form onSubmit={(event) => submitForm(
          event,
          '/api/meals',
          'POST',
          (data) => ({ day_date: log.date, meal_type: data.get('meal_type') }),
        )}>
          <h5>Add meal</h5>
          <label>
            Type:
            <select name="meal_type" required defaultValue={availableMealTypes[0]}>
              {availableMealTypes.map((type) => (
                <option key={type} value={type}>{type}</option>
              ))}
            </select>
          </label>
          <button type="submit">Add meal</button>
        </form>}
      </section>

      <section>
        <h4>Exercises</h4>
        {log.exercises.length === 0 && <p>No exercises logged.</p>}
        {log.exercises.map((exercise) => (
          <div key={exercise.id}>
            {editingExercise === exercise.id ? (
              <form onSubmit={(event) => submitForm(
                event,
                `/api/exercises/${exercise.id}`,
                'PUT',
                exerciseBody,
                () => setEditingExercise(null),
              )}>
                <label>
                  Start:
                  <input
                    name="start_time"
                    type="time"
                    defaultValue={exerciseTime(exercise.start_time)}
                    required
                  />
                </label>
                <label>
                  Duration (minutes):
                  <input
                    name="duration_minutes"
                    type="number"
                    min="1"
                    defaultValue={exercise.duration_minutes}
                    required
                  />
                </label>
                <ExerciseMovePicker
                  exerciseMoves={exerciseMoves}
                  initialSelection={exercise.exercise_moves}
                />
                <button type="submit">Save exercise</button>
                <button type="button" onClick={() => setEditingExercise(null)}>Cancel</button>
              </form>
            ) : (
              <>
                <p>
                  {exerciseTime(exercise.start_time)} · {exercise.duration_minutes} minutes
                </p>
                <p>
                  Moves: {exercise.exercise_moves.map((move) => move.name).join(', ') || 'None'}
                </p>
                <button type="button" onClick={() => setEditingExercise(exercise.id)}>
                  Edit exercise
                </button>
                <button
                  type="button"
                  onClick={() => deleteRecord(`/api/exercises/${exercise.id}`)}
                >
                  Delete exercise
                </button>
              </>
            )}
          </div>
        ))}
        <form onSubmit={(event) => submitForm(
          event,
          '/api/exercises',
          'POST',
          exerciseBody,
        )}>
          <h5>Add exercise</h5>
          <label>
            Start:
            <input name="start_time" type="time" required />
          </label>
          <label>
            Duration (minutes):
            <input name="duration_minutes" type="number" min="1" required />
          </label>
          <ExerciseMovePicker exerciseMoves={exerciseMoves} />
          <button type="submit">Add exercise</button>
        </form>
      </section>

    </div>
  );
}

export default DailyLogDetails;
