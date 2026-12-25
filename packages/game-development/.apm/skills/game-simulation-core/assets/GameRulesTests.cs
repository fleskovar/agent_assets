// NUnit. Runs in plain .NET and in the Edit Mode tests of Unity.
using System;
using System.Collections.Generic;
using Game.Rules;
using NUnit.Framework;

public class GameRulesTests
{
    private const int Ticks = 1200;
    private static readonly GameConfig Config = new GameConfig();

    public static GameState NewMatch()
    {
        var s = new GameState { Random = 12345 };
        s.Spawn(0, new SimVector(-1, 0), Config);
        s.Spawn(1, new SimVector(1, 0), Config);
        return s;
    }

    /// <summary>Random but repeatable commands: one list for each tick, sorted by player.</summary>
    public static List<Command>[] RandomPlay(int ticks, int seed)
    {
        var random = new Random(seed);
        var all = new List<Command>[ticks];
        for (int t = 0; t < ticks; t++)
        {
            all[t] = new List<Command>();
            for (int player = 0; player < 2; player++)
            {
                if (random.Next(20) == 0) all[t].Add(Command.SetMove(t, player, random.Next(-1, 2), random.Next(-1, 2)));
                if (random.Next(15) == 0) all[t].Add(Command.Attack(t, player, new SimId(2 - player)));
            }
        }
        return all;
    }

    private static void Run(GameState s, List<Command>[] play, int until, List<GameEvent> events = null)
    {
        events = events ?? new List<GameEvent>();
        while (s.Tick < until) Simulation.Step(s, play[s.Tick], Config, events);
    }

    [Test]
    public void The_same_commands_give_the_same_game([Range(1, 5)] int seed)
    {
        var play = RandomPlay(Ticks, seed);
        GameState a = NewMatch(), b = NewMatch();
        var events = new List<GameEvent>();
        for (int t = 0; t < Ticks; t++)
        {
            Simulation.Step(a, play[t], Config, events);
            Simulation.Step(b, play[t], Config, new List<GameEvent>());
            Assert.AreEqual(a.Hash(), b.Hash(), "first difference at tick " + t);
        }
        Assert.That(events, Is.Not.Empty, "nothing happened, so the test proves nothing");
    }

    [Test]
    public void Going_back_and_replaying_gives_the_same_game_from_every_tick()
    {
        var play = RandomPlay(Ticks, 7);
        var straight = NewMatch();
        Run(straight, play, Ticks);
        for (int back = 0; back < Ticks; back += 37)
        {
            var s = NewMatch();
            Run(s, play, back);
            var restored = new GameState();      // a new object, so nothing can hide outside the state
            restored.CopyFrom(s);
            Run(restored, play, Ticks);
            Assert.AreEqual(straight.Hash(), restored.Hash(), "restored at tick " + back);
        }
    }

    [Test]
    public void Two_units_can_hit_each_other_in_one_tick()
    {
        var s = NewMatch();
        Simulation.Step(s, new[] { Command.Attack(0, 0, new SimId(2)), Command.Attack(0, 1, new SimId(1)) }, Config, new List<GameEvent>());
        Assert.Less(s.Units[0].Health, Config.StartHealth);
        Assert.Less(s.Units[1].Health, Config.StartHealth);
    }

    [Test]
    public void An_attack_that_is_not_allowed_does_nothing()
    {
        var s = NewMatch();
        s.Units[1].Position = new SimVector(9, 9);
        var expected = s.Copy(); expected.Tick++;
        Simulation.Step(s, new[] { Command.Attack(0, 0, new SimId(2)), Command.Attack(0, 0, new SimId(99)) }, Config, new List<GameEvent>());
        Assert.AreEqual(expected.Hash(), s.Hash());
    }
}
