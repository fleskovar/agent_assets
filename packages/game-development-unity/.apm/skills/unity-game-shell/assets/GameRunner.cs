// Runs the rules at a fixed rate and lets views draw between two ticks. No rule belongs in this file.
using System;
using System.Collections.Generic;
using Game.Rules;
using UnityEngine;

namespace Game.Unity
{
    /// <summary>Turns input into commands: keyboard, a bot or a recording.</summary>
    public interface ICommandSource
    {
        void Collect(int tick, List<Command> into);
    }

    public sealed class GameRunner : MonoBehaviour
    {
        // After a long freeze, drop time instead of running so many ticks that the next frame is late too.
        private const int MaxTicksPerFrame = 8;

        private readonly List<Command> _commands = new List<Command>();
        private readonly List<GameEvent> _events = new List<GameEvent>();
        private readonly GameState _previous = new GameState();
        private IMatch _match;
        private IReadOnlyList<ICommandSource> _sources;
        private double _unspent;

        /// <summary>The start-up script subscribes here. For sounds, effects and UI only, never for rules.</summary>
        public event Action<GameEvent> Happened;

        public GameState Previous => _previous;
        public GameState Current => _match.State;
        /// <summary>How far the display is between Previous and Current, from 0 to 1.</summary>
        public float Blend { get; private set; }

        /// <summary>Sources in player order, so that commands always arrive in the same order.</summary>
        public void Begin(IMatch match, IReadOnlyList<ICommandSource> sources)
        {
            _match = match; _sources = sources; _unspent = 0;
            _previous.CopyFrom(match.State);
        }

        private void Update()
        {
            if (_match != null) RunFor(Time.unscaledDeltaTime);
        }

        public void RunFor(double seconds)
        {
            const double tickLength = 1.0 / Simulation.TicksPerSecond;
            _unspent = Math.Min(_unspent + seconds, MaxTicksPerFrame * tickLength);
            while (_unspent >= tickLength && _match.CanAdvance)
            {
                _unspent -= tickLength;
                _previous.CopyFrom(_match.State);
                _commands.Clear(); _events.Clear();
                for (int i = 0; i < _sources.Count; i++) _sources[i].Collect(_match.State.Tick, _commands);
                _match.Advance(_commands, _events);
                Report(_events);
            }
            Blend = (float)Math.Min(1.0, _unspent / tickLength);
        }

        /// <summary>Tells the display what happened. Online, also call it with the events of the replayed ticks.</summary>
        public void Report(List<GameEvent> events)
        {
            for (int i = 0; i < events.Count; i++) Happened?.Invoke(events[i]);
        }

        /// <summary>Call after an undo or a jump, so that nothing slides from the old position to the new one.</summary>
        public void Snap() => _previous.CopyFrom(_match.State);
    }
}
