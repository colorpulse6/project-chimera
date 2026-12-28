// The public demo release. One entry per release; the download page shows the first.
// bytes and sha256 are of the stapled dmg as uploaded to the GitHub Release (shasum -a 256).
const repo = 'https://github.com/colorpulse6/project-chimera';

export type Demo = {
  version: string;
  tag: string;
  date: string;
  file: string;
  bytes: number;
  sha256: string;
  minMacOS: string;
  url: string;
  releaseUrl: string;
  configuration?: 'Development';
  sourceBuild?: string;
  appName?: string;
};

const release = (d: Omit<Demo, 'url' | 'releaseUrl'>): Demo => ({
  ...d,
  url: `${repo}/releases/download/${d.tag}/${d.file}`,
  releaseUrl: `${repo}/releases/tag/${d.tag}`,
});

export const demos: Demo[] = [
  release({
    version: '0.3.0',
    tag: 'demo-v0.3.0',
    date: '2026-12-27',
    file: 'ChimeraDemo-0.3.0-mac-arm64.dmg',
    bytes: 1116037082,
    sha256: 'd65eaa75b25d18febf1726626652a87f9fc216855a2e3027d579f4d0822daac5',
    minMacOS: '14',
    configuration: 'Development',
    sourceBuild: 'r90',
    appName: 'Chimera Preview',
  }),
  release({
    version: '0.2.0',
    tag: 'demo-v0.2.0',
    date: '2026-12-17',
    file: 'ChimeraDemo-0.2.0-mac-arm64.dmg',
    bytes: 933738001,
    sha256: '5738f773bcde15362993ca86db0fafa973c461264b1781df2e9762fa89d628ba',
    minMacOS: '14',
    configuration: 'Development',
    sourceBuild: 'r12',
    appName: 'Chimera Preview',
  }),
  release({
    version: '0.1.0',
    tag: 'demo-v0.1.0',
    date: '2026-10-27',
    file: 'ChimeraDemo-0.1.0-mac-arm64.dmg',
    bytes: 427953300,
    sha256: '1a911666306d784dbd0fe06f93555f51033e295228cb5b560a0d19bfbbdb21ed',
    minMacOS: '14',
  }),
];
