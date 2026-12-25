using System.Collections.Generic;
using Game.Config;
using NUnit.Framework;

public class ConfigReaderTests
{
    private sealed class Balance { public int Damage = 5; public float Speed = 1; }

    private static IEnumerable<string> Problems(Balance b)
    {
        if (b.Damage <= 0) yield return $"Damage is {b.Damage}, but must be above 0";
        if (b.Speed > 10) yield return $"Speed is {b.Speed}, but must be 10 or less";
    }

    private static Balance Read(string json) => ConfigReader.Read<Balance>("balance.json", json, Problems);

    [Test] public void A_missing_value_keeps_its_default() => Assert.AreEqual(5, Read("{\"Speed\": 2}").Damage);

    [TestCase("{\"Damge\": 3}", "Damge")]
    [TestCase("{\"Damage\": \"lots\"}", "Damage")]
    [TestCase("", "empty")]
    [TestCase("{\"Damage\": 0}", "above 0")]
    public void A_bad_file_is_refused_with_a_useful_message(string json, string expected)
    {
        var e = Assert.Throws<ConfigException>(() => Read(json));
        StringAssert.Contains(expected, e.Message);
        StringAssert.StartsWith("balance.json", e.Message);
    }

    [Test] public void All_bad_values_are_reported_together()
    {
        var e = Assert.Throws<ConfigException>(() => Read("{\"Damage\": -1, \"Speed\": 99}"));
        StringAssert.Contains("Damage", e.Message);
        StringAssert.Contains("Speed", e.Message);
    }

    [Test] public void The_version_changes_with_the_content_but_not_with_line_endings()
    {
        Assert.AreEqual(ConfigReader.Version("a\nb"), ConfigReader.Version("a\r\nb"));
        Assert.AreNotEqual(ConfigReader.Version("a\nb"), ConfigReader.Version("a\nc"));
        Assert.AreNotEqual(ConfigReader.Version("ab", "c"), ConfigReader.Version("a", "bc"));
    }
}
