using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using BepInEx;
using BepInEx.Logging;
using BepInEx.Unity.IL2CPP;
using HarmonyLib;
using OverTheHillPlus.Api;
using OverTheHillPlus.Cars;
using OverTheHillPlus.Core.Manager;

namespace ChevyColoradoTrailBoss;

/// <summary>
/// Standalone BepInEx 6 IL2CPP plugin registering the 2026 Chevrolet Colorado Trail Boss
/// as an independent vehicle in Over the Hill via Salochi Core / OverTheHillPlus.
/// </summary>
[BepInPlugin(Guid, Name, Version)]
[BepInDependency(OverTheHillPlus.Core.CorePlugin.Guid, ">=1.1.0")]
public sealed class ColoradoPlugin : BasePlugin
{
    public const string Guid = "com.coloradotrailboss.oth.colorado26";
    public const string Name = "2026 Chevy Colorado Trail Boss";
    public const string Version = "1.0.0";

    internal static ManualLogSource Logger;
    private static CarDefinition _definition;

    public override void Load()
    {
        Logger = Log;
        _definition = ColoradoDefinition.Create();

        if (!Mods.Register(new ModInfo
        {
            Id = ColoradoDefinition.Id,
            Side = ModSide.Server,
            Name = Name,
            Description = _definition.Description,
            Version = Version,
            DrawSimple = () => Cars.DrawCarRows(_definition),
        }))
        {
            Logger.LogError($"{Name} could not register with OverTheHillPlus ModManager.");
            return;
        }

        if (!Mods.IsEnabled(ColoradoDefinition.Id))
        {
            Logger.LogInfo($"{Name} is switched off on the MODS page.");
            return;
        }

        try
        {
            NetPrefabPlanBridge.EnsureRegistered(Logger);
            string error = Cars.AddCar(_definition, typeof(ColoradoPlugin).Assembly, Logger);
            if (error != null)
            {
                Logger.LogError($"{Name} could not start: {error}");
                return;
            }

            ColoradoTireUpgrades.Initialize(Logger);
            Logger.LogInfo($"{Name} {Version} registered as standalone vehicle (CarName={ColoradoDefinition.CarName}, ItemId=0x{ColoradoDefinition.ItemId:X8}).");
        }
        catch (Exception ex)
        {
            Mods.MarkFailed(ColoradoDefinition.Id, ex.Message);
            Logger.LogError($"{Name} failed to load: {ex}");
        }
    }
}

/// <summary>
/// Applies the embedded 33" All-Terrain (tyre_ot33) and 35" Mud-Terrain (tyre_ot35) beadlock
/// wheel sets live when purchased/mounted in the Garage, using defensive reflection against
/// OTH.Core's RuntimeCar so the mod has zero fragile compile-time IL2CPP interop coupling.
/// </summary>
internal static class ColoradoTireUpgrades
{
    private static ManualLogSource _log;
    private static int _tickCounter;
    private static readonly Dictionary<IntPtr, int> ShownSet = new();
    private static bool _reflectionReady;
    private static bool _reflectionFailed;

    private static PropertyInfo _moddedCarsAllProp;
    private static FieldInfo _carDefField;
    private static PropertyInfo _carExtrasProp;
    private static PropertyInfo _carBodyProp;
    private static MethodInfo _extrasIsMountedMethod;
    private static MethodInfo _bodySetWheelSetMethod;
    private static MethodInfo _modelsOfMethod;
    private static MethodInfo _liveCarMethod;
    private static PropertyInfo _unityPointerProp;

    public static void Initialize(ManualLogSource log)
    {
        _log = log;
        try
        {
            Hooks.OnTick(ColoradoDefinition.Id, OnTick);
        }
        catch (Exception ex)
        {
            _log?.LogWarning($"[Colorado] Tire upgrade watcher disabled: {ex.Message}");
        }
    }

