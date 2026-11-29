using System;
using System.Collections.Generic;
using System.Linq;
using OverTheHillPlus.Cars;

namespace ChevyColoradoTrailBoss;

/// <summary>
/// Standalone vehicle definition for the 2026 Chevrolet Colorado ZR2 (Crew Cab, Short Box)
/// registered through Salochi Core / OverTheHillPlus as an independent wide-body off-road flagship
/// alongside the Trail Boss and Z71 trims.
/// </summary>
public static class ColoradoZR2Definition
{
    public const string Id = "colorado_zr2";
    public const string DisplayName = "2026 Chevy Colorado ZR2";
    public const string CarName = "ChevyColoradoZR22026";
    public const uint ItemId = 0xB7E2AAC1;
    public const string FusionGuid = "4f8a1d92c6e743b892d518a674e3b9c3";
    public const string RegistryKey = Id;
    public const int Protocol = 1;

    /// <summary>Extra garage tire-size upgrade IDs persisted in the save sidecar.</summary>
    public const string Tyres33 = "tyres_33";
    public const string Tyres35 = "tyres_35";

    public static CarDefinition Create() => new()
    {
        Id = Id,
        DisplayName = DisplayName,
        Description = "2026 Chevrolet Colorado ZR2 Crew Cab Short Box: 2.7L TurboMax (310 hp / 430 lb-ft), " +
                      "3-inch factory lift with Multimatic DSSV spool-valve dampers, front & rear locking e-differentials, " +
                      "high-clearance cut-away bumpers, rock sliders, Flowtie grille, and 17\" beadlock wheels on LT285/70R17 MT tires.",
        PageNote = "Standalone 2026 Chevy Colorado ZR2 wide-body off-road flagship on the Burro pickup class skeleton. " +
                   "Supports full pickup upgrades (winches, bull bars, roof racks/tents, light bars, snorkel, bed cargo, and 33\"/35\" tires). " +
                   "Does not overwrite vanilla trucks or break saves.",
        ItemId = ItemId,
        CarName = CarName,
        FusionGuid = FusionGuid,
        RegistryKey = RegistryKey,
        Protocol = Protocol,
        DefaultDonor = "Car_Burro",
        DefaultGarageBase = "Burro",
        AssetName = "colorado_zr2",
        GearSet = "close5",
        // Driver-selectable front AND rear locking e-differentials + locked 2-speed AutoTrac 4WD transfer case
        Diffs = new byte[] { 3, 3, 3 },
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
                ItemId = 0xB7E2AAD1,
                Name = "33\" All-Terrain Tires",
                Price = 25,
                CopyFrom = "Tire_2",
                Type = 4,
                TypeLabel = "Tire Size",
                Description = "Upgrades to 33x12.5 off-road tires on beadlock wheels for extra trail grip.",
            },
            new ExtraUpgrade
            {
                Id = Tyres35,
                ItemId = 0xB7E2AAD2,
                Name = "35\" Mud-Terrain Tires",
                Price = 50,
                CopyFrom = "Tire_3",
                Type = 4,
                TypeLabel = "Tire Size",
                Description = "Upgrades to 35x12.5 aggressive mud-terrain tires on beadlock wheels with verified zero-clipping full-lock clearance.",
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
            ["Visual/Hood/Wreath_Front"]           = new(0f, +0.048f, 0f),
            ["Visual/Hood/BullHorns"]              = new(0f, -0.024f, 0f),
            ["Visual/Bed/Surfboard_Bed"]           = new(0f, +0.025f, 0f),
            ["Visual/Bed/Christmas_Bed"]           = new(0f, +0.030f, 0f),
            ["Visual/Rear/Guitar"]                 = new(0f,  0f,    +0.055f),
            ["Visual/Rear/Pan"]                    = new(0f,  0f,    +0.030f),
            ["Visual/Rear_Bumper/BashBar_01_Rear"] = new(0f,  0f,    +0.035f),
        },
        // Shared 2.7L TurboMax powertrain (310 hp / 430 lb-ft, 8L80) + ZR2 Multimatic DSSV (+25% travel, softer spring, higher progressive damping), 4,940 lb curb weight, 6,000 lb tow
        Tuning = new CarTuningProfile
        {
            Mass = 0.95f,
            CentreOfMassDrop = 0.02f,
            Torque = 1.18f,
            Power = 0.96f,
            TopSpeed = 1.48f,
            RevRange = 1.05f,
            GearRatios = 0.62f,
            FinalDrive = 1.00f,
            SuspensionTravel = 1.44f,
            SpringRate = 0.84f,
            DamperRate = 1.12f,
            TyreGrip = 1.22f,
            SteeringLock = 0.98f,
            TowKg = 2722f,
        },
        Paints = new[]
        {
            new PaintPreset("Sand Dune Metallic", new CarRgb(166, 152, 124)),
            new PaintPreset("Black", new CarRgb(22, 23, 26)),
            new PaintPreset("Summit White", new CarRgb(238, 238, 236)),
            new PaintPreset("Sterling Gray Metallic", new CarRgb(104, 108, 114)),
            new PaintPreset("Radiant Red Tintcoat", new CarRgb(156, 20, 26)),
            new PaintPreset("Reef Blue Metallic", new CarRgb(26, 72, 134)),
            new PaintPreset("Harvest Bronze Metallic", new CarRgb(124, 96, 68)),
            new PaintPreset("Nitro Yellow Metallic", new CarRgb(214, 184, 34)),
            new PaintPreset("Glacier Blue Metallic", new CarRgb(92, 132, 162)),
        },
        PaintCustomDefault = "#A6987C",
        Trims = new[]
        {
            new TrimPreset("ZR2 Matte Black", new CarRgb(34, 36, 40)),
            new TrimPreset("Dark Charcoal", new CarRgb(58, 60, 66)),
            TrimPreset.Body(),
        },
        TrimCustomDefault = "#222428",
        TrimWhat = "ZR2 high-clearance bumpers, wide fender flares, rock sliders & bed caps",
        TrimHint = "Recolors the ZR2 cut-away front & rear bumpers, wide fender flares, rock sliders, and bed rail caps.",
        EngineSounds = new[]
        {
            new EngineSound("Cumbre", "Cumbre (Turbo / V6)"),
            new EngineSound("Burro", "Burro (Pickup)"),
            new EngineSound("TrailBurner", "TrailBurner"),
            new EngineSound("Protector", "Protector (Utility 4)"),
        },
        DefaultEngine = 0,
        EngineHint = "Which stock engine sound profile your 2026 Colorado ZR2 uses.",
    };
}
