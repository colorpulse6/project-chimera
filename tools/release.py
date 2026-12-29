#!/usr/bin/env python3
"""Chimera one-step release: package the local Mac build and publish it everywhere.

Default is a dry run: every step is printed and nothing is changed.
Local packaging needs --build. Anything outside this Mac (GitHub release,
projectchimera.dev, itch.io) needs --publish as well.

    python3 tools/release.py --bump patch                 # dry run (default)
    python3 tools/release.py --version 0.3.0 --build      # package, sign, notarize locally only
    python3 tools/release.py --version 0.3.0 --publish    # package + publish

The script never changes the itch.io page visibility; butler only uploads a build
to the channel. See RELEASING.md.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import plistlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent          # ~/Desktop/chimera/site
PUBLIC_CLONE = Path.home() / "Desktop/projects/project-chimera"
PUBLIC_REPO = "colorpulse6/project-chimera"
PUBLIC_URL = "https://github.com/colorpulse6/project-chimera.git"
DRIVE = Path("/Volumes/Agent Workspace")
PROJECT = DRIVE / "Chimera/Projects/ChimeraKai/ChimeraKai.uproject"
RUNUAT = DRIVE / "Chimera/Engine/UE_5.8/Engine/Build/BatchFiles/RunUAT.sh"
OUT_ROOT = DRIVE / "Chimera/evidence/releases"
LOCK_OWNER = Path("/tmp/chimera-unreal.lock/owner")
NOTARY_PROFILE = "chimera-notary"
TEAM_ID = "Z76WPL23CC"
NOTARY_SETUP = ("xcrun notarytool store-credentials chimera-notary --apple-id <Nic's Apple ID> "
                "--team-id Z76WPL23CC")
IDENTITY = "Developer ID Application: Nichalas Barnes (Z76WPL23CC)"
APP_NAME = "Chimera Preview"
BUNDLE_ID = "dev.projectchimera.demo.preview"
ITCH_TARGET = "nicbarnes/chimera:mac-arm64"
LIVE_DOWNLOAD = "https://projectchimera.dev/download/"
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")


class Stop(SystemExit):
    pass


def say(msg=""):
    print(msg, flush=True)


def q(args):
    return " ".join(shlex.quote(str(a)) for a in args)


class Runner:
    def __init__(self, dry):
        self.dry = dry
        self.n = 0

    def step(self, title):
        self.n += 1
        say(f"\n[{self.n}] {title}")

    def plan(self, desc):
        say(("    would run: " if self.dry else "    run: ") + desc)

    def run(self, args, cwd=None, env=None, log=None, check=True, capture=False):
        """Run a command, or in dry-run only print it."""
        shown = q(args)
        if env and "BUTLER_API_KEY" in env:
            shown = "BUTLER_API_KEY=<from env> " + shown
        self.plan(shown + (f"   (cwd {cwd})" if cwd else "") + (f"   > {log}" if log else ""))
        if self.dry:
            return None
        if log:
            with open(log, "w") as fh:
                p = subprocess.run([str(a) for a in args], cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT)
            out = None
        else:
            p = subprocess.run([str(a) for a in args], cwd=cwd, env=env, text=True,
                               capture_output=capture)
            out = p.stdout if capture else None
        if check and p.returncode != 0:
            raise Stop(f"FAILED ({p.returncode}): {shown}" + (f"; see {log}" if log else ""))
        return out

    def write(self, path, text, what):
        say(("    would write: " if self.dry else "    write: ") + f"{path}  ({what})")
        if not self.dry:
            Path(path).write_text(text)


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def read_lock():
    """Read the Unreal lock owner file directly. Never call unreal_lock.sh."""
    try:
        return LOCK_OWNER.read_text().strip() or "(empty owner file)"
    except FileNotFoundError:
        return None


def current_version():
    text = (SITE / "src/data/demo.ts").read_text()
    m = re.search(r"version:\s*'(\d+\.\d+\.\d+)'", text)
    if not m:
        raise Stop("Could not read the current version from src/data/demo.ts")
    return m.group(1)


def bump(ver, kind):
    a, b, c = (int(x) for x in ver.split("."))
    if kind == "patch":
        return f"{a}.{b}.{c + 1}"
    if kind == "minor":
        return f"{a}.{b + 1}.0"
    return f"{a + 1}.0.0"


def find_butler():
    for c in (shutil.which("butler"), str(Path.home() / ".local/bin/butler"),
              str(Path.home() / ".butler/bin/butler"), str(Path.home() / "bin/butler"),
              str(Path.home() / "Library/Application Support/itch/butler/butler")):
        if c and Path(c).exists():
            return c
    return None


def notary_profile_ok():
    """True if the chimera-notary keychain profile exists. Prints no secrets."""
    p = subprocess.run(["xcrun", "notarytool", "history", "--keychain-profile", NOTARY_PROFILE],
                       capture_output=True, text=True)
    return p.returncode == 0


def stapled(path):
    return subprocess.run(["xcrun", "stapler", "validate", str(path)],
                          capture_output=True, text=True).returncode == 0


def git(args, cwd, check=True):
    p = subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True)
    if check and p.returncode != 0:
        raise Stop(f"git {' '.join(args)} failed in {cwd}: {p.stderr.strip()}")
    return p.stdout.strip()


# ---------------------------------------------------------------- site edits

def demo_entry(ver, date, build, dmg_name, size, digest, notarized):
    lines = [
        "  release({",
        f"    version: '{ver}',",
        f"    tag: 'demo-v{ver}',",
        f"    date: '{date}',",
        f"    file: '{dmg_name}',",
        f"    bytes: {size},",
        f"    sha256: '{digest}',",
        "    minMacOS: '14',",
        "    configuration: 'Development',",
    ]
    if build:
        lines.append(f"    sourceBuild: '{build}',")
    lines += ["    appName: 'Chimera Preview',", "  }),"]
    return "\n".join(lines) + "\n"


def edit_demo_ts(text, entry, ver):
    if f"version: '{ver}'" in text:
        raise Stop(f"src/data/demo.ts already lists {ver}")
    marker = "export const demos: Demo[] = [\n"
    if marker not in text:
        raise Stop("src/data/demo.ts layout changed; add the new entry by hand")
    return text.replace(marker, marker + entry, 1)


DL_REPLACEMENTS = [
    ("the r12 Development checkpoint for Apple silicon Macs. Havenwood, wider terrain, travel and prototype battles. Nic’s playtest is pending.",
     "the {build} Development checkpoint for Apple silicon Macs. A larger painted world, day and night, weather, rest spots and supplies. Nic’s playtest is pending."),
    ("This is the r12 Development preview, not a Shipping build. Built and packaged; not accepted until Nic has played it.",
     "This is the {build} Development preview, not a Shipping build. Built and packaged; not accepted until Nic has played it."),
    ("This preview has not had Nic’s r12 playtest. The original r12 app passed its recorded launch; the re-signed preview has not had a runtime launch test. The far bay has a visible straight water edge. Final painting match, complete ordinary travel and full-route performance remain open. ",
     "This preview has not had Nic’s playtest yet. Final painting match, complete ordinary travel and full-route performance remain open. "),
]


def edit_download(text, build):
    b = build or "latest"
    for old, new in DL_REPLACEMENTS:
        if old in text:
            text = text.replace(old, new.format(build=b), 1)
    return text


def edit_index(text, ver, old_ver, date, build, notarized=False):
    d = dt.date.fromisoformat(date)
    label = f"{d.day} {d.strftime('%B %Y')}"
    pat = re.compile(r"Chimera Preview " + re.escape(old_ver) + r" for Macs with Apple silicon, [^,<]+, signed and notarized\. This r\d+ Development build adds [^.]*\.")
    new = (f"Chimera Preview {ver} for Macs with Apple silicon, {label}, signed{' and notarized' if notarized else ''}. "
           f"This {build or 'latest'} Development build adds the painted world built since the December preview.")
    text, n = pat.subn(new, text, count=1)
    text = text.replace(f"the public download remains the older r12 preview", f"the public download is preview {ver}")
    text = text.replace(f"Public preview {old_ver} stays at r12.", f"Public preview {ver} is the {build or 'latest'} build.")
    return text


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--version", help="new version, e.g. 0.3.0")
    g.add_argument("--bump", choices=["patch", "minor", "major"], help="bump from the version on the download page")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="print every step, change nothing (default)")
    mode.add_argument("--build", action="store_true", help="package, sign and make the dmg locally; publish nothing")
    mode.add_argument("--publish", action="store_true", help="package locally AND publish: GitHub release, site, itch")
    ap.add_argument("--source-build", default="", help="round label written on the site, e.g. r89")
    ap.add_argument("--notes", help="markdown file with the release notes")
    ap.add_argument("--skip-package", action="store_true", help="reuse the dmg already built in the release folder")
    ap.add_argument("--skip-notarize", action="store_true",
                    help="local test builds only: skip Apple notarization. --publish refuses it.")
    ap.add_argument("--skip-itch", action="store_true", help="do not push to itch.io")
    ap.add_argument("--skip-site", action="store_true", help="do not update or deploy the site")
    ap.add_argument("--date", default=dt.date.today().isoformat(), help="release date YYYY-MM-DD")
    ap.add_argument("--ignore-lock", action="store_true",
                    help="package even while the Unreal lock is held (only if Nic says the holder is idle)")
    a = ap.parse_args()

    dry = not (a.build or a.publish)
    publish = a.publish
    R = Runner(dry)
    old = current_version()
    ver = a.version or bump(old, a.bump)
    if not VERSION_RE.match(ver):
        raise Stop(f"Version must look like 0.3.0, got {ver!r}")
    if tuple(map(int, ver.split("."))) <= tuple(map(int, old.split("."))):
        raise Stop(f"New version {ver} must be higher than the published {old}")
    build = a.source_build.strip()
    tag = f"demo-v{ver}"
    dmg_name = f"ChimeraDemo-{ver}-mac-arm64.dmg"
    out = OUT_ROOT / f"{tag}-{a.date.replace('-', '')}"
    archive = out / "archive"
    stage = out / "dmg-stage"
    app = stage / f"{APP_NAME}.app"
    dmg = out / dmg_name
    butler = find_butler()
    notarize = not a.skip_notarize

    say("Chimera release " + ("DRY RUN (nothing will be changed)" if dry else
                              "PUBLISH (local build + GitHub + site + itch)" if publish else
                              "LOCAL BUILD (nothing leaves this Mac)"))
    say(f"  published version : {old}")
    say(f"  new version       : {ver}   tag {tag}   file {dmg_name}")
    say(f"  source build label: {build or '(none given; pass --source-build rNN)'}")
    say(f"  output folder     : {out}")
    say(f"  site source       : {SITE}")
    say(f"  public site repo  : {PUBLIC_REPO} (clone {PUBLIC_CLONE})")
    say(f"  itch target       : {ITCH_TARGET} (upload only; visibility untouched)")
    say(f"  butler            : {butler or 'NOT INSTALLED (see RELEASING.md)'}")
    say(f"  BUTLER_API_KEY    : {'set' if os.environ.get('BUTLER_API_KEY') else 'not set'}")
    say(f"  notarization      : {'yes, profile ' + NOTARY_PROFILE if notarize else 'SKIPPED (--skip-notarize, local test only)'}")

    # ---- preflight
    R.step("Preflight checks")
    problems = []
    lock = read_lock()
    if lock:
        say(f"    Unreal lock held: {lock}")
    else:
        say("    Unreal lock: free")
    if not DRIVE.is_mount():
        problems.append("External drive /Volumes/Agent Workspace is not mounted")
    for p in (PROJECT, RUNUAT):
        if not p.exists():
            problems.append(f"missing {p}")
    free_gb = shutil.disk_usage(DRIVE).free / 1e9 if DRIVE.is_mount() else 0
    say(f"    free space on external drive: {free_gb:.1f} GB (packaging needs roughly 10 GB)")
    if free_gb < 10:
        problems.append("less than 10 GB free on the external drive")
    ids = subprocess.run(["security", "find-identity", "-v", "-p", "codesigning"], text=True, capture_output=True).stdout
    say(f"    Developer ID signing identity: {'found' if IDENTITY in ids else 'MISSING'}")
    if IDENTITY not in ids:
        problems.append("Developer ID signing identity missing")
    if not shutil.which("gh"):
        problems.append("gh not installed")
    if out.exists() and not a.skip_package:
        problems.append(f"output folder already exists: {out} (use --skip-package to reuse its dmg)")
    if a.skip_package and not dry and not dmg.exists():
        problems.append(f"--skip-package but {dmg} does not exist")
    if publish and a.skip_notarize:
        problems.append("--skip-notarize is for local test builds only; --publish refuses it")
    if notarize and not a.skip_package:
        ok = notary_profile_ok()
        say(f"    notary profile {NOTARY_PROFILE}: {'found' if ok else 'MISSING'}")
        if not ok:
            problems.append(f"notary profile {NOTARY_PROFILE} is missing. Nic runs this himself: {NOTARY_SETUP} "
                            "(it asks for the app-specific password; never share it)")
    if publish and a.skip_package and notarize and dmg.exists() and not stapled(dmg):
        problems.append(f"{dmg.name} has no stapled notarization ticket; rebuild without --skip-notarize")
    if publish:
        if not a.skip_itch and not butler:
            problems.append("butler is not installed")
        if not a.skip_itch and not os.environ.get("BUTLER_API_KEY"):
            problems.append("BUTLER_API_KEY is not set")
        dirty = git(["status", "--porcelain", "--untracked-files=no"], SITE)
        if dirty and not a.skip_site:
            problems.append("site repo has uncommitted changes to tracked files; publish would carry them")
    if problems:
        for p in problems:
            say(f"    PROBLEM: {p}")
        if not dry:
            raise Stop("Preflight failed.")
        say("    (dry run continues so the full plan is shown)")
    if lock and not a.skip_package and a.ignore_lock:
        say("    --ignore-lock given: packaging despite the lock.")
    elif lock and not a.skip_package:
        say("    Packaging would be refused while the Unreal lock is held.")
        if not dry:
            raise Stop("Refusing to package: /tmp/chimera-unreal.lock/owner exists.")

    # ---- package
    if not a.skip_package:
        R.step("Package the local Mac arm64 Development build (same command as the r17 package)")
        R.run(["mkdir", "-p", archive])
        R.run([RUNUAT, "BuildCookRun", f"-project={PROJECT}", "-target=ChimeraKai", "-platform=Mac",
               "-architecture=arm64", "-clientconfig=Development", "-build", "-cook", "-stage", "-pak",
               "-archive", "-package", "-nodebuginfo", f"-archivedirectory={archive}",
               "-map=/Game/Chimera/Maps/L_Havenwood", "-nop4", "-unattended", "-utf8output",
               "-nocompileeditor", "-ubtargs=-MaxParallelActions=2"], log=out / "uat-package.log")

        R.step(f"Stage a copy as {APP_NAME}.app and set its version")
        R.run(["mkdir", "-p", stage])
        R.run(["ditto", archive / "Mac/ChimeraKai.app", app])
        say(("    would set" if dry else "    set") +
            f" Info.plist: id {BUNDLE_ID}, name {APP_NAME}, short version {ver}, bundle version {ver}")
        if not dry:
            info = app / "Contents/Info.plist"
            data = plistlib.loads(info.read_bytes())
            data.update(CFBundleIdentifier=BUNDLE_ID, CFBundleName=APP_NAME, CFBundleDisplayName=APP_NAME,
                        CFBundleShortVersionString=ver, CFBundleVersion=ver,
                        NSHumanReadableCopyright="Copyright © 2026 Nichalas Barnes")
            info.write_bytes(plistlib.dumps(data))
            (out / "preview.entitlements").write_bytes(plistlib.dumps({
                "com.apple.security.app-sandbox": True,
                "com.apple.security.network.client": True,
                "com.apple.security.network.server": True}))

        R.step("Sign the app copy with Developer ID and hardened runtime (as for 0.2.0)")
        R.plan(f"codesign every Mach-O, framework and bundle inside {app}, then the app with preview.entitlements")
        if not dry:
            sign_app(app, out / "preview.entitlements")

        R.step("Make and sign the disk image")
        say(("    would write" if dry else "    write") + f" {stage}/Read me first.txt and Applications link")
        if not dry:
            (stage / "Applications").symlink_to("/Applications")
            (stage / "Read me first.txt").write_text(
                f"{APP_NAME} {ver}{(' — ' + build) if build else ''} Development preview\n\n"
                "Apple silicon Mac, macOS 14 or newer. Work in progress.\n"
                "Built and packaged; not accepted until Nic has played it.\n"
                "Drag Chimera Preview to Applications.\n"
                "Start with New game.\n"
                "WASD move; Shift run; E talk/use/travel; M map; F8 development Areas; Esc menu; Cmd+Q quit.\n"
                f"{LIVE_DOWNLOAD}\n")
        R.run(["hdiutil", "create", "-volname", f"Chimera Demo {ver} Preview", "-srcfolder", stage,
               "-format", "UDZO", dmg])
        R.run(["codesign", "--force", "--timestamp", "--sign", IDENTITY, dmg])
        R.run(["codesign", "--verify", "--strict", dmg])

    if notarize and not a.skip_package:
        R.step(f"Notarize the dmg with Apple (profile {NOTARY_PROFILE}) and staple the ticket")
        R.run(["xcrun", "notarytool", "submit", dmg, "--keychain-profile", NOTARY_PROFILE, "--wait"],
              log=out / "notary-submit.log")
        R.run(["xcrun", "stapler", "staple", dmg])
        R.run(["xcrun", "stapler", "validate", dmg])
        say("    (the app inside the dmg is notarized with it; the ticket is stapled to the dmg)")
    elif notarize and a.skip_package:
        R.step("Reusing the existing dmg; check its stapled notarization ticket")
        R.run(["xcrun", "stapler", "validate", dmg])

    R.step("Record size and SHA-256 of the final dmg")
    size, digest = 0, "<sha256 of final dmg>"
    if not dry:
        size, digest = dmg.stat().st_size, sha256(dmg)
        (out / f"{dmg_name}.sha256").write_text(f"{digest}  {dmg_name}\n")
        say(f"    {size} bytes  {digest}")
    else:
        R.plan(f"shasum -a 256 {dmg}  > {out}/{dmg_name}.sha256")

    if not publish:
        say("\nPublishing steps (only with --publish):")

    # ---- GitHub release
    R.step(f"Create GitHub prerelease {tag} on {PUBLIC_REPO} with the dmg and its checksum")
    notes = Path(a.notes).read_text() if a.notes else (
        f"# Chimera Preview {ver}{(' · ' + build) if build else ''}\n\n"
        "A Development preview for Macs with Apple silicon. This is not a Shipping build. "
        "Built and packaged; not accepted until Nic has played it.\n")
    notes_path = out / "release-notes.md"
    R.write(notes_path, notes, "release notes")
    gh_cmd = ["gh", "release", "create", tag, dmg, out / f"{dmg_name}.sha256", "--repo", PUBLIC_REPO,
              "--target", "main", "--prerelease", "--title",
              f"Chimera Preview {ver}{(' (' + build + ' Development, Mac)') if build else ' (Development, Mac)'}",
              "--notes-file", notes_path]
    if publish:
        if subprocess.run(["gh", "release", "view", tag, "--repo", PUBLIC_REPO], capture_output=True).returncode == 0:
            raise Stop(f"Release {tag} already exists; refusing to overwrite")
        R.run(gh_cmd)
    else:
        R.plan(q(gh_cmd))

    # ---- site
    if not a.skip_site:
        R.step("Update the projectchimera.dev download page link and version text (local site source)")
        entry = demo_entry(ver, a.date, build, dmg_name, size or "<bytes>", digest, notarize)
        demo_path = SITE / "src/data/demo.ts"
        dl_path = SITE / "src/pages/download.astro"
        ix_path = SITE / "src/pages/index.astro"
        new_demo = edit_demo_ts(demo_path.read_text(), entry, ver)
        new_dl = edit_download(dl_path.read_text(), build)
        new_ix = edit_index(ix_path.read_text(), ver, old, a.date, build, notarize)
        say("    new first entry in src/data/demo.ts (sets the download link, version, size and SHA-256):")
        for line in entry.rstrip().splitlines():
            say("      " + line)
        R.write(demo_path, new_demo, "prepend new release entry")
        R.write(dl_path, new_dl, "version/checkpoint text" + ("" if new_dl != dl_path.read_text() else " (no r12 text found; check by hand)"))
        R.write(ix_path, new_ix, "home ledger 'Play it' text" + ("" if new_ix != ix_path.read_text() else " (unchanged; check by hand)"))
        R.run(["npm", "run", "build"], cwd=SITE, log=out / "site-build.log")

        R.step("Publish the site the way it is published now: copy the site tree onto public main; Pages deploys on push")
        R.plan(f"git -C {PUBLIC_CLONE} fetch origin main")
        R.plan(f"check public main tree == site HEAD tree (refuse if the live site moved)")
        R.plan(f"git -C {SITE} add src/data/demo.ts src/pages/download.astro src/pages/index.astro && git write-tree  (temporary index, no local commit)")
        R.plan(f"git -C {PUBLIC_CLONE} commit-tree <tree> -p origin/main -m 'Site: Chimera Preview {ver} download'")
        R.plan(f"git -C {PUBLIC_CLONE} push origin <commit>:main")
        R.plan(f"gh run list -R {PUBLIC_REPO} --branch main --limit 1   (wait for Pages)")
        R.plan(f"curl -s {LIVE_DOWNLOAD} | grep {dmg_name}")
        if publish:
            publish_site(ver, out)

    # ---- itch
    if not a.skip_itch:
        R.step("Push the dmg to itch.io with butler (upload only; never touches visibility)")
        cmd = [butler or "butler", "push", dmg, ITCH_TARGET, "--userversion", ver]
        env = dict(os.environ)
        if publish:
            if not env.get("BUTLER_API_KEY"):
                raise Stop("BUTLER_API_KEY is not set")
            R.run(cmd, env=env, log=out / "butler-push.log")
        else:
            R.plan("BUTLER_API_KEY=<from env> " + q(cmd))

    R.step("Write the release receipt")
    receipt = {"version": ver, "tag": tag, "dmg": str(dmg), "bytes": size, "sha256": digest,
               "published": bool(publish and not dry), "notarized": bool(notarize),
               "itch_visibility_changed": False}
    R.write(out / "RELEASE-RECEIPT.json", json.dumps(receipt, indent=2) + "\n", "receipt")

    say("\nDry run finished. Nothing was changed." if dry else
        "\nPublish finished. Check the live download page, the GitHub release and the itch draft." if publish else
        "\nLocal build finished. Nothing was published. Re-run with --publish --skip-package after approval.")


def sign_app(app, entitlements):
    def run(*args):
        subprocess.run([str(x) for x in args], check=True)
    for path in sorted((app / "Contents").rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if path.is_file() and not path.is_symlink() and path.parent != app / "Contents/MacOS":
            kind = subprocess.check_output(["file", "-b", str(path)], text=True)
            if "Mach-O" in kind:
                run("codesign", "--force", "--timestamp", "--options", "runtime", "--sign", IDENTITY, path)
        elif path.is_dir() and not path.is_symlink() and path.suffix in (".framework", ".app", ".bundle", ".xpc"):
            run("codesign", "--force", "--timestamp", "--options", "runtime", "--sign", IDENTITY, path)
    run("codesign", "--force", "--timestamp", "--options", "runtime", "--entitlements", entitlements, "--sign", IDENTITY, app)
    run("codesign", "--verify", "--deep", "--strict", app)
    sig = subprocess.check_output(["codesign", "-dvv", str(app)], stderr=subprocess.STDOUT, text=True)
    if "Authority=" + IDENTITY not in sig or "runtime" not in sig:
        raise Stop("Developer ID and hardened runtime required")


def publish_site(ver, out):
    files = ["src/data/demo.ts", "src/pages/download.astro", "src/pages/index.astro"]
    git(["fetch", "-q", "origin", "main"], PUBLIC_CLONE)
    pub_tree = git(["rev-parse", "origin/main^{tree}"], PUBLIC_CLONE)
    head_tree = git(["rev-parse", "HEAD^{tree}"], SITE)
    if pub_tree != head_tree:
        raise Stop("Live site tree differs from the local site HEAD; sync the site source before publishing")
    with tempfile.TemporaryDirectory() as td:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(td) / "index"))
        subprocess.run(["git", "read-tree", "HEAD"], cwd=SITE, env=env, check=True)
        subprocess.run(["git", "add", "--", *files], cwd=SITE, env=env, check=True)
        tree = subprocess.run(["git", "write-tree"], cwd=SITE, env=env, check=True,
                              text=True, capture_output=True).stdout.strip()
    parent = git(["rev-parse", "origin/main"], PUBLIC_CLONE)
    commit = git(["commit-tree", tree, "-p", parent, "-m", f"Site: Chimera Preview {ver} download"], PUBLIC_CLONE)
    git(["push", "-q", "origin", f"{commit}:main"], PUBLIC_CLONE)
    say(f"    pushed site commit {commit[:7]} to {PUBLIC_REPO} main")
    import time
    for _ in range(40):
        time.sleep(15)
        runs = subprocess.run(["gh", "run", "list", "-R", PUBLIC_REPO, "--branch", "main", "--limit", "5",
                               "--json", "headSha,status,conclusion"], text=True, capture_output=True).stdout
        mine = [x for x in json.loads(runs or "[]") if x["headSha"] == commit]
        if mine and mine[0]["status"] == "completed":
            say(f"    Pages run: {mine[0]['conclusion']}")
            break
    page = subprocess.run(["curl", "-s", LIVE_DOWNLOAD], text=True, capture_output=True).stdout
    say(f"    live download page mentions {ver}: {'yes' if f'ChimeraDemo-{ver}-mac-arm64.dmg' in page else 'NOT YET'}")


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        if e.code not in (0, None) and not isinstance(e.code, int):
            print(f"\n{e.code}", file=sys.stderr)
            sys.exit(1)
        raise
