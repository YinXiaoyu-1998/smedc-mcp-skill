// Maintainer only. Supply OpenPGP.js (6.3.3 dist/node/openpgp.mjs) and a scratch
// directory containing SHASUMS256.txt.asc and all six archives from
// https://nodejs.org/dist/v26.15.0/ plus <fingerprint>.asc from
// https://github.com/nodejs/release-keys/tree/main/keys. Review the fingerprint
// separately for each release. Compare stdout to skills/smedc-mcp/scripts/node-runtime.tsv.
import { strict as assert } from 'node:assert';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { lstatSync, mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const version = '26.15.0';
const fingerprint = '5BE8A3F6C8A5C01D106C0AD820B1A390B168D356';
const [modulePath, directory] = process.argv.slice(2);
const pgp = await import(pathToFileURL(modulePath));
process.chdir(directory);
const key = await pgp.readKey({ armoredKey: readFileSync(fingerprint + '.asc', 'utf8') });
assert.equal(key.getFingerprint().toUpperCase(), fingerprint);
const message = await pgp.readCleartextMessage({
  cleartextMessage: readFileSync('SHASUMS256.txt.asc', 'utf8')
});
const { data, signatures } = await pgp.verify({ message, verificationKeys: key, expectSigned: true });
assert.equal(signatures.length, 1);
await signatures[0].verified;

const digest = bytes => createHash('sha256').update(bytes).digest('hex');
// Keep this independent check byte-compatible with launcher-config.mjs treeHash.
function treeHash(dir) {
  const hash = createHash('sha256');
  for (const name of readdirSync(dir).sort()) {
    const path = join(dir, name);
    const stat = lstatSync(path);
    assert(stat.isDirectory() || stat.isFile(), 'Unexpected link or special file in npm');
    const sha = stat.isDirectory() ? treeHash(path) : digest(readFileSync(path));
    hash.update(JSON.stringify([name, stat.isDirectory(), sha]));
  }
  return hash.digest('hex');
}
const lines = [];
for (const platform of ['darwin', 'linux', 'win32']) {
  for (const arch of ['arm64', 'x64']) {
    const win = platform === 'win32';
    const root = `node-v${version}-${win ? 'win' : platform}-${arch}`;
    const file = root + (win ? '.zip' : '.tar.gz');
    const sha = digest(readFileSync(file));
    assert(data.split(/\r?\n/).includes(sha + '  ' + file), 'Unverified ' + file);
    const stage = mkdtempSync(join(tmpdir(), 'smedc-release-'));
    try {
      if (win) execFileSync('unzip', ['-q', file, '-d', stage]);
      else execFileSync('tar', ['-xzf', file, '-C', stage]);
      // The standalone win-x64/node.exe differs from the one in the signed ZIP.
      const nodeSha = digest(readFileSync(join(stage, root, win ? 'node.exe' : 'bin/node')));
      const npmSha = treeHash(join(stage, root, win ? '' : 'lib', 'node_modules/npm'));
      lines.push([version, platform, arch, file, sha, root, nodeSha, npmSha].join('\t'));
    } finally {
      rmSync(stage, { recursive: true, force: true });
    }
  }
}
console.log(lines.join('\n'));
