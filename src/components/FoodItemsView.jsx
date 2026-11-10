import { useState } from 'react';
import { apiRequest } from '../api.js';

function FoodItemsView({ foods, runMutation }) {
  const [search, setSearch] = useState('');
  const [editingFood, setEditingFood] = useState(null);

  async function submitFood(event, url, method, buildBody, afterSave) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const saved = await runMutation(() => apiRequest(url, method, buildBody(data)));
    if (saved) {
      form.reset();
      afterSave?.();
    }
  }

  function foodBody(data) {
    return {
      name: data.get('name'),
      calories: Number(data.get('calories')),
      protein_g: Number(data.get('protein_g')),
      carbs_g: Number(data.get('carbs_g')),
      fat_g: Number(data.get('fat_g')),
    };
  }

  async function deleteFood(foodId) {
    if (window.confirm('Delete this food item?')) {
      await runMutation(() => apiRequest(`/api/foods/${foodId}`, 'DELETE'));
    }
  }

  const searchTerms = search.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const filteredFoods = foods.filter((food) => (
    searchTerms.every((term) => food.name.toLocaleLowerCase().includes(term))
  ));

  return (
    <section className="food-items-container">
      <div className="food-items-header">
        <h2>Food Items</h2>
        <label>
          Search food items:
          <input
            type="search"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search by name"
          />
        </label>
      </div>
      {filteredFoods.length === 0 ? (
        <p>{foods.length === 0
          ? 'No food items have been created.'
          : 'No food items match this search.'}</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Calories</th>
              <th>Protein (g)</th>
              <th>Carbs (g)</th>
              <th>Fat (g)</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filteredFoods.map((food) => (
              <tr key={food.id}>
                {editingFood === food.id ? (
                  <td colSpan="6">
                    <form onSubmit={(event) => submitFood(
                      event,
                      `/api/foods/${food.id}`,
                      'PUT',
                      foodBody,
                      () => setEditingFood(null),
                    )}>
                      <label>Name: <input name="name" defaultValue={food.name} required /></label>
                      <label>Calories: <input name="calories" type="number" min="0" defaultValue={food.calories} required /></label>
                      <label>Protein (g): <input name="protein_g" type="number" min="0" defaultValue={food.protein_g} required /></label>
                      <label>Carbs (g): <input name="carbs_g" type="number" min="0" defaultValue={food.carbs_g} required /></label>
                      <label>Fat (g): <input name="fat_g" type="number" min="0" defaultValue={food.fat_g} required /></label>
                      <button type="submit">Save food</button>
                      <button type="button" onClick={() => setEditingFood(null)}>Cancel</button>
                    </form>
                  </td>
                ) : (
                  <>
                    <td>{food.name}</td>
                    <td>{food.calories}</td>
                    <td>{food.protein_g}</td>
                    <td>{food.carbs_g}</td>
                    <td>{food.fat_g}</td>
                    <td>
                      <button type="button" onClick={() => setEditingFood(food.id)}>Edit</button>
                      <button type="button" onClick={() => deleteFood(food.id)}>Delete</button>
                    </td>
                  </>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <form onSubmit={(event) => submitFood(
        event,
        '/api/foods',
        'POST',
        foodBody,
      )}>
        <h3>Add food item</h3>
        <label>Name: <input name="name" required /></label>
        <label>Calories: <input name="calories" type="number" min="0" required /></label>
        <label>Protein (g): <input name="protein_g" type="number" min="0" required /></label>
        <label>Carbs (g): <input name="carbs_g" type="number" min="0" required /></label>
        <label>Fat (g): <input name="fat_g" type="number" min="0" required /></label>
        <button type="submit">Add food item</button>
      </form>
    </section>
  );
}

export default FoodItemsView;
