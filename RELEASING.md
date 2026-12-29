# Releasing Chimera (Mac, Apple silicon)

One script packages the local Unreal build and puts the same disk image on all
three download places:

- the GitHub prerelease `demo-v<version>` on `colorpulse6/project-chimera`
- the download page https://projectchimera.dev/download/ (and the home page "Play it" line)
- the itch.io page `nicbarnes/chimera`, channel `mac-arm64`

Script: `tools/release.py` in this repo (`~/Desktop/chimera/site`).

## Where things are

| Thing | Location |
| --- | --- |
| Unreal project | `/Volumes/Agent Workspace/Chimera/Projects/ChimeraKai/ChimeraKai.uproject` (not a git repo) |
| Engine | `/Volumes/Agent Workspace/Chimera/Engine/UE_5.8` (Unreal 5.8.3) |
| Site source | `~/Desktop/chimera/site` (local git, no remote; current published content is branch `site/world-map-v3-20261217`) |
| Public site + releases | `colorpulse6/project-chimera`; local clone `~/Desktop/projects/project-chimera` |
| Release output | `/Volumes/Agent Workspace/Chimera/evidence/releases/demo-v<version>-<yyyymmdd>/` |
| 0.2.0 release evidence | `/Volumes/Agent Workspace/Chimera/evidence/site/r12-release-20261217/` |

## How 0.2.0 was made (17 December)

1. r12 was packaged with RunUAT `BuildCookRun` (Mac, arm64, Development). The same
   command was used for the last local package, r17 on 18 December.
2. `tools/package-preview.py` copied the retained r12 app, renamed it
   `Chimera Preview.app` (bundle id `dev.projectchimera.demo.preview`, version 0.2.0),
   signed it with Developer ID and hardened runtime, and made
   `ChimeraDemo-0.2.0-mac-arm64.dmg`.
3. The dmg was notarized by Apple and stapled.
4. A GitHub prerelease `demo-v0.2.0` was created with the dmg and a `.sha256` file.
5. `src/data/demo.ts` got a new first entry (version, date, file, bytes, sha256).
   The site tree was copied onto public `main` with `git commit-tree`, pushed, and
   GitHub Pages deployed it.

`tools/release.py` follows the same steps, and adds the butler upload to itch.

## Before a release

- Nic approves the version number and the release notes.
- Unreal must be free. The script reads `/tmp/chimera-unreal.lock/owner` directly
  and refuses to package while that file exists. Packaging takes about 70 minutes
  (r17 took 4,216 s) and uses the editor, so it must not overlap a build round.
- About 10 GB free on the external drive.
- The Developer ID Application identity "Nichalas Barnes (Z76WPL23CC)" in the keychain.
- For itch: butler installed, and `BUTLER_API_KEY` set from the vault (an itch API
  key from the `nicbarnes` account). Never paste the key in chat or commit it.

### butler

Installed on 27 December 2026 from the official itch.io download for Apple silicon
(`https://broth.itch.zone/butler/darwin-arm64/LATEST/archive/default`) into
`~/.local/bin/butler`, version 15.32.0. butler was not logged in.

The script looks for `butler` on PATH, then `~/.local/bin/butler`, `~/.butler/bin/butler`,
`~/bin/butler`, and `~/Library/Application Support/itch/butler/butler`.

To reinstall or update:

```sh
mkdir -p ~/.local/bin && cd "$(mktemp -d)"
curl -L -o butler.zip https://broth.itch.zone/butler/darwin-arm64/LATEST/archive/default
unzip -o butler.zip && cp butler ~/.local/bin/butler && chmod +x ~/.local/bin/butler
~/.local/bin/butler -V
```

### Notarization

Notarization is on by default. After the dmg is signed, the script runs:

```sh
xcrun notarytool submit <dmg> --keychain-profile chimera-notary --wait
xcrun stapler staple <dmg>
xcrun stapler validate <dmg>
```

The app inside the dmg is notarized with it, and the ticket is stapled to the dmg.
The size and SHA-256 are recorded after stapling, so they match the uploaded file.

The keychain profile `chimera-notary` exists on this Mac (checked 27 December 2026;
its history includes the accepted 0.2.0 submission). Preflight checks it with
`xcrun notarytool history --keychain-profile chimera-notary` and prints only
"found" or "MISSING". If it is missing, Nic stores it himself:

```sh
xcrun notarytool store-credentials chimera-notary --apple-id <Nic's Apple ID> --team-id Z76WPL23CC
```

That command asks for an app-specific password. Nobody else handles it, and it is
never pasted in chat.

`--skip-notarize` skips notarization for local test builds only. `--publish`
refuses `--skip-notarize`. When publishing a dmg built earlier (`--skip-package`),
the script checks that the dmg has a stapled ticket.

### Signing

0.2.0 was signed with "Developer ID Application: Nichalas Barnes (Z76WPL23CC)",
Team ID Z76WPL23CC, both on `Chimera Preview.app` and on the dmg. The script uses
the same identity.

## Steps

1. Dry run (default). Prints every step and changes nothing:

   ```sh
   python3 tools/release.py --version 0.3.0 --source-build r89 --notes /path/notes.md
   python3 tools/release.py --bump minor --source-build r89      # 0.2.0 -> 0.3.0
   ```

2. Local build only, after Nic approves a packaging run. Packages, signs, makes
   the dmg, and publishes nothing:

   ```sh
   python3 tools/release.py --version 0.3.0 --source-build r89 --build
   ```

   Then launch the packaged app once and check it, and have Nic play it if he wants.

3. Publish, only after Nic explicitly says to publish this version:

   ```sh
   python3 tools/release.py --version 0.3.0 --source-build r89 --notes /path/notes.md \
     --publish --skip-package
   ```

   `--skip-package` reuses the dmg from step 2 in the same dated output folder.
   Without it, `--publish` packages first.

## What --publish does

1. `gh release create demo-v<version>` on `colorpulse6/project-chimera` as a
   prerelease, with the dmg and its `.sha256`. It refuses if the tag already exists.
2. Adds the new first entry to `src/data/demo.ts` (download link, version, date,
   size, SHA-256) and updates the r12 wording on `src/pages/download.astro` and the
   home page ledger in `src/pages/index.astro`. Runs `npm run build`.
3. Publishes the site the way it is published now: checks that public `main` has
   the same tree as the local site HEAD, writes a tree from a temporary index
   (no local commit), makes a commit on top of public `main` with
   `git commit-tree`, pushes it to `main`, waits for the Pages run, and checks the
   live download page for the new file name.
4. `butler push <dmg> nicbarnes/chimera:mac-arm64 --userversion <version>`, using
   `BUTLER_API_KEY` from the environment.
5. Writes `RELEASE-RECEIPT.json` in the output folder.

The script never changes the itch.io page visibility. The page stays a private
draft until Nic changes it himself. butler only uploads a build to the channel.

## Limits

- The download page still lists what is playable in the r12 preview (the
  "playable" list in `download.astro`). Review and rewrite that list by hand for
  the new build before publishing.
- The packaged app is a Development build, like 0.2.0, named "Chimera Preview".
- Later rounds (r18 onward) were checked in the editor, not as packaged apps.
  The first packaged build after r17 needs a launch check.
- `--ignore-lock` exists for the case where Nic confirms the lock holder is idle.
  Do not use it otherwise.
