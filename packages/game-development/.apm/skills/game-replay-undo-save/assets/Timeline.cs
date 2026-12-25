// Records a match, jumps to any tick, and undoes. Needs GameRules.cs of game-simulation-core.
using System;
using System.Collections.Generic;

namespace Game.Rules
{
    public sealed class Timeline : IMatch
    {
        private static readonly Command[] NoCommands = new Command[0];
        private readonly GameConfig _config;
        private readonly int _checkpointEvery;
        private readonly List<Command[]> _log = new List<Command[]>();            // one entry for each tick
        private readonly List<GameState> _checkpoints = new List<GameState>();    // ticks 0, N, 2N ...
        private readonly List<GameEvent> _discarded = new List<GameEvent>();
        private readonly int _startTick;

        public Timeline(GameConfig config, GameState start, int checkpointEvery = 300)
        {
            _config = config; _checkpointEvery = checkpointEvery; _startTick = start.Tick;
            State = start.Copy();
            _checkpoints.Add(start.Copy());
        }

        public GameState State { get; }
        public int EndTick => _startTick + _log.Count;
        public bool CanAdvance => State.Tick == EndTick;

        /// <summary>Goes up at each undo. A command that carries an older number belongs to an abandoned timeline.</summary>
        public int Branch { get; private set; }

        /// <summary>Live play: record the commands and run one tick. The events are for the display.</summary>
        public void Advance(IReadOnlyList<Command> commands, List<GameEvent> events)
        {
            if (!CanAdvance) throw new InvalidOperationException("Go to the end, or undo, before you play on.");
            var copy = NoCommands;
            if (commands.Count > 0)
            {
                copy = new Command[commands.Count];
                for (int i = 0; i < copy.Length; i++) copy[i] = commands[i];
            }
            _log.Add(copy);
            Run(events);
        }

        /// <summary>Replay playback: run the next recorded tick.</summary>
        public bool PlayRecorded(List<GameEvent> events)
        {
            if (State.Tick >= EndTick) return false;
            Run(events);
            return true;
        }

        /// <summary>Jump to a tick. The recording does not change. Events of the skipped ticks are dropped.</summary>
        public void GoTo(int tick)
        {
            if (tick < _startTick || tick > EndTick) throw new ArgumentOutOfRangeException(nameof(tick));
            int nearest = (tick - _startTick) / _checkpointEvery;
            State.CopyFrom(_checkpoints[Math.Min(nearest, _checkpoints.Count - 1)]);
            while (State.Tick < tick) { _discarded.Clear(); Run(_discarded); }
        }

        /// <summary>Undo: go back to a tick and forget everything after it.</summary>
        public void UndoTo(int tick)
        {
            GoTo(tick);
            _log.RemoveRange(tick - _startTick, EndTick - tick);
            int keep = (tick - _startTick) / _checkpointEvery + 1;
            if (_checkpoints.Count > keep) _checkpoints.RemoveRange(keep, _checkpoints.Count - keep);
            Branch++;
        }

        private void Run(List<GameEvent> events)
        {
            Simulation.Step(State, _log[State.Tick - _startTick], _config, events);
            int played = State.Tick - _startTick;
            if (played % _checkpointEvery == 0 && played / _checkpointEvery == _checkpoints.Count)
                _checkpoints.Add(State.Copy());
        }
    }

    /// <summary>Shows a recording through the same interface as a live match. Input is ignored.</summary>
    public sealed class Playback : IMatch
    {
        private readonly Timeline _timeline;
        public Playback(Timeline timeline) => _timeline = timeline;
        public GameState State => _timeline.State;
        public bool CanAdvance => _timeline.State.Tick < _timeline.EndTick;
        public void Advance(IReadOnlyList<Command> commands, List<GameEvent> events) => _timeline.PlayRecorded(events);
    }
}