    private static void OnTick()
    {
        // Poll roughly 4 times/sec (every 15 frames at 60 fps) — zero hitching
        if (++_tickCounter < 15 || _reflectionFailed) return;
        _tickCounter = 0;

        try
        {
            if (!_reflectionReady && !BindReflection()) return;

            object runtimeCar = FindRuntimeCar();
            if (runtimeCar == null) return;

            object extras = _carExtrasProp?.GetValue(runtimeCar);
            object body = _carBodyProp?.GetValue(runtimeCar);
            object def = _carDefField?.GetValue(runtimeCar);
            if (extras == null || body == null || def == null) return;

            var roots = new List<object>();
            if (_modelsOfMethod?.Invoke(null, new object[] { ColoradoDefinition.Id }) is IEnumerable models)
                foreach (var m in models) if (m != null) roots.Add(m);

            var live = _liveCarMethod?.Invoke(null, new[] { def });
            if (live != null) roots.Add(live);

            foreach (var root in roots)
            {
                if (_unityPointerProp?.GetValue(root) is not IntPtr ptr || ptr == IntPtr.Zero) continue;
                int want = 0;
                if (IsMounted(extras, root, ColoradoDefinition.Tyres35)) want = 2;
                else if (IsMounted(extras, root, ColoradoDefinition.Tyres33)) want = 1;

                if (ShownSet.TryGetValue(ptr, out int cur) && cur == want) continue;
                string wheelPart = want == 0 ? null : "wheel_ot";
                string tyrePart = want == 2 ? "tyre_ot35" : want == 1 ? "tyre_ot33" : null;
                var why = _bodySetWheelSetMethod?.Invoke(body, new object[] { root, wheelPart, tyrePart }) as string;
                if (why == null)
                {
                    ShownSet[ptr] = want;
                    _log?.LogInfo($"[Colorado] Applied wheel set: {(tyrePart ?? "Stock 18\" Trail Boss / 32\" MT")}");
                }
            }
        }
        catch (Exception ex)
        {
            _reflectionFailed = true;
            _log?.LogWarning($"[Colorado] Tire upgrade watcher stopped safely: {ex.Message}");
        }
    }

    private static bool IsMounted(object extras, object root, string upgradeId) =>
        _extrasIsMountedMethod?.Invoke(extras, new[] { root, upgradeId }) is bool b && b;

    private static object FindRuntimeCar()
    {
        if (_moddedCarsAllProp?.GetValue(null) is not IEnumerable all) return null;
        foreach (var car in all)
        {
            if (car == null) continue;
            var def = _carDefField?.GetValue(car) as CarDefinition;
            if (def?.Id == ColoradoDefinition.Id) return car;
        }
        return null;
    }

    private static bool BindReflection()
    {
        var coreAsm = typeof(OverTheHillPlus.Core.CorePlugin).Assembly;
        var moddedCars = coreAsm.GetType("OverTheHillPlus.Cars.ModdedCars");
        var runtimeCar = coreAsm.GetType("OverTheHillPlus.Cars.RuntimeCar");
        var carObjects = coreAsm.GetType("OverTheHillPlus.Cars.CarObjects");
        var carExtras = coreAsm.GetType("OverTheHillPlus.Cars.CarExtraParts");
        var carBody = coreAsm.GetType("OverTheHillPlus.Cars.CarBody");

        if (moddedCars == null || runtimeCar == null || carObjects == null || carExtras == null || carBody == null)
        {
            _reflectionFailed = true;
            return false;
        }

        _moddedCarsAllProp = AccessTools.Property(moddedCars, "All");
        _carDefField = AccessTools.Field(runtimeCar, "Def");
        _carExtrasProp = AccessTools.Property(runtimeCar, "Extras");
        _carBodyProp = AccessTools.Property(runtimeCar, "Body");
        _modelsOfMethod = AccessTools.Method(carObjects, "ModelsOf", new[] { typeof(string) });
        _liveCarMethod = AccessTools.Method(carObjects, "LiveCar", new[] { typeof(CarDefinition) });
        _extrasIsMountedMethod = AccessTools.Method(carExtras, "IsMounted");
        _bodySetWheelSetMethod = AccessTools.Method(carBody, "SetWheelSet");

        var goType = _liveCarMethod?.ReturnType;
        _unityPointerProp = goType != null ? AccessTools.Property(goType, "Pointer") : null;

        _reflectionReady = _moddedCarsAllProp != null && _carDefField != null && _carBodyProp != null && _bodySetWheelSetMethod != null && _unityPointerProp != null;
        if (!_reflectionReady) _reflectionFailed = true;
        return _reflectionReady;
    }
}
