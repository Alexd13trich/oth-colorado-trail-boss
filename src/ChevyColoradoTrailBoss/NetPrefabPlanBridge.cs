using System;
using System.Collections.Generic;
using BepInEx.Logging;
using HarmonyLib;

namespace ChevyColoradoTrailBoss;

/// <summary>
/// Registers <see cref="ColoradoDefinition.RegistryKey"/> into Salochi Core's deterministic
/// <c>NetPrefabPlan</c> order at plugin load time if not already listed in a future Core release.
/// Every client running this mod appends the key at the exact same slot index, preserving
/// Fusion prefab index determinism, co-op join-hash validation, and safe fallback behavior
/// without requiring users to replace <c>OTH.Core.dll</c>.
/// </summary>
internal static class NetPrefabPlanBridge
{
    private static Harmony _harmony;
    private static int _orderSlot = -1;
    private static int _ownerSlot = -1;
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

        // Check if a newer OTH.Core release already includes our key natively.
        var orderOf = AccessTools.Method(planType, "OrderOf", new[] { typeof(string) });
        if (orderOf != null && orderOf.Invoke(null, new object[] { ColoradoDefinition.RegistryKey }) is int existing && existing >= 0)
        {
            log?.LogInfo($"[Colorado] '{ColoradoDefinition.RegistryKey}' already registered natively in OTH.Core at slot {existing}.");
            return;
        }

        var orderArr = AccessTools.Field(planType, "Order")?.GetValue(null) as string[];
        var ownerMods = AccessTools.Field(planType, "OwnerMods")?.GetValue(null) as IReadOnlyList<string>;
        if (orderArr == null || ownerMods == null)
        {
            log?.LogWarning("[Colorado] Could not inspect NetPrefabPlan tables; skipping bridge.");
            return;
        }

        _orderSlot = orderArr.Length;
        _ownerSlot = ownerMods.Count;
        if (_ownerSlot >= 31)
        {
            log?.LogWarning("[Colorado] NetPrefabPlan owner mask bit space is full (31).");
            return;
        }

        _harmony = new Harmony("com.colorado.tb26.netprefabplan");
        PatchMethod(planType, "OrderOf", new[] { typeof(string) }, nameof(OrderOfPostfix));
        PatchMethod(planType, "OwnerOf", new[] { typeof(string) }, nameof(OwnerOfPostfix));
        PatchMethod(planType, "OwnerIndex", new[] { typeof(string) }, nameof(OwnerIndexPostfix));
        PatchMethod(planType, "ModsOf", new[] { typeof(int) }, nameof(ModsOfPostfix));

        log?.LogInfo($"[Colorado] Registered '{ColoradoDefinition.RegistryKey}' in NetPrefabPlan (order={_orderSlot}, ownerBit={_ownerSlot}).");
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
        if (__result < 0 && string.Equals(key, ColoradoDefinition.RegistryKey, StringComparison.Ordinal))
            __result = _orderSlot;
    }

    private static void OwnerOfPostfix(string key, ref string __result)
    {
        if (__result == null && string.Equals(key, ColoradoDefinition.RegistryKey, StringComparison.Ordinal))
            __result = ColoradoDefinition.Id;
    }

    private static void OwnerIndexPostfix(string id, ref int __result)
    {
        if (__result < 0 && string.Equals(id, ColoradoDefinition.Id, StringComparison.OrdinalIgnoreCase))
            __result = _ownerSlot;
    }

    private static void ModsOfPostfix(int mask, ref List<string> __result)
    {
        if (__result != null && _ownerSlot >= 0 && _ownerSlot < 31 && (mask & (1 << _ownerSlot)) != 0)
        {
            if (!__result.Contains(ColoradoDefinition.Id))
                __result.Add(ColoradoDefinition.Id);
        }
    }
}
