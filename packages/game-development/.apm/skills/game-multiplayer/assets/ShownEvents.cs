// Stops a sound or effect from playing twice after a rollback. Needs GameRules.cs of game-simulation-core.
using System.Collections.Generic;

namespace Game.Rules
{
    /// <summary>Belongs to the display, never to the game state: a rollback must not make it forget.</summary>
    public sealed class ShownEvents
    {
        private readonly HashSet<(int, GameEventKind, int, int)> _shown = new HashSet<(int, GameEventKind, int, int)>();

        /// <summary>True only the first time that this event is seen.</summary>
        public bool IsNew(in GameEvent e) => _shown.Add((e.Tick, e.Kind, e.Source.Value, e.Target.Value));

        /// <summary>Call now and then with the last confirmed tick. No rollback can go back further than that.</summary>
        public void ForgetBefore(int tick) => _shown.RemoveWhere(e => e.Item1 < tick);

        /// <summary>Call after an undo: the same ticks will be played again, and their events are new.</summary>
        public void ForgetFrom(int tick) => _shown.RemoveWhere(e => e.Item1 >= tick);
    }
}
