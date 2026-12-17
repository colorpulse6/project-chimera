# r12 / Chimera Preview 0.2.0 release packet

Source branch: `site/r12-preview-20261217`. Publication is authorized by Nic’s 17 December handoff to release r12 as-is. GitHub marks this release as a prerelease. This is a Development build, not Shipping, and not accepted until Nic has played it.

## Contents and provenance

- `2026-12-17-stone-under-the-road`: four inspected, hash-pinned r12 editor-game frames. Packaged launch evidence is separate. Cover comparison and thumbnail review pass.
- Current veranda and High Pass details, roadmap, home ledger and download page describe r12. Historical dated checkpoints keep their original limits.
- The preview installs as `Chimera Preview.app`, bundle ID `dev.projectchimera.demo.preview`, with its own sandbox save container. Old-demo save compatibility is unverified. Demo 0.1.0 is retained separately.
- `package-preview.py` copies the retained r12 app to external evidence, signs the copy and creates a DMG. It never invokes the engine or game. Original network capabilities are preserved; debugging permission is removed.
- The original app uses an ad-hoc signature. Its executable matches `11194118c4ebf0c9398b0b16adc7f51798c4d082912636e39cde9e3819767c87`; its strict signature passes after packaging. This is separate from the installer’s Developer ID signing and Apple notarization.
- Original r12 packaged smoke starts in Havenwood Courtyard with a private UserDir and saving disabled. The app contains no bundled saved game. The re-signed preview has not had a native runtime launch test; Site must not run the game.

## Installer and publication evidence

The external release evidence directory is:
`/Volumes/Agent Workspace/Chimera/evidence/site/r12-release-20261217/`.

`INSTALLER-RESULT.json` is required before upload. It records final post-staple size and SHA-256, Apple notarization, Gatekeeper acceptance, mounted-app signature and executable checks, and test-volume detachment. Apple accepted submission `f680df72-b169-423c-ae36-bae231f613ef`. The custom external mountpoint was denied; the standard read-only macOS mount succeeded.

`RELEASE-RESULT.json` records the eventual GitHub prerelease, uploaded asset digest/size, exact Pages deployment and live page checks. Preparation or a local commit is not live verification. The record cursor advances in the publication commit.

## Site checks

- Typecheck and build pass. Discovery, internal links, direct records, update lifecycle and changed-page browser checks pass.
- Desktop and phone screenshots inspected. Preview identity, exact checksum, download URL and phone handoff controls pass. Task browsers and preview servers stopped.
- Full `npm test` stops at the existing Aethelburg share-image comparison: 0.0319 against 0.03. Its record, source image, rendering code, comparison function and threshold are unchanged. Only download-edition assertions changed in that test. A diagnostic run skipping exactly that known comparison passes all remaining SEO checks; this is not an official full-suite pass. An attempted isolated baseline build failed dependency resolution, so no complete baseline rerun is claimed.
- Independent review findings were resolved: separate app/save identity, native-launch caveat, original network entitlements retained without debugging, and signing/source checks. No second reviewer approval is claimed.

## Remaining game acceptance

Nic: use a fresh New game, walk the gate both ways, try harbour travel with Rex, climb the widened route and judge the battle view. Final painting match, complete ordinary travel and full-route performance remain open. The far bay retains its straight outer water edge. r13 weather/day-night work is excluded.

Site does not touch Unreal, game/build source, original packages or Nic’s save. Preserve the installer, signed preview copy and external evidence for pending native testing and Nic’s playtest. After verified publication, prepare the shared Portfolio changelog on a local branch without pushing or deploying Portfolio.
