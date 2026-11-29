using System;
using System.Collections.Generic;
using BepInEx.Logging;
using HarmonyLib;

namespace ChevyColoradoTrailBoss;

/// <summary>
/// Registers all 2026 Colorado trim registry keys (<c>colorado_tb26</c>, <c>colorado_z71</c>,
/// <c>colorado_zr2</c>) into Salochi Core's deterministic <c>NetPrefabPlan</c> order at plugin
/// load time if not already listed in a future Core release.
/// Every client running this mod appends the keys in the exact same order, preserving
/// Fusion prefab index determinism, co-op join-hash validation, and safe fallback behavior
/// without requiring users to replace <c>OTH.Core.dll</c>.
/// </summary>
internal static class NetPrefabPlanBridge
{
    private readonly struct Entry
    {
        public readonly string Key;
        public readonly string OwnerId;
        public readonly int OrderSlot;
        public readonly int OwnerSlot;

        public Entry(string key, string ownerId, int orderSlot, int ownerSlot)
        {
            Key = key;
            OwnerId = ownerId;
            OrderSlot = orderSlot;
            OwnerSlot = ownerSlot;
        }
    }

    private static Harmony _harmony;
    private static readonly List<Entry> Entries = new();
    private static bool _installed;

    public static void EnsureRegistered(ManualLogSource log)
    {
        if (_installed) return;
        _installed = true;

        var coreAsm = typeof(OverTheHillPlus.Core.CorePlugin).Assembly;
        var planType = coreAsm.GetType("OverTheHillPlus.Core.Shared.NetPrefabPlan");
        if (planType == null)
        {
            log?.LogWarning("[Colorado] NetPrefabPlan type not found in OTH.Core; skipping prefab-order bridge.");
            return;
        }

        var orderOf = AccessTools.Method(planType, "OrderOf", new[] { typeof(string) });
        var orderArr = AccessTools.Field(planType, "Order")?.GetValue(null) as string[];
        var ownerMods = AccessTools.Field(planType, "OwnerMods")?.GetValue(null) as IReadOnlyList<string>;
        if (orderArr == null || ownerMods == null)
        {
            log?.LogWarning("[Colorado] Could not inspect NetPrefabPlan tables; skipping bridge.");
            return;
        }

        // Append-only fixed registration order: Trail Boss stays at the exact original slot,
        // followed deterministically by Z71 and ZR2.
        var desired = new (string Key, string OwnerId)[]
        {
            (ColoradoDefinition.RegistryKey,    ColoradoDefinition.Id),
            (ColoradoZ71Definition.RegistryKey, ColoradoZ71Definition.Id),
            (ColoradoZR2Definition.RegistryKey, ColoradoZR2Definition.Id),
        };

        int nextOrder = orderArr.Length;
        int nextOwner = ownerMods.Count;

        foreach (var (key, ownerId) in desired)
        {
            if (orderOf != null && orderOf.Invoke(null, new object[] { key }) is int existing && existing >= 0)
            {
                log?.LogInfo($"[Colorado] '{key}' already registered natively in OTH.Core at slot {existing}.");
                continue;
            }

            if (nextOwner >= 31)
            {
                log?.LogWarning($"[Colorado] NetPrefabPlan owner mask bit space is full (31); cannot register '{key}'.");
                break;
            }

            Entries.Add(new Entry(key, ownerId, nextOrder, nextOwner));
            log?.LogInfo($"[Colorado] Registered '{key}' in NetPrefabPlan (order={nextOrder}, ownerBit={nextOwner}).");
            nextOrder++;
            nextOwner++;
        }

        if (Entries.Count == 0) return;

        _harmony = new Harmony("com.colorado.tb26.netprefabplan");
        PatchMethod(planType, "OrderOf", new[] { typeof(string) }, nameof(OrderOfPostfix));
        PatchMethod(planType, "OwnerOf", new[] { typeof(string) }, nameof(OwnerOfPostfix));
        PatchMethod(planType, "OwnerIndex", new[] { typeof(string) }, nameof(OwnerIndexPostfix));
        PatchMethod(planType, "ModsOf", new[] { typeof(int) }, nameof(ModsOfPostfix));
    }

    private static void PatchMethod(Type targetType, string methodName, Type[] argTypes, string postfixName)
    {
        var original = AccessTools.Method(targetType, methodName, argTypes);
        if (original == null) return;
        var postfix = new HarmonyMethod(AccessTools.Method(typeof(NetPrefabPlanBridge), postfixName));
        _harmony.Patch(original, postfix: postfix);
    }

    private static void OrderOfPostfix(string key, ref int __result)
    {
        if (__result >= 0 || string.IsNullOrEmpty(key)) return;
        for (int i = 0; i < Entries.Count; i++)
        {
            if (string.Equals(key, Entries[i].Key, StringComparison.Ordinal))
            {
                __result = Entries[i].OrderSlot;
                return;
            }
        }
    }

    private static void OwnerOfPostfix(string key, ref string __result)
    {
        if (__result != null || string.IsNullOrEmpty(key)) return;
        for (int i = 0; i < Entries.Count; i++)
        {
            if (string.Equals(key, Entries[i].Key, StringComparison.Ordinal))
            {
                __result = Entries[i].OwnerId;
                return;
            }
        }
    }

    private static void OwnerIndexPostfix(string id, ref int __result)
    {
        if (__result >= 0 || string.IsNullOrEmpty(id)) return;
        for (int i = 0; i < Entries.Count; i++)
        {
            if (string.Equals(id, Entries[i].OwnerId, StringComparison.OrdinalIgnoreCase))
            {
                __result = Entries[i].OwnerSlot;
                return;
            }
        }
    }

    private static void ModsOfPostfix(int mask, ref List<string> __result)
    {
        if (__result == null) return;
        for (int i = 0; i < Entries.Count; i++)
        {
            int slot = Entries[i].OwnerSlot;
            if (slot >= 0 && slot < 31 && (mask & (1 << slot)) != 0)
            {
                if (!__result.Contains(Entries[i].OwnerId))
                    __result.Add(Entries[i].OwnerId);
            }
        }
    }
}
