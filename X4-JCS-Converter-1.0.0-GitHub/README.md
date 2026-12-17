# X4 JCS Converter 1.0.0

**Bring older ship mods back to X4: Foundations 9.x.** Choose ships and equipment from installed mods and create a separate compatibility patch for each mod.

I stayed on X4 7.10 because I didn't want to leave the Normandy SR-2 behind. What started with Sco1234's [Rise of the Ossian Raider](https://www.nexusmods.com/x4foundations/mods/311) grew into a tool for other players who missed their favourite ships.

— walheim93

## Getting started

Use Windows x64 with X4 9.x and the original mods and dependencies installed. No third-party ships are bundled. See [BUILD.md](BUILD.md) to run from source, build a Windows executable or review the original Nexus submission.

1. Close X4 and launch the converter outside the game's extensions directory.
2. Check the detected extensions path. Click a mod name for a preview, then tick its box to include it.
3. Review the ships and shared equipment. **Check selection** tests conversion without installing a patch.
4. Choose **Create and install patch**. Replacing an existing patch uses the current selection.
5. Enable both the original mod and its patch in X4's Extensions menu. Restart X4 after changing the list.

Green indicates an installed patch. Red means no collision files were found in that mod. Required companion mods may still be necessary. The interface supports English, German, French, Spanish, Russian and Simplified Chinese.

## What changes on disk?

Standard conversion reads supported loose files and CAT/DAT archives. It updates supported collision shapes and selected equipment definitions in a separate folder such as `ror_patched`. Close X4 and remove that generated folder to undo the patch. **Save log** writes a file to a location you choose.

After installing the main RoR patch, use **Bug fixes** only for the matching problem.

- **BSGM** creates `ror_bsgm_fix`. It disables collision on the main battery if you cannot move or look around after leaving the seat.
- **RoR VRO 2.33 with VRO 5.02** addresses an endless loading screen. **After checking the replacement, this option permanently deletes the entire original ror_vro folder, including local edits. No backup is retained.** Keep your download. Use `ror_vro_9x` in its place. Balance may differ. If Steam restores the old folder, resolve the duplicate before launching X4. To revert, remove the replacement and reinstall the original bridge.

## Compatibility and reports

Some ships require additional work. For Viper Mk II cockpit interaction problems, try the external camera. Test in a new game first. Prefer official mod updates when available.

When reporting a problem, include the game and mod versions, ship, equipment and steps to reproduce it. Remove personal paths from logs before posting.

Project direction and in-game testing by walheim93. Programming and troubleshooting with OpenAI's ChatGPT. This independent project is unaffiliated with Egosoft or the original mod authors.
