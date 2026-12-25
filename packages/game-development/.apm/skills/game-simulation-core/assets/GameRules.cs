// The rules of a small two-player arena game. C# 9, no engine types, so it also compiles in Unity.
// Replace the units and commands with your own. Keep the shape: state + commands -> next state.
using System;
using System.Collections.Generic;

namespace Game.Rules
{
    /// <summary>Not "EntityId": Unity 6 already has a type with that name.</summary>
    public readonly struct SimId : IEquatable<SimId>
    {
        public readonly int Value;
        public SimId(int value) => Value = value;
        public bool IsNone => Value == 0;
        public bool Equals(SimId other) => Value == other.Value;
        public override bool Equals(object obj) => obj is SimId other && Equals(other);
        public override int GetHashCode() => Value;
        public override string ToString() => "#" + Value;
    }

    /// <summary>The only type that holds a position or a direction. A change of number format starts here.</summary>
    public readonly struct SimVector
    {
        public readonly float X, Y;
        public SimVector(float x, float y) { X = x; Y = y; }
        public static SimVector operator +(SimVector a, SimVector b) => new SimVector(a.X + b.X, a.Y + b.Y);
        public static SimVector operator -(SimVector a, SimVector b) => new SimVector(a.X - b.X, a.Y - b.Y);
        public static SimVector operator *(SimVector a, float k) => new SimVector(a.X * k, a.Y * k);
        public float LengthSquared => X * X + Y * Y;
    }

    public enum CommandKind : byte { None, SetMove, Attack }

    /// <summary>What a player wants. Plain data: it can be logged, saved and sent.</summary>
    public readonly struct Command
    {
        public readonly int Tick;
        public readonly int Player;
        public readonly CommandKind Kind;
        public readonly SimId Target;
        public readonly sbyte DirectionX, DirectionY;   // -1, 0 or 1

        private Command(int tick, int player, CommandKind kind, SimId target, sbyte x, sbyte y)
        { Tick = tick; Player = player; Kind = kind; Target = target; DirectionX = x; DirectionY = y; }

        public static Command SetMove(int tick, int player, int x, int y) =>
            new Command(tick, player, CommandKind.SetMove, default, (sbyte)Math.Sign(x), (sbyte)Math.Sign(y));

        public static Command Attack(int tick, int player, SimId target) =>
            new Command(tick, player, CommandKind.Attack, target, 0, 0);
    }

    /// <summary>Balance values. Loaded once, checked, then never changed during a match.</summary>
    public sealed class GameConfig
    {
        public string Version = "dev";
        public int StartHealth = 100;
        public int DamageMin = 8, DamageMax = 12;
        public int AttackCooldownTicks = 30;
        public int BurnTicks = 90, BurnEveryTicks = 30, BurnDamage = 2;
        public float SpeedPerTick = 0.1f, AttackRange = 2f, ArenaHalfSize = 10f;
    }

    public enum UnitMode : byte { None, Active, Dead }

    /// <summary>All data of one unit. Values only: no references, timers or delegates.</summary>
    public struct Unit
    {
        public SimId Id;
        public int Owner;
        public UnitMode Mode;
        public SimVector Position, Direction;
        public int Health;
        public int CanAttackAtTick, BurnEndsAtTick, NextBurnTick;
    }

    /// <summary>The whole match. If a value affects the outcome and changes during play, it is here.</summary>
    public sealed class GameState
    {
        public int Tick;             // the next tick to run
        public uint Random = 1;      // the seed is part of the state, so randomness rolls back too
        public int NextId = 1;
        public int UnitCount;
        public Unit[] Units = new Unit[8];

        public SimId Spawn(int owner, SimVector position, GameConfig config)
        {
            if (UnitCount == Units.Length) Array.Resize(ref Units, Units.Length * 2);
            var id = new SimId(NextId++);
            Units[UnitCount++] = new Unit
            { Id = id, Owner = owner, Mode = UnitMode.Active, Position = position, Health = config.StartHealth };
            return id;
        }

        public int IndexOf(SimId id)
        {
            for (int i = 0; i < UnitCount; i++) if (Units[i].Id.Equals(id)) return i;
            return -1;
        }

        public void CopyFrom(GameState other)
        {
            Tick = other.Tick; Random = other.Random; NextId = other.NextId; UnitCount = other.UnitCount;
            if (Units.Length < other.UnitCount) Units = new Unit[other.Units.Length];
            Array.Copy(other.Units, Units, other.UnitCount);
        }

        public GameState Copy() { var copy = new GameState(); copy.CopyFrom(this); return copy; }

        /// <summary>Two states with the same hash are the same game. Add each new field here and in CopyFrom.</summary>
        public ulong Hash()
        {
            ulong h = 14695981039346656037UL;
            void Add(int v) { unchecked { h = (h ^ (uint)v) * 1099511628211UL; } }
            void AddVector(SimVector v)
            { Add(BitConverter.SingleToInt32Bits(v.X)); Add(BitConverter.SingleToInt32Bits(v.Y)); }

            Add(Tick); Add(unchecked((int)Random)); Add(NextId); Add(UnitCount);
            for (int i = 0; i < UnitCount; i++)
            {
                ref readonly Unit u = ref Units[i];
                Add(u.Id.Value); Add(u.Owner); Add((int)u.Mode); AddVector(u.Position); AddVector(u.Direction);
                Add(u.Health); Add(u.CanAttackAtTick); Add(u.BurnEndsAtTick); Add(u.NextBurnTick);
            }
            return h;
        }
    }

