// The only script that knows how the parts fit together. Put it on one object in the scene.
using System.Collections.Generic;
using Game.Rules;
using UnityEngine;

namespace Game.Unity
{
    public sealed class GameStart : MonoBehaviour
    {
        public GameRunner Runner { get; private set; }

        private void Awake()
        {
            var config = new GameConfig();                       // later: load it from a config file
            var state = new GameState { Random = 12345 };        // later: a new seed for each match, never 0
            state.Spawn(0, new SimVector(-3, 0), config);
            state.Spawn(1, new SimVector(3, 0), config);

            Runner = gameObject.AddComponent<GameRunner>();
            // Placeholder art. Later: a prefab from the asset catalog.
            gameObject.AddComponent<UnitViews>().Bind(Runner, unit => GameObject.CreatePrimitive(PrimitiveType.Capsule));
            Runner.Happened += e => Debug.Log($"{e.Tick}: {e.Kind} {e.Target} {e.Amount}");
            Runner.Begin(CreateMatch(config, state), new ICommandSource[] { new WalkingBot(0), new WalkingBot(1) });
        }

        // To record and undo: new Timeline(config, state). To watch a recording: new Playback(timeline).
        // Online play needs more than this line: see "Change the mode" in the skill unity-game-shell.
        private static IMatch CreateMatch(GameConfig config, GameState state) => new SimpleMatch(config, state);

        private sealed class SimpleMatch : IMatch
        {
            private readonly GameConfig _config;
            public SimpleMatch(GameConfig config, GameState state) { _config = config; State = state; }
            public GameState State { get; }
            public bool CanAdvance => true;
            public void Advance(IReadOnlyList<Command> commands, List<GameEvent> events) =>
                Simulation.Step(State, commands, _config, events);
        }

        private sealed class WalkingBot : ICommandSource
        {
            private readonly int _player;
            public WalkingBot(int player) => _player = player;
            public void Collect(int tick, List<Command> into)
            {
                if (tick % 120 == 0) into.Add(Command.SetMove(tick, _player, tick / 120 % 2 == 0 ? 1 : -1, 0));
            }
        }
    }
}
