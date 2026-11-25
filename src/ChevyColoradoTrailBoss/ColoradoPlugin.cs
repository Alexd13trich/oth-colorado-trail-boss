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
[BepInDependency(OverTheHillPlus.Core.CorePlugin.Guid, ">=1.5.4")]
public sealed class ColoradoPlugin : BasePlugin
{
    public const string Guid = "com.coloradotrailboss.oth.colorado26";
    public const string Name = "2026 Chevy Colorado Trail Boss";
    public const string Version = "2.0.0";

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
/// wheel sets live when purchased/mounted in the Garage, updating BOTH the visual meshes AND
/// the physical wheel collider radius/inertia (live car) plus garage/menu display tyre lift
/// (so 33"/35" tires never sink into the ground or garage floor), and syncing remote players'
/// Trail Boss trucks in multiplayer. Uses defensive reflection against OTH.Core so the mod keeps
/// zero fragile compile-time IL2CPP interop coupling.
/// </summary>
internal static class ColoradoTireUpgrades
{
    private const float StockTyreRadius = 0.4061f;
    private const float Tyre33Radius = 0.4191f;
    private const float Tyre35Radius = 0.4445f;
    private static readonly string[] Corners = { "FL", "FR", "RL", "RR" };

    private static ManualLogSource _log;
    private static int _tickCounter;
    private static readonly Dictionary<IntPtr, int> ShownSet = new();
    private static readonly Dictionary<IntPtr, float> BaseInertia = new();
    private static bool _reflectionReady;
    private static bool _reflectionFailed;

    private static PropertyInfo _moddedCarsAllProp;
    private static FieldInfo _carDefField;
    private static PropertyInfo _carExtrasProp;
    private static PropertyInfo _carBodyProp;
    private static PropertyInfo _carLayoutProp;
    private static FieldInfo _layoutTyreRadiusField;
    private static MethodInfo _extrasIsMountedMethod;
    private static MethodInfo _bodySetWheelSetMethod;
    private static MethodInfo _modelsOfMethod;
    private static MethodInfo _liveCarMethod;
    private static MethodInfo _sessionCarsMethod;
    private static MethodInfo _remoteModelsOfMethod;
    private static MethodInfo _setTyreLiftMethod;
    private static PropertyInfo _unityPointerProp;
    private static PropertyInfo _trPointerProp;
    private static PropertyInfo _goTransformProp;
    private static MethodInfo _transformFindMethod;
    private static MethodInfo _getWheelColliderMethod;
    private static PropertyInfo _wcRadiusProp;
    private static PropertyInfo _wcInertiaProp;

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

            float stockR = StockTyreRadius;
            var lay = _carLayoutProp?.GetValue(runtimeCar);
            if (lay != null && _layoutTyreRadiusField?.GetValue(lay) is float lr && lr > 0.2f)
                stockR = lr;

            var roots = new List<object>();
            var seen = new HashSet<IntPtr>();
            void AddRoot(object obj)
            {
                if (obj == null) return;
                if (_unityPointerProp?.GetValue(obj) is not IntPtr p || p == IntPtr.Zero) return;
                if (seen.Add(p)) roots.Add(obj);
            }

            if (_modelsOfMethod?.Invoke(null, new object[] { ColoradoDefinition.Id }) is IEnumerable models)
                foreach (var m in models) AddRoot(m);

            AddRoot(_liveCarMethod?.Invoke(null, new[] { def }));

            if (_sessionCarsMethod?.Invoke(null, new[] { def }) is IEnumerable session)
                foreach (var sc in session) AddRoot(sc);

            if (_remoteModelsOfMethod?.Invoke(null, new object[] { ColoradoDefinition.Id }) is IEnumerable remotes)
                foreach (var rm in remotes) AddRoot(rm);

            foreach (var root in roots)
            {
                if (_unityPointerProp?.GetValue(root) is not IntPtr ptr || ptr == IntPtr.Zero) continue;
                int want = 0;
                if (IsMounted(extras, root, ColoradoDefinition.Tyres35)) want = 2;
                else if (IsMounted(extras, root, ColoradoDefinition.Tyres33)) want = 1;

                float targetR = want == 2 ? Tyre35Radius : want == 1 ? Tyre33Radius : stockR;

                if (!ShownSet.TryGetValue(ptr, out int cur) || cur != want)
                {
                    string wheelPart = want == 0 ? null : "wheel_ot";
                    string tyrePart = want == 2 ? "tyre_ot35" : want == 1 ? "tyre_ot33" : null;
                    var why = _bodySetWheelSetMethod?.Invoke(body, new object[] { root, wheelPart, tyrePart }) as string;
                    if (why == null)
                    {
                        ShownSet[ptr] = want;
                        _log?.LogInfo($"[Colorado] Applied wheel set: {(tyrePart ?? "Stock 18\" Trail Boss / 32\" MT")} (r={targetR:0.000}m)");
                    }
                }