    public enum GameEventKind : byte { Hit, Burned, Died }

    /// <summary>What happened. The display reacts to it. The rules never read it back.</summary>
    public readonly struct GameEvent
    {
        public readonly int Tick;
        public readonly GameEventKind Kind;
        public readonly SimId Source, Target;
        public readonly int Amount;
        public GameEvent(int tick, GameEventKind kind, SimId source, SimId target, int amount)
        { Tick = tick; Kind = kind; Source = source; Target = target; Amount = amount; }
    }

    /// <summary>A running match. The engine side runs local play, recordings and online play through it.</summary>
    public interface IMatch
    {
        GameState State { get; }
        bool CanAdvance { get; }
        void Advance(IReadOnlyList<Command> commands, List<GameEvent> events);
    }

    public static class Simulation
    {
        public const int TicksPerSecond = 60;

        /// <summary>
        /// Runs one tick. Reads only its arguments: no clock, no engine, no global data.
        /// Pass the commands in one agreed order: by player, then in the order in which that player gave them.
        /// </summary>
        public static void Step(GameState state, IReadOnlyList<Command> commands, GameConfig config, List<GameEvent> events)
        {
            // Every attack is decided before any damage is applied, so two units can hit each other in one tick.
            Span<int> damage = stackalloc int[state.UnitCount];
            Span<int> attacker = stackalloc int[state.UnitCount];
            damage.Clear(); attacker.Clear();

            for (int i = 0; i < commands.Count; i++) Apply(state, commands[i], config, damage, attacker);

            for (int i = 0; i < state.UnitCount; i++)
            {
                ref Unit unit = ref state.Units[i];
                if (unit.Mode != UnitMode.Active) continue;

                Move(ref unit, config);

                if (damage[i] > 0)
                {
                    var source = new SimId(attacker[i]);
                    unit.Health -= damage[i];
                    unit.BurnEndsAtTick = state.Tick + config.BurnTicks;
                    unit.NextBurnTick = state.Tick + config.BurnEveryTicks;
                    events.Add(new GameEvent(state.Tick, GameEventKind.Hit, source, unit.Id, damage[i]));
                }
                else if (state.Tick == unit.NextBurnTick && state.Tick <= unit.BurnEndsAtTick && unit.NextBurnTick > 0)
                {
                    unit.Health -= config.BurnDamage;
                    unit.NextBurnTick += config.BurnEveryTicks;
                    events.Add(new GameEvent(state.Tick, GameEventKind.Burned, default, unit.Id, config.BurnDamage));
                }

                if (unit.Health <= 0)
                {
                    unit.Health = 0;
                    unit.Mode = UnitMode.Dead;
                    events.Add(new GameEvent(state.Tick, GameEventKind.Died, default, unit.Id, 0));
                }
            }
            state.Tick++;
        }

        // A command is a request. Check it here, because a command can come from a modified client.
        private static void Apply(GameState state, in Command command, GameConfig config, Span<int> damage, Span<int> attacker)
        {
            for (int i = 0; i < state.UnitCount; i++)
            {
                ref Unit unit = ref state.Units[i];
                if (unit.Owner != command.Player || unit.Mode != UnitMode.Active) continue;

                switch (command.Kind)
                {
                    case CommandKind.SetMove:
                        unit.Direction = new SimVector(command.DirectionX, command.DirectionY);
                        break;
                    case CommandKind.Attack:
                        int t = state.IndexOf(command.Target);
                        if (t < 0 || t == i || state.Units[t].Mode != UnitMode.Active) break;
                        if (state.Tick < unit.CanAttackAtTick) break;
                        if ((state.Units[t].Position - unit.Position).LengthSquared > config.AttackRange * config.AttackRange) break;
                        unit.CanAttackAtTick = state.Tick + config.AttackCooldownTicks;
                        damage[t] += Roll(ref state.Random, config.DamageMin, config.DamageMax);
                        attacker[t] = unit.Id.Value;
                        break;
                }
            }
        }

        private static void Move(ref Unit unit, GameConfig config)
        {
            var next = unit.Position + unit.Direction * config.SpeedPerTick;
            unit.Position = new SimVector(
                Math.Clamp(next.X, -config.ArenaHalfSize, config.ArenaHalfSize),
                Math.Clamp(next.Y, -config.ArenaHalfSize, config.ArenaHalfSize));
        }

        /// <summary>A whole number from min to max, both included. Xorshift: the state must never be 0.</summary>
        public static int Roll(ref uint random, int min, int max)
        {
            random ^= random << 13; random ^= random >> 17; random ^= random << 5;
            return min + (int)(random % (uint)(max - min + 1));
        }
    }
}
