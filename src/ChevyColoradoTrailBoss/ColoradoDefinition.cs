using System;
using System.Collections.Generic;
using System.Linq;
using OverTheHillPlus.Cars;

namespace ChevyColoradoTrailBoss;

/// <summary>
/// Standalone vehicle definition for the 2026 Chevrolet Colorado Trail Boss (Crew Cab, Short Box)
/// registered through Salochi Core / OverTheHillPlus without overwriting any vanilla vehicle.
/// Identity values (Id, ItemId, CarName, FusionGuid, RegistryKey) are permanent for multiplayer
/// network prefab indexing and save-sidecar isolation.
/// </summary>
public static class ColoradoDefinition
{
    public const string Id = "colorado_tb26";
    public const string DisplayName = "2026 Chevy Colorado Trail Boss";
    public const string CarName = "ChevyColoradoTrailBoss2026";
    public const uint ItemId = 0xB7E2A8C1;
    public const string FusionGuid = "9a4f2c61e8b347d9a5c013f782b4d6e1";
    public const string RegistryKey = Id;
    public const int Protocol = 1;

    /// <summary>Extra garage tire-size upgrade IDs persisted in the save sidecar.</summary>
    public const string Tyres33 = "tyres_33";
    public const string Tyres35 = "tyres_35";

