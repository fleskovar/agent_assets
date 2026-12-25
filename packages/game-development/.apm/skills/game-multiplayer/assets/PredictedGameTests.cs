using System;
using System.Collections.Generic;
using Game.Rules;
using NUnit.Framework;

public class PredictedGameTests
{
    private static readonly GameConfig Config = new GameConfig();

    [TestCase(1), TestCase(6), TestCase(12)]
    public void The_player_sees_the_server_game_after_the_delay(int delay)
    {
        const int ticks = 900, quiet = 60;      // no commands at the end, so that everything can arrive
        var play = GameRulesTests.RandomPlay(ticks, 11);
        for (int t = ticks - quiet; t < ticks; t++) play[t].Clear();

        var server = GameRulesTests.NewMatch();
        var history = new List<GameState> { server.Copy() };
        foreach (var commands in play) { Simulation.Step(server, commands, Config, new List<GameEvent>()); history.Add(server.Copy()); }

        var client = new PredictedGame(Config, GameRulesTests.NewMatch());
        int corrections = 0;
        for (int t = 0; t < ticks; t++)
        {
            client.Advance(play[t].FindAll(c => c.Player == 0), new List<GameEvent>());
            int arrived = t + 1 - 2 * delay;
            if (arrived <= 0) continue;
            ulong before = client.State.Hash();
            client.OnServerState(history[arrived], 0, null);
            if (before != client.State.Hash()) corrections++;
            Assert.AreEqual(t + 1, client.State.Tick);
        }
        Assert.Greater(corrections, 0, "no correction happened, so the test proves nothing");
        Assert.AreEqual(server.Hash(), client.State.Hash());
    }

    [Test]
    public void An_own_move_shows_at_once_and_survives_an_old_server_state()
    {
        var start = GameRulesTests.NewMatch();
        var client = new PredictedGame(Config, start);
        client.Advance(new[] { Command.SetMove(0, 0, 1, 0) }, new List<GameEvent>());
        Assert.Greater(client.State.Units[0].Position.X, start.Units[0].Position.X);
        float moved = client.State.Units[0].Position.X;
        client.OnServerState(start, 0, null);
        Assert.AreEqual(moved, client.State.Units[0].Position.X);
    }

    [Test]
    public void An_undo_on_the_server_drops_the_old_commands()
    {
        var start = GameRulesTests.NewMatch();
        var client = new PredictedGame(Config, start);
        for (int t = 0; t < 10; t++) client.Advance(new[] { Command.SetMove(t, 0, 1, 0) }, new List<GameEvent>());
        client.OnServerState(start, 1, null);
        Assert.AreEqual(start.Hash(), client.State.Hash());
        client.OnServerState(start, 0, null);
        Assert.AreEqual(1, client.Branch);
    }

    [Test]
    public void The_player_stops_when_the_server_is_silent()
    {
        var client = new PredictedGame(Config, GameRulesTests.NewMatch(), maxTicksAhead: 5);
        for (int t = 0; t < 5; t++) client.Advance(new Command[0], new List<GameEvent>());
        Assert.IsFalse(client.CanAdvance);
        Assert.Throws<InvalidOperationException>(() => client.Advance(new Command[0], new List<GameEvent>()));
    }

    [Test]
    public void An_event_shows_once_even_when_its_tick_is_replayed()
    {
        var start = GameRulesTests.NewMatch();
        var client = new PredictedGame(Config, start);
        var shown = new ShownEvents();
        var events = new List<GameEvent>();
        client.Advance(new[] { Command.Attack(0, 0, new SimId(2)) }, events);
        client.OnServerState(start, 0, events);                       // replays the tick and reports the hit again
        Assert.AreEqual(2, events.Count);
        Assert.AreEqual(1, events.FindAll(e => shown.IsNew(e)).Count);
    }
}
