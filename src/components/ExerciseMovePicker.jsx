import { useState } from 'react';

function ExerciseMovePicker({ exerciseMoves, initialSelection = [] }) {
  const [search, setSearch] = useState('');
  const [selectedIds, setSelectedIds] = useState(
    initialSelection.map((move) => String(move.id)),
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
    setSelectedIds((selected) => (
      selected.includes(String(moveId))
        ? selected.filter((id) => id !== String(moveId))
        : [...selected, String(moveId)]
    ));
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
        Selected moves: {selectedMoves.map((move) => move.name).join(', ') || 'None'}
      </p>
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
