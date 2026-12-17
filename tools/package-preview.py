"""Package a retained r12 app without changing it or invoking Unreal.

Usage: python3 tools/package-preview.py <source.app> <new-external-output-dir>
Notarization and publication are separate steps. Output must not exist.
"""
import hashlib
import json
import plistlib
import subprocess
import sys
from pathlib import Path

SOURCE_PIN = '11194118c4ebf0c9398b0b16adc7f51798c4d082912636e39cde9e3819767c87'
IDENTITY = 'Developer ID Application: Nichalas Barnes (Z76WPL23CC)'
DRIVE = Path('/Volumes/Agent Workspace')
BUNDLE_ID = 'dev.projectchimera.demo.preview'
APP_NAME = 'Chimera Preview'


def run(*args):
    subprocess.run(args, check=True)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def check_source(source, out):
    if not DRIVE.is_mount() or not out.is_relative_to(DRIVE / 'Chimera/evidence'):
        raise SystemExit('Mounted external evidence directory required')
    executable = source / 'Contents/MacOS/ChimeraKai'
    if sha(executable) != SOURCE_PIN:
        raise SystemExit('Source executable does not match the r12 receipt')
    run('codesign', '--verify', '--deep', '--strict', str(source))


def finish(source, out):
    """Finish the task-owned copy, already placed in this exact staging path."""
    check_source(source, out)
    app = out / 'dmg-stage' / f'{APP_NAME}.app'
    if not app.is_dir() or app.is_symlink():
        raise SystemExit('Expected task-owned preview copy in dmg-stage')
    executable = source / 'Contents/MacOS/ChimeraKai'
    info = app / 'Contents/Info.plist'
    data = plistlib.loads(info.read_bytes())
    data.update(CFBundleIdentifier=BUNDLE_ID, CFBundleName=APP_NAME,
                CFBundleDisplayName=APP_NAME, CFBundleShortVersionString='0.2.0',
                CFBundleVersion='2', NSHumanReadableCopyright='Copyright © 2026 Nichalas Barnes')
    info.write_bytes(plistlib.dumps(data))
    entitlements = out / 'preview.entitlements'
    entitlements.write_bytes(plistlib.dumps({
        'com.apple.security.app-sandbox': True,
        'com.apple.security.network.client': True,
        'com.apple.security.network.server': True,
    }))
    # Keep r12's network capabilities, remove debugging permission, isolate saves.
    for path in sorted((app / 'Contents').rglob('*'), key=lambda p: len(p.parts), reverse=True):
        if path.is_file() and not path.is_symlink() and path.parent != app / 'Contents/MacOS':
            kind = subprocess.check_output(['file', '-b', str(path)], text=True)
            if 'Mach-O' in kind:
                run('codesign', '--force', '--timestamp', '--options', 'runtime', '--sign', IDENTITY, str(path))
        elif path.is_dir() and not path.is_symlink() and path.suffix in ('.framework', '.app', '.bundle', '.xpc'):
            run('codesign', '--force', '--timestamp', '--options', 'runtime', '--sign', IDENTITY, str(path))
    run('codesign', '--force', '--timestamp', '--options', 'runtime', '--entitlements',
        str(entitlements), '--sign', IDENTITY, str(app))
    run('codesign', '--verify', '--deep', '--strict', str(app))
    signature = subprocess.check_output(['codesign', '-dvv', str(app)], stderr=subprocess.STDOUT, text=True)
    if 'Authority=' + IDENTITY not in signature or 'runtime' not in signature:
        raise SystemExit('Developer ID and hardened runtime required')
    signed_entitlements = plistlib.loads(subprocess.check_output(
        ['codesign', '-d', '--entitlements', ':-', str(app)], stderr=subprocess.DEVNULL))
    if signed_entitlements != plistlib.loads(entitlements.read_bytes()):
        raise SystemExit('Unexpected signed entitlements')
    (out / 'app-signature.txt').write_text(signature)
    stage = out / 'dmg-stage'
    (stage / 'Applications').symlink_to('/Applications')
    (stage / 'Read me first.txt').write_text(
        'Chimera Preview 0.2.0 — r12 Development preview\n\n'
        'Apple silicon Mac, macOS 14 or newer. Work in progress.\n'
        'Built and packaged; not accepted until Nic has played it.\n'
        'This is a Development build, not a Shipping build. Performance is unmeasured across the full route.\n'
        'Drag Chimera Preview to Applications. It is separate from Chimera Demo 0.1.0.\n'
        'The new Developer ID signed app has not had a runtime launch test. The original r12 app passed its recorded launch.\n'
        'Start with New game. Importing or continuing old demo saves is not verified.\n'
        'WASD move; Shift run; E talk/use/travel; M map; F8 development Areas; Esc menu; Cmd+Q quit.\n'
        'Includes the Havenwood–Veranda gate/camp, Harbour travel repairs, High Pass terrain and wider battle view.\n'
        'Known issue: the far bay water has a visible straight outer edge.\n'
        'Uses its own preview save container; it does not share the Demo 0.1.0 container.\n'
        'https://projectchimera.dev/download/\n')
    dmg = out / 'ChimeraDemo-0.2.0-mac-arm64.dmg'
    run('hdiutil', 'create', '-volname', 'Chimera Demo 0.2.0 Preview', '-srcfolder', str(stage),
        '-format', 'UDZO', str(dmg))
    run('codesign', '--force', '--timestamp', '--sign', IDENTITY, str(dmg))
    run('codesign', '--verify', '--strict', str(dmg))
    if sha(executable) != SOURCE_PIN:
        raise SystemExit('Source executable changed during packaging')
    run('codesign', '--verify', '--deep', '--strict', str(source))
    (out / 'package-result.json').write_text(json.dumps({
        'status': 'SIGNED_NOT_NOTARIZED', 'version': '0.2.0', 'build': 'r12 Development',
        'source': str(source), 'app': str(app), 'bundle_id': BUNDLE_ID, 'identity': IDENTITY,
        'source_executable_sha256': SOURCE_PIN, 'source_unchanged': True,
        'signed_executable_sha256': sha(app / 'Contents/MacOS/ChimeraKai'),
        'entitlements_sha256': sha(entitlements),
        'dmg': str(dmg), 'bytes_before_staple': dmg.stat().st_size,
        'sha256_before_staple': sha(dmg), 'runtime_test': 'NOT_RUN_BY_SITE',
        'nic_playtest': 'PENDING', 'published': False,
    }, indent=2) + '\n')


def main():
    source, out = (Path(arg).resolve() for arg in sys.argv[1:])
    check_source(source, out)
    out.mkdir(parents=True, exist_ok=False)
    stage = out / 'dmg-stage'
    stage.mkdir()
    run('ditto', str(source), str(stage / f'{APP_NAME}.app'))
    finish(source, out)


if __name__ == '__main__':
    main()
