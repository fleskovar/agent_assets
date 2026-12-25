// The player's side of a server-authoritative game. Needs GameRules.cs of game-simulation-core.
using System;
using System.Collections.Generic;

namespace Game.Rules
{
    /// <summary>
    /// Runs ahead of the server with the local commands. When a server state arrives, it goes back to that
    /// state and replays the local commands that the server had not used yet.
    /// </summary>
    public sealed class PredictedGame : IMatch
    {
        private readonly GameConfig _config;
        private readonly int _maxTicksAhead;
        private readonly List<Command> _pending = new List<Command>();
        private readonly List<Command> _tickCommands = new List<Command>();
        private readonly List<GameEvent> _replayed = new List<GameEvent>();
        private int _confirmedTick;

        public PredictedGame(GameConfig config, GameState start, int maxTicksAhead = 30)
        { _config = config; _maxTicksAhead = maxTicksAhead; _confirmedTick = start.Tick; State = start.Copy(); }

        public GameState State { get; }
        public int Branch { get; private set; }

        /// <summary>False: too far ahead of the server. Wait, and show a message if it lasts.</summary>
        public bool CanAdvance => State.Tick - _confirmedTick < _maxTicksAhead;

        /// <summary>Runs one tick with the local commands. Send the same commands and Branch to the server.</summary>
        public void Advance(IReadOnlyList<Command> localCommands, List<GameEvent> events)
        {
            if (!CanAdvance) throw new InvalidOperationException("Check CanAdvance first.");
            for (int i = 0; i < localCommands.Count; i++)
            {
                if (localCommands[i].Tick != State.Tick) throw new ArgumentException("A command must carry the current tick.");
                _pending.Add(localCommands[i]);
            }
            RunTick(events);
        }

        /// <summary>
        /// Call for each server state, newest only. The events of the replayed ticks go into the list, so that the
        /// display can show what the prediction missed. It must ignore each event that it already showed.
        /// </summary>
        public void OnServerState(GameState serverState, int branch, List<GameEvent> replayedEvents)
        {
            if (branch < Branch || (branch == Branch && serverState.Tick < _confirmedTick)) return;   // late packet
            int now = State.Tick;
            if (branch > Branch) { _pending.Clear(); now = serverState.Tick; }                         // the server undid
            Branch = branch;
            _confirmedTick = serverState.Tick;
            _pending.RemoveAll(c => c.Tick < serverState.Tick);

            State.CopyFrom(serverState);
            while (State.Tick < now) RunTick(replayedEvents ?? _replayed);
            _replayed.Clear();
        }

        // Other players have no commands here. Their units keep the direction that the state holds.
        private void RunTick(List<GameEvent> events)
        {
            _tickCommands.Clear();
            for (int i = 0; i < _pending.Count; i++) if (_pending[i].Tick == State.Tick) _tickCommands.Add(_pending[i]);
            Simulation.Step(State, _tickCommands, _config, events);
        }
    }
}
