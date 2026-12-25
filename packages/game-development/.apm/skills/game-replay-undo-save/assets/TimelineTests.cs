using System.Collections.Generic;
using Game.Rules;
using NUnit.Framework;

public class TimelineTests
{
    private static Timeline Play(List<Command>[] play, int until)
    {
        var t = new Timeline(new GameConfig(), GameRulesTests.NewMatch(), checkpointEvery: 100);
        for (int i = 0; i < until; i++) t.Advance(play[i], new List<GameEvent>());
        return t;
    }

    [Test]
    public void A_jump_shows_the_same_state_as_live_play()
    {
        var play = GameRulesTests.RandomPlay(750, 3);
        var t = Play(play, 750);
        foreach (int tick in new[] { 749, 0, 100, 99, 101, 432, 750 })
        {
            t.GoTo(tick);
            Assert.AreEqual(Play(play, tick).State.Hash(), t.State.Hash(), "tick " + tick);
        }
    }

    [Test]
    public void After_undo_the_same_commands_give_the_same_result()
    {
        var play = GameRulesTests.RandomPlay(750, 4);
        var t = Play(play, 750);
        ulong end = t.State.Hash();
        t.UndoTo(333);
        Assert.AreEqual(333, t.EndTick);
        Assert.AreEqual(1, t.Branch);
        for (int i = 333; i < 750; i++) t.Advance(play[i], new List<GameEvent>());
        Assert.AreEqual(end, t.State.Hash());
    }

    [Test]
    public void After_undo_other_commands_give_another_game()
    {
        var t = Play(GameRulesTests.RandomPlay(750, 4), 750);
        var other = GameRulesTests.RandomPlay(750, 5);
        t.UndoTo(250);
        for (int i = 250; i < 750; i++) t.Advance(other[i], new List<GameEvent>());
        ulong live = t.State.Hash();
        t.GoTo(0); t.GoTo(750);              // the old checkpoints must be gone
        Assert.AreEqual(live, t.State.Hash());
    }

    [Test]
    public void A_recording_plays_like_a_live_match()
    {
        var play = GameRulesTests.RandomPlay(400, 6);
        var t = Play(play, 400);
        ulong end = t.State.Hash();
        t.GoTo(0);
        IMatch match = new Playback(t);
        var ignored = new[] { Command.SetMove(0, 0, 1, 1) };
        int ticks = 0;
        while (match.CanAdvance) { match.Advance(ignored, new List<GameEvent>()); ticks++; }
        Assert.AreEqual(400, ticks);
        Assert.AreEqual(end, match.State.Hash());
    }
}
