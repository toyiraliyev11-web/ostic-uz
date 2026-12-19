// Parses every inline <script> (not JSON blocks) of the given HTML files and reports syntax errors.
// Usage: node tools/check_scripts.js file.html [...]
const fs = require('fs');
let bad = 0;
for (const f of process.argv.slice(2)) {
  const s = fs.readFileSync(f, 'utf8');
  const re = /<script(?![^>]*type="application\/(?:ld\+)?json")(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g;
  let m;
  while ((m = re.exec(s))) {
    try { new Function(m[1]); } catch (e) { bad++; console.log(f, 'ERR', e.message); }
  }
}
if (bad) process.exit(1); else console.log('scripts ok');
