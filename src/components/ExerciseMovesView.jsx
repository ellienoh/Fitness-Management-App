import { useState } from 'react';
import { apiRequest } from '../api.js';
import { BODY_FOCUS_AREAS } from '../constants.js';

function ExerciseMovesView({ exerciseMoves, runMutation }) {
  const [bodyFocusFilter, setBodyFocusFilter] = useState('');
  const [editingMove, setEditingMove] = useState(null);

  async function submitMove(event, url, method, buildBody, afterSave) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const saved = await runMutation(() => apiRequest(url, method, buildBody(data)));
    if (saved) {
      form.reset();
      afterSave?.();
    }
  }

  async function deleteMove(moveId) {
    if (window.confirm('Delete this exercise move?')) {
      await runMutation(() => apiRequest(`/api/exercise_moves/${moveId}`, 'DELETE'));
    }
  }

  const filteredMoves = exerciseMoves.filter(
    (move) => !bodyFocusFilter || move.body_focus === bodyFocusFilter,
  );

  return (
    <section className="exercise-moves-container">
      <div className="exercise-moves-header">
        <h2>Exercise Moves</h2>
        <label>
          Filter by body focus:
          <select
            className="filter-dropdown"
            value={bodyFocusFilter}
            onChange={(event) => setBodyFocusFilter(event.target.value)}
          >
            <option value="">All body focus areas</option>
            {BODY_FOCUS_AREAS.map((focus) => (
              <option key={focus} value={focus}>{focus}</option>
            ))}
          </select>
        </label>
      </div>
      {filteredMoves.length === 0 ? (
        <p>{exerciseMoves.length === 0
          ? 'No exercise moves have been created.'
          : 'No exercise moves match this body focus.'}</p>
      ) : filteredMoves.map((move) => (
        <div className="exercise-move" key={move.id}>
          {editingMove === move.id ? (
            <form onSubmit={(event) => submitMove(
              event,
              `/api/exercise_moves/${move.id}`,
              'PUT',
              (data) => ({
                name: data.get('name'),
                body_focus: data.get('body_focus'),
                calories_burned_per_minute: Number(data.get('calories_burned_per_minute')),
              }),
              () => setEditingMove(null),
            )}>
              <label>Name: <input name="name" defaultValue={move.name} required /></label>
              <label>
                Focus:
                <select name="body_focus" defaultValue={move.body_focus}>
                  {BODY_FOCUS_AREAS.map((focus) => (
                    <option key={focus} value={focus}>{focus}</option>
                  ))}
                </select>
              </label>
              <label>
                Calories/minute:
                <input
                  name="calories_burned_per_minute"
                  type="number"
                  min="0"
                  defaultValue={move.calories_burned_per_minute}
                  required
                />
              </label>
              <button type="submit">Save move</button>
              <button type="button" onClick={() => setEditingMove(null)}>Cancel</button>
            </form>
          ) : (
            <>
              <p>
                {move.name} · {move.body_focus} · {move.calories_burned_per_minute} cal/min
              </p>
              <button type="button" onClick={() => setEditingMove(move.id)}>Edit move</button>
              <button type="button" onClick={() => deleteMove(move.id)}>Delete move</button>
            </>
          )}
        </div>
      ))}
      <form onSubmit={(event) => submitMove(
        event,
        '/api/exercise_moves',
        'POST',
        (data) => ({
          name: data.get('name'),
          body_focus: data.get('body_focus'),
          calories_burned_per_minute: Number(data.get('calories_burned_per_minute')),
        }),
      )}>
        <h3>Add exercise move</h3>
        <label>Name: <input name="name" required /></label>
        <label>
          Focus:
          <select name="body_focus" required defaultValue="full body">
            {BODY_FOCUS_AREAS.map((focus) => <option key={focus} value={focus}>{focus}</option>)}
          </select>
        </label>
        <label>
          Calories/minute:
          <input name="calories_burned_per_minute" type="number" min="0" required />
        </label>
        <button type="submit">Add exercise move</button>
      </form>
    </section>
  );
}

export default ExerciseMovesView;