                // Always keep physics wheel collider radius/inertia (live car) or display tyre lift (garage/menu/lobby)
                // synced to the mounted tire radius so 33"/35" tires never clip through the ground or garage floor!
                ApplyRideHeightAndPhysics(root, stockR, targetR);
            }
        }
        catch (Exception ex)
        {
            _reflectionFailed = true;
            _log?.LogWarning($"[Colorado] Tire upgrade watcher stopped safely: {ex.Message}");
        }
    }

    private static void ApplyRideHeightAndPhysics(object root, float stockR, float targetR)
    {
        try
        {
            var rt = _goTransformProp?.GetValue(root);
            if (rt == null || _transformFindMethod == null) return;

            var colliders = _transformFindMethod.Invoke(rt, new object[] { "Axles/WheelColliders" });
            bool updatedLiveCollider = false;

            if (colliders != null && _getWheelColliderMethod != null && _wcRadiusProp != null)
            {
                float k = stockR > 0.1f ? targetR / stockR : 1f;
                for (int i = 0; i < Corners.Length; i++)
                {
                    var wct = _transformFindMethod.Invoke(colliders, new object[] { "Wheel" + Corners[i] });
                    if (wct == null) continue;
                    var wc = _getWheelColliderMethod.Invoke(wct, Array.Empty<object>());
                    if (wc == null) continue;
                    updatedLiveCollider = true;

                    if (_wcRadiusProp.GetValue(wc) is float curR && Math.Abs(curR - targetR) > 0.0005f)
                        _wcRadiusProp.SetValue(wc, targetR);

                    if (_wcInertiaProp != null && _trPointerProp?.GetValue(wct) is IntPtr wptr && wptr != IntPtr.Zero)
                    {
                        if (!BaseInertia.TryGetValue(wptr, out float baseI) && _wcInertiaProp.GetValue(wc) is float curI && curI > 0f)
                        {
                            baseI = curI;
                            BaseInertia[wptr] = baseI;
                        }
                        if (baseI > 0f)
                        {
                            float wantI = baseI * k * k;
                            if (_wcInertiaProp.GetValue(wc) is float nowI && Math.Abs(nowI - wantI) > 0.001f)
                                _wcInertiaProp.SetValue(wc, wantI);
                        }
                    }
                }
            }

            if (!updatedLiveCollider && _setTyreLiftMethod != null)
                _setTyreLiftMethod.Invoke(null, new object[] { root, targetR - stockR });
        }
        catch
        {
            // Defensive: never interrupt tick loop on partial scene transitions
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
        var carDisplays = coreAsm.GetType("OverTheHillPlus.Cars.CarDisplays");
        var carExtras = coreAsm.GetType("OverTheHillPlus.Cars.CarExtraParts");
        var carBody = coreAsm.GetType("OverTheHillPlus.Cars.CarBody");
        var carLayout = coreAsm.GetType("OverTheHillPlus.Cars.CarLayout");

        if (moddedCars == null || runtimeCar == null || carObjects == null || carExtras == null || carBody == null)
        {
            _reflectionFailed = true;
            return false;
        }

        _moddedCarsAllProp = AccessTools.Property(moddedCars, "All");
        _carDefField = AccessTools.Field(runtimeCar, "Def");
        _carExtrasProp = AccessTools.Property(runtimeCar, "Extras");
        _carBodyProp = AccessTools.Property(runtimeCar, "Body");
        _carLayoutProp = AccessTools.Property(runtimeCar, "Layout");
        _layoutTyreRadiusField = carLayout != null ? AccessTools.Field(carLayout, "TyreRadius") : null;
        _modelsOfMethod = AccessTools.Method(carObjects, "ModelsOf", new[] { typeof(string) });
        _liveCarMethod = AccessTools.Method(carObjects, "LiveCar", new[] { typeof(CarDefinition) });
        _sessionCarsMethod = AccessTools.Method(carObjects, "SessionCars", new[] { typeof(CarDefinition) });
        _remoteModelsOfMethod = carDisplays != null ? AccessTools.Method(carDisplays, "RemoteModelsOf", new[] { typeof(string) }) : null;
        _setTyreLiftMethod = carDisplays != null ? AccessTools.Method(carDisplays, "SetTyreLift") : null;
        _extrasIsMountedMethod = AccessTools.Method(carExtras, "IsMounted");
        _bodySetWheelSetMethod = AccessTools.Method(carBody, "SetWheelSet");

        var goType = _liveCarMethod?.ReturnType;
        _unityPointerProp = goType != null ? AccessTools.Property(goType, "Pointer") : null;
        _goTransformProp = goType != null ? AccessTools.Property(goType, "transform") : null;
        var trType = _goTransformProp?.PropertyType;
        _trPointerProp = trType != null ? AccessTools.Property(trType, "Pointer") : null;
        _transformFindMethod = trType != null ? AccessTools.Method(trType, "Find", new[] { typeof(string) }) : null;

        // Resolve VehiclePhysics.VPFunselektor3DRaycastWheelCollider via loaded assemblies (no compile-time ref needed)
        var wcType = AccessTools.TypeByName("VehiclePhysics.VPFunselektor3DRaycastWheelCollider");
        if (wcType != null && trType != null)
        {
            _wcRadiusProp = AccessTools.Property(wcType, "radius");
            _wcInertiaProp = AccessTools.Property(wcType, "inertia");
            foreach (var m in trType.GetMethods(BindingFlags.Public | BindingFlags.Instance))
            {
                if (m.Name == "GetComponent" && m.IsGenericMethodDefinition && m.GetParameters().Length == 0)
                {
                    _getWheelColliderMethod = m.MakeGenericMethod(wcType);
                    break;
                }
            }
        }

        _reflectionReady = _moddedCarsAllProp != null && _carDefField != null && _carBodyProp != null && _bodySetWheelSetMethod != null && _unityPointerProp != null;
        if (!_reflectionReady) _reflectionFailed = true;
        return _reflectionReady;
    }
}
