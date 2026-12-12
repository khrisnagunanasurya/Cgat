// stdin: JSON array of strings. stdout: JSON array of {ok, host, unicode, href}
const url = require('url');
const inp = JSON.parse(require('fs').readFileSync(0, 'utf8'));
console.log(JSON.stringify(inp.map(s => { try { const u = new URL(s); return { ok: true, scheme: u.protocol.slice(0, -1), host: u.hostname, unicode: url.domainToUnicode(u.hostname), href: u.href }; } catch (e) { return { ok: false }; } })));