    public static CarDefinition Create() => new()
    {
        Id = Id,
        DisplayName = DisplayName,
        Description = "2026 Chevrolet Colorado Trail Boss Crew Cab Short Box: 2.7L TurboMax (310 hp / 430 lb-ft), " +
                      "factory 2-inch suspension lift, wide track, 4WD with 2-speed transfer case and automatic locking rear diff.",
        PageNote = "Standalone 2026 Chevy Colorado Trail Boss on the Burro pickup class skeleton. " +
                   "Supports full pickup upgrades (winches, bull bars, roof racks/tents, light bars, snorkel, bed cargo, and 33\"/35\" tires). " +
                   "Does not overwrite vanilla trucks or break saves.",
        ItemId = ItemId,
        CarName = CarName,
        FusionGuid = FusionGuid,
        RegistryKey = RegistryKey,
        Protocol = Protocol,
        DefaultDonor = "Car_Burro",
        DefaultGarageBase = "Burro",
        AssetName = "colorado_tb26",
        GearSet = "close5",
        // Open front, auto-locking G80 rear diff, locked 4WD transfer case
        Diffs = new byte[] { 1, 3, 3 },
        HasBed = true,
        KeepDonorAxles = true,
        // Donor Burro mudflaps and rear-door spare don't match the Colorado's sculpted arches/tailgate
        HiddenItems = new[]
        {
            "Visual/Fender/Mudflap_FL",
            "Visual/Fender/Mudflap_FR",
            "Visual/Fender/Mudflap_RL",
            "Visual/Fender/Mudflap_RR",
            "Visual/Rear/SpareWheel",
        },
        ExtraUpgrades = new[]
        {
            new ExtraUpgrade
            {
                Id = Tyres33,
                ItemId = 0xB7E2A8D1,
                Name = "33\" All-Terrain Tires",
                Price = 25,
                CopyFrom = "Tire_2",
                Type = 4,
                TypeLabel = "Tire Size",
                Description = "Upgrades to 33x12.5 off-road tires on 18\" beadlock wheels for extra ground clearance and trail grip.",
            },
            new ExtraUpgrade
            {
                Id = Tyres35,
                ItemId = 0xB7E2A8D2,
                Name = "35\" Mud-Terrain Tires",
                Price = 50,
                CopyFrom = "Tire_3",
                Type = 4,
                TypeLabel = "Tire Size",
                Description = "Upgrades to 35x12.5 aggressive mud-terrain tires on 18\" beadlock wheels with verified zero-clipping full-lock clearance.",
            },
        },
        Cosmetics = CarCosmetics.Build(
            CarCosmetics.SlotAnchors.Append(("cosm_Bed", "Visual/Bed")),
            CarCosmetics.ItemAnchors),
        // Per-item fitment offsets (car-root space, Unity metres: X right, Y up, Z forward) for shared Burro
        // accessories whose donor pivot differs from sibling items in the same slot on the Colorado's sculpted
        // nose, sloped hood, short box, and tailgate/bumper contour.
        ItemOffsets = new Dictionary<string, MeshVec3>(StringComparer.Ordinal)
        {
            ["Visual/Front/PlushBear"]            = new(0f,  0f,    -0.055f),
            ["Visual/Front/PlushChipmunk"]        = new(0f,  0f,    -0.045f),
            ["Visual/Front/PlushPuppy"]           = new(0f,  0f,    -0.065f),
            ["Visual/Front/PlushStarPuppy"]       = new(0f,  0f,    -0.065f),
            ["Visual/Front_Bumper/Ropes_Front"]   = new(0f,  0f,    +0.068f),
            ["Visual/Hood/Wreath_Front"]          = new(0f, +0.040f, 0f),
            ["Visual/Hood/BullHorns"]             = new(0f, -0.032f, 0f),
            ["Visual/Bed/Surfboard_Bed"]          = new(0f, +0.025f, 0f),
            ["Visual/Bed/Christmas_Bed"]          = new(0f, +0.030f, 0f),
            ["Visual/Rear/Guitar"]                = new(0f,  0f,    +0.055f),
            ["Visual/Rear/Pan"]                   = new(0f,  0f,    +0.030f),
            ["Visual/Rear_Bumper/BashBar_01_Rear"]= new(0f,  0f,    +0.035f),
        },
        // Tuned for 2026 Colorado Trail Boss: 2.7L TurboMax torque curve, factory 2" lift travel, 7,700 lb tow capacity
        Tuning = new CarTuningProfile
        {
            Mass = 0.88f,
            CentreOfMassDrop = 0.03f,
            Torque = 1.18f,
            Power = 0.96f,
            TopSpeed = 1.48f,
            RevRange = 1.05f,
            GearRatios = 0.62f,
            FinalDrive = 1.00f,
            SuspensionTravel = 1.15f,
            SpringRate = 0.94f,
            DamperRate = 0.90f,
            TyreGrip = 1.08f,
            SteeringLock = 0.98f,
            TowKg = 3490f,
        },
        // Authentic 2026 Chevrolet Colorado Trail Boss factory paint colors (Black default)
        Paints = new[]
        {
            new PaintPreset("Black", new CarRgb(22, 23, 26)),
            new PaintPreset("Summit White", new CarRgb(238, 238, 236)),
            new PaintPreset("Sterling Gray Metallic", new CarRgb(104, 108, 114)),
            new PaintPreset("Radiant Red Tintcoat", new CarRgb(156, 20, 26)),
            new PaintPreset("Reef Blue Metallic", new CarRgb(26, 72, 134)),
            new PaintPreset("Sand Dune Metallic", new CarRgb(166, 152, 124)),
            new PaintPreset("Harvest Bronze Metallic", new CarRgb(124, 96, 68)),
            new PaintPreset("Nitro Yellow Metallic", new CarRgb(214, 184, 34)),
            new PaintPreset("Glacier Blue Metallic", new CarRgb(92, 132, 162)),
        },
        PaintCustomDefault = "#16171A",
        Trims = new[]
        {
            new TrimPreset("Trail Boss Matte Black", new CarRgb(40, 42, 46)),
            new TrimPreset("Dark Charcoal", new CarRgb(62, 65, 70)),
            TrimPreset.Body(),
        },
        TrimCustomDefault = "#282A2E",
        TrimWhat = "Trail Boss matte fascia, fender flares, rear bumper & bed caps",
        TrimHint = "Recolors the Trail Boss front fascia, molded fender flares, rear corner-step bumper, and bed rail caps.",
        EngineSounds = new[]
        {
            new EngineSound("Cumbre", "Cumbre (Turbo / V6)"),
            new EngineSound("Burro", "Burro (Pickup)"),
            new EngineSound("TrailBurner", "TrailBurner"),
            new EngineSound("Protector", "Protector (Utility 4)"),
        },
        DefaultEngine = 0,
        EngineHint = "Which stock engine sound profile your 2026 Colorado Trail Boss uses.",
    };
}
