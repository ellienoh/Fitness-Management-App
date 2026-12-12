import { useState } from 'react';
import { apiRequest } from '../api.js';

function MealFoodPicker({ meal, foods, runMutation }) {
  const [search, setSearch] = useState('');
  const [searchResult, setSearchResult] = useState(null);
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState(null);
  const selectedIds = meal.food_items.map((food) => food.id);

  const matchingFoods = searchResult?.source === foods ? searchResult.foods : [];

  async function searchFoods(event) {
    event.preventDefault();
    const searchParams = new URLSearchParams();
    searchParams.set('q', search.trim());
    setSearching(true);
    setSearchError(null);
    try {
      const data = await apiRequest(`/api/foods?${searchParams.toString()}`);
      setSearchResult({ source: foods, foods: data.foods });
    } catch (error) {
      console.error('Error searching foods for meal:', error);
      setSearchError(error.message);
    } finally {
      setSearching(false);
    }
  }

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
      <form onSubmit={searchFoods}>
        <label>
          Search food items:
          <input
            type="search"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search by name"
          />
        </label>
        <button type="submit" disabled={searching}>
          {searching ? 'Searching...' : 'Search'}
        </button>
      </form>
      {searchError && <p className="error">{searchError}</p>}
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
