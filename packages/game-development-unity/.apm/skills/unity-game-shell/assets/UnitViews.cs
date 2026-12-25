// Keeps one object on the screen for each unit in the state. Reads the state and never changes it.
using System;
using System.Collections.Generic;
using Game.Rules;
using UnityEngine;

namespace Game.Unity
{
    /// <summary>
    /// Compares the IDs in each frame. So a unit that an undo or a rollback brings back gets its view again,
    /// and one that no longer exists loses it.
    /// </summary>
    public sealed class UnitViews : MonoBehaviour
    {
        private readonly Dictionary<int, GameObject> _views = new Dictionary<int, GameObject>();
        private readonly List<int> _gone = new List<int>();
        private GameRunner _runner;
        private Func<Unit, GameObject> _create;

        public void Bind(GameRunner runner, Func<Unit, GameObject> create) { _runner = runner; _create = create; }

        private void LateUpdate()
        {
            if (_runner != null) Refresh();
        }

        public void Refresh()
        {
            GameState now = _runner.Current, previous = _runner.Previous;
            for (int i = 0; i < now.UnitCount; i++)
            {
                Unit unit = now.Units[i];
                if (!_views.TryGetValue(unit.Id.Value, out var view)) _views[unit.Id.Value] = view = _create(unit);
                Vector3 to = ToUnity(unit.Position);
                int before = previous.IndexOf(unit.Id);
                Vector3 from = before < 0 ? to : ToUnity(previous.Units[before].Position);
                view.transform.position = Vector3.Lerp(from, to, _runner.Blend);
            }

            _gone.Clear();
            foreach (int id in _views.Keys) if (now.IndexOf(new SimId(id)) < 0) _gone.Add(id);
            foreach (int id in _gone) { Destroy(_views[id]); _views.Remove(id); }
        }

        private static Vector3 ToUnity(SimVector v) => new Vector3(v.X, 0, v.Y);
    }
}
