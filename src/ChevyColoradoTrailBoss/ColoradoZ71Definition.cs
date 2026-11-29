using System;
using System.Collections.Generic;
using System.Linq;
using OverTheHillPlus.Cars;

namespace ChevyColoradoTrailBoss;

/// <summary>
/// Standalone vehicle definition for the 2026 Chevrolet Colorado Z71 (Crew Cab, Short Box)
/// registered through Salochi Core / OverTheHillPlus as an independent vehicle alongside
/// the Trail Boss and ZR2 trims.
/// </summary>
public static class ColoradoZ71Definition
{
    public const string Id = "colorado_z71";
    public const string DisplayName = "2026 Chevy Colorado Z71";
    public const string CarName = "ChevyColoradoZ712026";
    public const uint ItemId = 0xB7E2A9C1;
    public const string FusionGuid = "7c3e8b14d2f54a9e81b604e953c2f7a2";
    public const string RegistryKey = Id;
    public const int Protocol = 1;

    /// <summary>Extra garage tire-size upgrade IDs persisted in the save sidecar.</summary>
    public const string Tyres33 = "tyres_33";
    public const string Tyres35 = "tyres_35";

    public static CarDefinition Create() => new()
    {
        Id = Id,
        DisplayName = DisplayName,
        Description = "2026 Chevrolet Colorado Z71 Crew Cab Short Box: 2.7L TurboMax (310 hp / 430 lb-ft), " +
                      "touring/all-terrain stance with flush fender trim, LED fog lamps, 18\" machined alloy wheels on 265/65R18 AT tires, " +
                      "2-speed AutoTrac transfer case, and G80 auto-locking rear diff (7,700 lb max tow).",
        PageNote = "Standalone 2026 Chevy Colorado Z71 on the Burro pickup class skeleton. " +
                   "Supports full pickup upgrades (winches, bull bars, roof racks/tents, light bars, snorkel, bed cargo, and 33\"/35\" tires). " +
                   "Does not overwrite vanilla trucks or break saves.",
        ItemId = ItemId,
        CarName = CarName,
        FusionGuid = FusionGuid,
        RegistryKey = RegistryKey,
        Protocol = Protocol,
        DefaultDonor = "Car_Burro",
        DefaultGarageBase = "Burro",
        AssetName = "colorado_z71",
        GearSet = "close5",
        // Open front, auto-locking G80 rear diff, locked 4WD transfer case
        Diffs = new byte[] { 1, 3, 3 },
        HasBed = true,
        KeepDonorAxles = true,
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
                ItemId = 0xB7E2A9D1,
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
                ItemId = 0xB7E2A9D2,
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
        ItemOffsets = new Dictionary<string, MeshVec3>(StringComparer.Ordinal)
        {
            ["Visual/Front/PlushBear"]             = new(0f,  0f,    -0.055f),
            ["Visual/Front/PlushChipmunk"]         = new(0f,  0f,    -0.045f),
            ["Visual/Front/PlushPuppy"]            = new(0f,  0f,    -0.065f),
            ["Visual/Front/PlushStarPuppy"]        = new(0f,  0f,    -0.065f),
            ["Visual/Front_Bumper/Ropes_Front"]    = new(0f,  0f,    +0.068f),
            ["Visual/Hood/Wreath_Front"]           = new(0f, +0.040f, 0f),
            ["Visual/Hood/BullHorns"]              = new(0f, -0.032f, 0f),
            ["Visual/Bed/Surfboard_Bed"]           = new(0f, +0.025f, 0f),
            ["Visual/Bed/Christmas_Bed"]           = new(0f, +0.030f, 0f),
            ["Visual/Rear/Guitar"]                 = new(0f,  0f,    +0.055f),
            ["Visual/Rear/Pan"]                    = new(0f,  0f,    +0.030f),
            ["Visual/Rear_Bumper/BashBar_01_Rear"] = new(0f,  0f,    +0.035f),
        },
        // Shared 2.7L TurboMax powertrain (310 hp / 430 lb-ft, 8L80) + Z71 touring suspension (+15% stiffness), 4,630 lb curb weight, 7,700 lb tow
        Tuning = new CarTuningProfile
        {
            Mass = 0.89f,
            CentreOfMassDrop = 0.045f,
            Torque = 1.18f,
            Power = 0.96f,
            TopSpeed = 1.48f,
            RevRange = 1.05f,
            GearRatios = 0.62f,
            FinalDrive = 1.00f,
            SuspensionTravel = 1.00f,
            SpringRate = 1.08f,
            DamperRate = 1.04f,
            TyreGrip = 1.06f,
            SteeringLock = 1.00f,
            TowKg = 3493f,
        },
        Paints = new[]
        {
            new PaintPreset("Radiant Red Tintcoat", new CarRgb(156, 20, 26)),
            new PaintPreset("Summit White", new CarRgb(238, 238, 236)),
            new PaintPreset("Black", new CarRgb(22, 23, 26)),
            new PaintPreset("Sterling Gray Metallic", new CarRgb(104, 108, 114)),
            new PaintPreset("Reef Blue Metallic", new CarRgb(26, 72, 134)),
            new PaintPreset("Harvest Bronze Metallic", new CarRgb(124, 96, 68)),
            new PaintPreset("Glacier Blue Metallic", new CarRgb(92, 132, 162)),
            new PaintPreset("Sand Dune Metallic", new CarRgb(166, 152, 124)),
            new PaintPreset("Nitro Yellow Metallic", new CarRgb(214, 184, 34)),
        },
        PaintCustomDefault = "#9C141A",
        Trims = new[]
        {
            new TrimPreset("Z71 Dark Charcoal", new CarRgb(46, 48, 54)),
            new TrimPreset("Gloss Black", new CarRgb(26, 28, 32)),
            TrimPreset.Body(),
        },
        TrimCustomDefault = "#2E3036",
        TrimWhat = "Z71 front fascia trim, flush fender moldings, rear bumper & bed caps",
        TrimHint = "Recolors the Z71 front fascia trim, flush wheel arch moldings, rear corner-step bumper, and bed rail caps.",
        EngineSounds = new[]
        {
            new EngineSound("Cumbre", "Cumbre (Turbo / V6)"),
            new EngineSound("Burro", "Burro (Pickup)"),
            new EngineSound("TrailBurner", "TrailBurner"),
            new EngineSound("Protector", "Protector (Utility 4)"),
        },
        DefaultEngine = 0,
        EngineHint = "Which stock engine sound profile your 2026 Colorado Z71 uses.",
    };
}
