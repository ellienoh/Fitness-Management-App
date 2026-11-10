import { useState } from 'react';
import { apiRequest } from '../api.js';

function MealFoodPicker({ meal, foods, runMutation }) {
  const [search, setSearch] = useState('');
  const searchTerms = search.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const matchingFoods = foods.filter((food) => (
    searchTerms.every((term) => food.name.toLocaleLowerCase().includes(term))
  ));
  const selectedIds = meal.food_items.map((food) => food.id);

  async function toggleFood(food) {
    const isSelected = selectedIds.includes(food.id);
    const url = isSelected
      ? `/api/meals/${meal.id}/food/${food.id}`
      : `/api/meals/${meal.id}/food`;
    const method = isSelected ? 'DELETE' : 'POST';
    const body = isSelected ? undefined : { food_id: food.id };
    await runMutation(() => apiRequest(url, method, body));
  }

  return (
    <div className="meal-food-picker">
      <label>
        Search food items:
        <input
          type="search"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search by name"
        />
      </label>
      <p>
        Selected foods: {meal.food_items.map((food) => food.name).join(', ') || 'None'}
      </p>
      {matchingFoods.length === 0 ? (
        <p>No food items match this search.</p>
      ) : (
        <ul>
          {matchingFoods.map((food) => {
            const selected = selectedIds.includes(food.id);
            return (
              <li key={food.id}>
                <span>{food.name} · {food.calories} cal</span>
                <button
                  type="button"
                  aria-pressed={selected}
                  onClick={() => toggleFood(food)}
                >
                  {selected ? 'Remove from meal' : 'Add to meal'}
                </button>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

export default MealFoodPicker;
