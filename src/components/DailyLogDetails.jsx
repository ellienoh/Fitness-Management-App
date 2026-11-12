import { useState } from 'react';
import { apiRequest } from '../api.js';
import { MEAL_TYPES, MOODS, SLEEP_QUALITIES, SLEEP_TYPES } from '../constants.js';
import { exerciseTime } from '../dateTime.js';
import ExerciseMovePicker from './ExerciseMovePicker.jsx';
import MealFoodPicker from './MealFoodPicker.jsx';

function DailyLogDetails({ log, foods, exerciseMoves, runMutation }) {
  const [editingLog, setEditingLog] = useState(false);
  const [editingSleep, setEditingSleep] = useState(null);
  const [editingMeal, setEditingMeal] = useState(null);
  const [editingExercise, setEditingExercise] = useState(null);
  const [addingSleep, setAddingSleep] = useState(false);
  const [addingMeal, setAddingMeal] = useState(false);
  const [addingExercise, setAddingExercise] = useState(false);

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
      exercise_moves: data.getAll('move_ids').map((moveId) => ({
        id: Number(moveId),
        duration_minutes: Number(data.get(`duration_minutes_${moveId}`)),
      })),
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
          <div className="daily-log-details">
            <p>Mood: {log.mood || 'Not set'}</p>
            <p>Steps: {log.steps}</p>
            <p>Water: {log.water_liters} liters</p>
            <p>Note: {log.note || 'No note added.'}</p>
            <h5>Daily totals</h5>
            <p>Sleep: {log.total_sleep_minutes} minutes</p>
            <p>Calories consumed: {log.total_calories_consumed}</p>
            <p>
              Protein: {log.total_protein_g}g · Carbs: {log.total_carbs_g}g · Fat: {log.total_fat_g}g
            </p>
            <p>Exercise: {log.total_exercise_duration_minutes} minutes</p>
            <p>Exercise calories burned: {log.total_exercise_calories_burned}</p>
            <button type="button" onClick={() => setEditingLog(true)}>Edit daily log</button>
          </div>
        )}
      </section>

      <section>
        <h4>Sleep logs</h4>
        <button
          type="button"
          aria-expanded={addingSleep}
          aria-controls={`add-sleep-${log.date}`}
          onClick={() => setAddingSleep((open) => !open)}
        >
          {addingSleep ? 'Cancel adding sleep log' : 'Add sleep log'}
        </button>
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
                  duration_minutes: Number(data.get('duration_minutes')),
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
                    type="time"
                    defaultValue={sleep.start_time}
                    required
                  />
                </label>
                <label>
                  Duration (minutes):
                  <input
                    name="duration_minutes"
                    type="number"
                    min="1"
                    defaultValue={sleep.duration_minutes}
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
                  {sleep.start_time} · {sleep.duration_minutes} minutes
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
        {addingSleep && (
          <form
            id={`add-sleep-${log.date}`}
            onSubmit={(event) => submitForm(
              event,
              '/api/sleep_records',
              'POST',
              (data) => ({
                day_date: log.date,
                sleep_type: data.get('sleep_type'),
                sleep_quality: data.get('sleep_quality'),
                start_time: data.get('start_time'),
                duration_minutes: Number(data.get('duration_minutes')),
              }),
              () => setAddingSleep(false),
            )}
          >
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
              Start time:
              <input name="start_time" type="time" required />
            </label>
            <label>
              Duration (minutes):
              <input name="duration_minutes" type="number" min="1" required />
            </label>
            <button type="submit">Save sleep log</button>
            <button type="button" onClick={() => setAddingSleep(false)}>Cancel</button>
          </form>
        )}
      </section>

      <section>
        <h4>Meals</h4>
        {availableMealTypes.length > 0 && (
          <button
            type="button"
            aria-expanded={addingMeal}
            aria-controls={`add-meal-${log.date}`}
            onClick={() => setAddingMeal((open) => !open)}
          >
            {addingMeal ? 'Cancel adding meal' : 'Add meal'}
          </button>
        )}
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
        {availableMealTypes.length > 0 && addingMeal && (
          <form
            id={`add-meal-${log.date}`}
            onSubmit={(event) => submitForm(
              event,
              '/api/meals',
              'POST',
              (data) => ({ day_date: log.date, meal_type: data.get('meal_type') }),
              () => setAddingMeal(false),
            )}
          >
            <label>
              Type:
              <select name="meal_type" required defaultValue={availableMealTypes[0]}>
                {availableMealTypes.map((type) => (
                  <option key={type} value={type}>{type}</option>
                ))}
              </select>
            </label>
            <button type="submit">Save meal</button>
            <button type="button" onClick={() => setAddingMeal(false)}>Cancel</button>
          </form>
        )}
      </section>

      <section>
        <h4>Exercises</h4>
        <button
          type="button"
          aria-expanded={addingExercise}
          aria-controls={`add-exercise-${log.date}`}
          onClick={() => setAddingExercise((open) => !open)}
        >
          {addingExercise ? 'Cancel adding exercise' : 'Add exercise'}
        </button>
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
                  {exerciseTime(exercise.start_time)} ·{' '}
                  {exercise.exercise_moves
                    .map((move) => `${move.name}: ${move.duration_minutes} min`)
                    .join(', ') || 'No moves'}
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
        {addingExercise && (
          <form
            id={`add-exercise-${log.date}`}
            onSubmit={(event) => submitForm(
              event,
              '/api/exercises',
              'POST',
              exerciseBody,
              () => setAddingExercise(false),
            )}
          >
            <label>
              Start:
              <input name="start_time" type="time" required />
            </label>
            <ExerciseMovePicker exerciseMoves={exerciseMoves} />
            <button type="submit">Save exercise</button>
            <button type="button" onClick={() => setAddingExercise(false)}>Cancel</button>
          </form>
        )}
      </section>

    </div>
  );
}

export default DailyLogDetails;
