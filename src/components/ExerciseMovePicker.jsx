import { useState } from 'react';
import { apiRequest } from '../api.js';
import { BODY_FOCUS_AREAS } from '../constants.js';

function ExerciseMovePicker({ exerciseMoves, initialSelection = [] }) {
  const [search, setSearch] = useState('');
  const [bodyFocus, setBodyFocus] = useState('');
  const [searchResult, setSearchResult] = useState(null);
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState(null);
  const [selectedIds, setSelectedIds] = useState(
    initialSelection.map((move) => String(move.id)),
  );
  const [durations, setDurations] = useState(
    Object.fromEntries(
      initialSelection.map((move) => [
        String(move.id),
        move.duration_minutes === undefined ? '' : String(move.duration_minutes),
      ]),
    ),
  );

  const matchingMoves = searchResult?.source === exerciseMoves ? searchResult.moves : [];
  const selectedMoves = exerciseMoves.filter(
    (move) => selectedIds.includes(String(move.id)),
  );

  async function searchExerciseMoves() {
    const searchParams = new URLSearchParams();
    searchParams.set('q', search.trim());
    if (bodyFocus) searchParams.set('body_focus', bodyFocus);
    setSearching(true);
    setSearchError(null);
    try {
      const data = await apiRequest(`/api/exercise_moves?${searchParams.toString()}`);
      setSearchResult({ source: exerciseMoves, moves: data.exercise_moves });
    } catch (error) {
      console.error('Error searching exercise moves for exercise:', error);
      setSearchError(error.message);
    } finally {
      setSearching(false);
    }
  }

  function toggleMove(moveId) {
    const id = String(moveId);
    if (selectedIds.includes(id)) {
      setSelectedIds((selected) => selected.filter((selectedId) => selectedId !== id));
      setDurations((current) => {
        const next = { ...current };
        delete next[id];
        return next;
      });
    } else {
      setDurations((current) => ({ ...current, [id]: '' }));
      setSelectedIds((selected) => [...selected, id]);
    }
  }

  return (
    <div className="exercise-move-picker">
      <div className="exercise-move-search">
        <label>
          Search exercise moves:
          <input
            type="search"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search by name"
          />
        </label>
        <label>
          Filter by body focus:
          <select
            value={bodyFocus}
            onChange={(event) => setBodyFocus(event.target.value)}
          >
            <option value="">All body focus areas</option>
            {BODY_FOCUS_AREAS.map((focus) => (
              <option key={focus} value={focus}>{focus}</option>
            ))}
          </select>
        </label>
        <button type="button" onClick={searchExerciseMoves} disabled={searching}>
          {searching ? 'Searching...' : 'Search'}
        </button>
      </div>
      {searchError && <p className="error">{searchError}</p>}
      {selectedIds.map((id) => (
        <input key={id} type="hidden" name="move_ids" value={id} />
      ))}
      <p>
        Selected move durations (minutes):
      </p>
      {selectedMoves.length === 0 && <p>No moves selected.</p>}
      {selectedMoves.map((move) => (
        <label key={move.id}>
          {move.name} duration (minutes):
          <input
            type="number"
            name={`duration_minutes_${move.id}`}
            min="1"
            value={durations[String(move.id)] ?? ''}
            onChange={(event) => {
              const { value } = event.target;
              setDurations((current) => ({ ...current, [String(move.id)]: value }));
            }}
            required
          />
        </label>
      ))}
      {matchingMoves.length === 0 ? (
        <p>No exercise moves match this search.</p>
      ) : (
        <ul>
          {matchingMoves.map((move) => {
            const selected = selectedIds.includes(String(move.id));
            return (
              <li key={move.id}>
                <span>{move.name} · {move.body_focus}</span>
                <button
                  type="button"
                  aria-pressed={selected}
                  onClick={() => toggleMove(move.id)}
                >
                  {selected ? 'Remove from exercise' : 'Add to exercise'}
                </button>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

export default ExerciseMovePicker;
