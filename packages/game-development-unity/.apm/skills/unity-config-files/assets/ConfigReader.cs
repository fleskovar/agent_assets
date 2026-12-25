// Reads balance values from JSON and refuses bad ones. Needs the package com.unity.nuget.newtonsoft-json.
using System;
using System.Collections.Generic;
using Newtonsoft.Json;

namespace Game.Config
{
    public sealed class ConfigException : Exception
    {
        public ConfigException(string message, Exception inner = null) : base(message, inner) { }
    }

    public static class ConfigReader
    {
        private static readonly JsonSerializerSettings Strict = new JsonSerializerSettings
        {
            MissingMemberHandling = MissingMemberHandling.Error,      // a typing error in a name is an error
            ObjectCreationHandling = ObjectCreationHandling.Replace,  // a list in the file replaces the default list
        };

        /// <param name="problems">Returns one line for each bad value. An empty result means that the config is good.</param>
        public static T Read<T>(string fileName, string json, Func<T, IEnumerable<string>> problems) where T : class
        {
            T config;
            try { config = JsonConvert.DeserializeObject<T>(json, Strict); }
            catch (JsonException e) { throw new ConfigException($"{fileName}: {e.Message}", e); }
            if (config == null) throw new ConfigException($"{fileName}: the file is empty.");

            var found = new List<string>(problems(config));
            if (found.Count > 0) throw new ConfigException($"{fileName}:\n- " + string.Join("\n- ", found));
            return config;
        }

        /// <summary>A short stamp of the content. Store it in replays, and compare it before an online match.</summary>
        public static string Version(params string[] files)
        {
            ulong h = 14695981039346656037UL;
            foreach (string file in files)
            {
                foreach (char c in file)
                    if (c != '\r') unchecked { h = (h ^ c) * 1099511628211UL; }   // Git can change line endings
                unchecked { h = (h ^ 0xFFFF) * 1099511628211UL; }                 // end of one file
            }
            return h.ToString("x16");
        }
    }
}
