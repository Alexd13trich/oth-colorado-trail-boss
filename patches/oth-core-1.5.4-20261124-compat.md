# OTH.Core 1.5.4 Compatibility Patch (Over the Hill 2026-11-24 Update)

The 2026-11-24 *over the hill* game update introduced two breaking API changes against Salochi Core (`OTH.Core.dll` 1.5.3):

1. **`Profile.Name` moved to `ProfileSave.Header.Name`** (keeping `Profile.LegacyName` for legacy saves).
   - File: `tools/oth-cars/src/Core/Cars/CarSave.cs`
   - Fix: Added `ProfileName(ProfileSave)` reading `save?.Header?.Name` with fallback to `save?.Profile?.LegacyName`, replacing all `Profile?.Name` lookups in `WriteSidecar`, `AfterProfileLoaded`, and `EnsureLoaded`.

2. **Garage & mod livery hooks changed**:
   - `StateMerchantMenu.InitializeLiveriesModScreen` was removed (mod liveries were merged into `InitializeLiveriesScreen`).
   - `ModLiveryService.TryRegisterMod` and `ModLiveryService.RegisterLocalLiveries` were replaced by `Refresh`, `RefreshMod`, `RemoveMod`, and `RefreshLocalLiveries`.
   - File: `tools/oth-cars/src/Core/Cars/ModdedCars.cs`
   - Fix: Updated Harmony hooks to `ModLiveryService.Refresh`, `RefreshMod`, `RemoveMod`, `RefreshLocalLiveries`, and `StateMerchantMenu.OnModLiveryButtonSelected`.

3. **Version bump**:
   - File: `tools/oth-cars/src/Core/CorePlugin.cs`
   - Bumped `CorePlugin.Version` from `1.5.3` to `1.5.4`.

Verified in-game with `patch report: 55 ok, 0 failed` and all 4 Core unit test suites passing (`CarSidecar`, `GaragePaint`, `GarageStance`, `AccessoryWire`).
