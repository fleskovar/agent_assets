// The one place that links an ID of the rules to a prefab or sound. Everything else is in code or config files.
using System;
using UnityEngine;

namespace Game.Unity
{
    [CreateAssetMenu(menuName = "Game/Asset catalog")]
    public sealed class AssetCatalog : ScriptableObject
    {
        [Serializable]
        public struct Entry
        {
            public string Id;
            public UnityEngine.Object Asset;
        }

        [SerializeField] private Entry[] _entries = Array.Empty<Entry>();

        public T Get<T>(string id) where T : UnityEngine.Object
        {
            foreach (var entry in _entries)
                if (entry.Id == id)
                {
                    // Not "??": it ignores Unity's own null check, and an empty slot would pass.
                    if (entry.Asset is T asset && asset != null) return asset;
                    throw new InvalidOperationException($"Asset '{id}' in {name} is empty or not a {typeof(T).Name}.");
                }
            throw new InvalidOperationException($"No asset with ID '{id}' in {name}.");
        }
    }
}
