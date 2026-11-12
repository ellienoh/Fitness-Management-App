import { useState } from 'react';

function ExerciseMovePicker({ exerciseMoves, initialSelection = [] }) {
  const [search, setSearch] = useState('');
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
  const searchTerms = search.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const matchingMoves = exerciseMoves.filter((move) => {
    const searchableText = `${move.name} ${move.body_focus}`.toLocaleLowerCase();
    return searchTerms.every((term) => searchableText.includes(term));
  });
  const selectedMoves = exerciseMoves.filter(
    (move) => selectedIds.includes(String(move.id)),
  );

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
      <label>
        Search exercise moves:
        <input
          type="search"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search by name or body focus"
        />
      </label>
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
