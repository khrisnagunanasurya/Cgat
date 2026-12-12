const fs = require('fs');
const { esc, unesc } = require('./common.js');
const OUT = process.argv[2];
const rows = [];
const add = (trick, input, note = '') => rows.push({ trick, input, note });
const B = 'bca.co.id', E = 'example.com';
const rep = (c, n) => c.repeat(n);

// ---- fullwidth
add('fullwidth-letters', 'https://ｂｃａ.co.id/', 'fullwidth Latin small letters in the label; UTS46 maps to ASCII');
add('fullwidth-letters', 'https://ＢＣＡ.CO.ID/', 'fullwidth capitals');
add('fullwidth-letters', 'ｈｔｔｐｓ://bca.co.id/', 'fullwidth scheme letters are not a scheme');
add('fullwidth-letters', 'https://ｗｗｗ.ｋｌｉｋｂｃａ.ｃｏｍ/', 'whole host fullwidth');
add('fullwidth-letters', 'https://ｂｃａ.ｃｏ.ｉｄ/ｌｏｇｉｎ', 'fullwidth host and path; path letters stay percent-encoded');
add('fullwidth-letters', 'https://dａna.id/', 'one fullwidth letter in a Latin label');
add('fullwidth-digits', 'https://１２７.０.０.１/', 'fullwidth digits as IPv4');
add('fullwidth-digits', 'https://bca２４.co.id/', 'fullwidth digits in a label');
add('fullwidth-digits', 'https://example.com:８０８０/', 'fullwidth digits in port');
add('fullwidth-digits', 'https://１９２.１６８.０.１/', 'fullwidth digits, home-network address');
add('fullwidth-punct', 'https://bca.co.id＠example.com/', 'fullwidth commercial at in authority');
add('fullwidth-punct', 'https://bca.co.id／login', 'fullwidth solidus after host');
add('fullwidth-punct', 'https：//bca.co.id/', 'fullwidth colon in scheme');
add('fullwidth-punct', 'https://bca.co.id：8080/', 'fullwidth colon before port');
add('fullwidth-punct', 'https://bca.co.id/？a=b＃c', 'fullwidth question mark and number sign');
// ---- dot variants
for (const [n, c] of [['U+3002', '。'], ['U+FF0E', '．'], ['U+FF61', '｡']]) {
  add('dot-variant', `https://bca${c}co${c}id/`, `${n} as dot between all labels`);
  add('dot-variant', `https://www${c}klikbca${c}com/`, `${n} between labels, www`);
  add('dot-variant', `https://bca.co.id${c}example.com/`, `${n} joins a brand host to an attacker domain`);
  add('dot-variant', `https://bca.co.id${c}/`, `${n} as trailing dot`);
}
add('dot-variant', 'https://bca\u2024co\u2024id/', 'U+2024 one dot leader');
add('dot-variant', 'https://bca\uFE52co\uFE52id/', 'U+FE52 small full stop');
add('dot-variant', 'https://bca\u2025co.id/', 'U+2025 two dot leader');
add('dot-variant', 'https://bca\u00B7co.id/', 'U+00B7 middle dot');
add('dot-variant', 'https://bca。co.id。', 'mixed ideographic dots, one trailing');
// ---- backslashes
add('backslash', 'https:\\\\bca.co.id\\login', 'backslashes in place of all slashes');
add('backslash', 'https://bca.co.id\\login', 'backslash after host ends authority');
add('backslash', 'https:/\\bca.co.id/', 'mixed slash and backslash after scheme');
add('backslash', 'https:\\/bca.co.id/', 'backslash then slash after scheme');
add('backslash', 'http:\\\\bca.co.id', 'http, backslashes, no path');
add('backslash', 'https://bca.co.id\\@example.com/', 'backslash before @ makes example.com part of the path');
add('backslash', 'https://example.com\\@bca.co.id/', 'backslash before @ ; host is example.com');
add('backslash', 'https://example.com/a\\b\\c', 'backslashes inside a special-scheme path become slashes');
add('backslash', 'https://example.com/?q=a\\b', 'backslash in query stays percent-encoded or literal');
add('backslash', 'ftp:\\\\example.com\\f', 'backslash with ftp, a special scheme');
add('backslash', 'file:\\\\\\C:\\Windows', 'backslashes with file scheme');
add('backslash', 'intent:\\\\scan\\', 'backslashes with non-special scheme stay literal');
// ---- userinfo
add('userinfo-decoy', 'https://bca.co.id@example.com/', 'brand as username, real host example.com');
add('userinfo-decoy', 'https://www.bca.co.id@example.com/login', 'www brand as username');
add('userinfo-decoy', 'https://bca.co.id:secret@example.com/', 'brand as username with password');
add('userinfo-decoy', 'https://bca.co.id:443@example.com/', 'brand with port-looking password');
add('userinfo-decoy', 'https://user:pass@bca.co.id/', 'userinfo on a real brand host');
add('userinfo-decoy', 'https://a@b@example.com/', 'two @, the last one splits');
add('userinfo-decoy', 'https://a:b:c@example.com/', 'colons in userinfo');
add('userinfo-decoy', 'https://@example.com/', 'empty userinfo');
add('userinfo-decoy', 'https://:@example.com/', 'empty username and password');
add('userinfo-decoy', 'https://user@/', 'userinfo and empty host');
add('userinfo-decoy', 'https://bca.co.id%40example.com/', 'percent-encoded @ stays in host and is rejected');
add('userinfo-decoy', 'https://bca.co.id%2540example.com/', 'double-encoded @ in host');
add('userinfo-decoy', 'https://user%40bca.co.id@example.com/', 'encoded @ inside the userinfo');
add('userinfo-decoy', 'https://bca.co.id@example.com:8080/', 'userinfo with port');
add('userinfo-decoy', 'https://１２７.0.0.1@example.com/', 'IP-looking userinfo');
add('userinfo-decoy', 'https://example.com#@bca.co.id/', '@ in fragment is not userinfo');
add('userinfo-decoy', 'https://example.com?@bca.co.id/', '@ in query is not userinfo');
add('userinfo-decoy', 'https://example.com/@bca.co.id', '@ in path is not userinfo');
add('userinfo-decoy', 'https://bca.co.id%2F@example.com/', 'encoded slash in userinfo');
add('userinfo-decoy', 'https://%62ca.co.id@example.com/', 'percent-encoded b in decoy username');
add('userinfo-decoy', 'http://bca.co.id@ｅxample.com/', 'fullwidth letter in real host after @');
add('userinfo-decoy', 'https://bca.co.id@0x7f.1/', 'hex IPv4 real host behind decoy');
add('userinfo-decoy', 'https://bca.co.id@[::1]/', 'IPv6 real host behind decoy');
add('userinfo-decoy', 'ftp://bca.co.id@example.com/', 'userinfo with ftp');
// ---- IPv4 forms
const v4 = [
  ['ipv4-decimal', 'http://2130706433/', '127.0.0.1 as one decimal number'],
  ['ipv4-decimal', 'http://3232235777/', '192.168.1.1 as one decimal number'],
  ['ipv4-decimal', 'http://134744072/', '8.8.8.8 as one decimal number'],
  ['ipv4-decimal', 'http://4294967295/', 'largest 32-bit value'],
  ['ipv4-decimal', 'http://4294967296/', 'one past the 32-bit range'],
  ['ipv4-decimal', 'http://0/', 'zero'],
  ['ipv4-hex', 'http://0x7f000001/', '127.0.0.1 as one hex number'],
  ['ipv4-hex', 'http://0xC0A80101/', '192.168.1.1, uppercase hex'],
  ['ipv4-hex', 'http://0xc0.0xa8.0x01.0x01/', 'dotted hex'],
  ['ipv4-hex', 'http://0x7f.1/', 'hex first part, short form'],
  ['ipv4-hex', 'http://0x.0x.0x.0x/', 'empty hex parts'],
  ['ipv4-hex', 'http://0X08080808/', 'uppercase 0X prefix, 8.8.8.8'],
  ['ipv4-hex', 'http://0xffffffff/', 'maximum hex'],
  ['ipv4-hex', 'http://0x100000000/', 'hex out of range'],
  ['ipv4-hex', 'http://0xG1.0.0.1/', 'invalid hex digit'],
  ['ipv4-octal', 'http://017700000001/', '127.0.0.1 as one octal number'],
  ['ipv4-octal', 'http://0300.0250.0.1/', 'dotted octal, 192.168.0.1'],
  ['ipv4-octal', 'http://0177.0.0.1/', 'octal first part'],
  ['ipv4-octal', 'http://010.010.010.010/', 'octal all parts, 8.8.8.8'],
  ['ipv4-octal', 'http://08.1.1.1/', '08 is not valid octal'],
  ['ipv4-octal', 'http://0128.1.1.1/', 'digit 8 in octal part'],
  ['ipv4-octal', 'http://00000000000000000001/', 'many leading zeros, one number'],
  ['ipv4-short', 'http://127.1/', 'two-part form, 127.0.0.1'],
  ['ipv4-short', 'http://127.0.1/', 'three-part form'],
  ['ipv4-short', 'http://1.2/', 'two-part form 1.0.0.2'],
  ['ipv4-short', 'http://1.2.3/', 'three-part form 1.2.0.3'],
  ['ipv4-short', 'http://192.168.257/', 'three-part form with a 16-bit last part'],
  ['ipv4-short', 'http://10.1/', 'two-part form, 10.0.0.1'],
  ['ipv4-short', 'http://1.2.3.4./', 'trailing dot after IPv4'],
  ['ipv4-short', 'http://1.2.3.4.5/', 'five parts is not IPv4'],
  ['ipv4-short', 'http://1.2.3.256/', 'last part out of range'],
  ['ipv4-short', 'http://256.1.1.1/', 'first part out of range'],
  ['ipv4-short', 'http://1.2.3.4a/', 'last label starts with digit but is not a number'],
  ['ipv4-short', 'http://1..2/', 'empty part in numeric host'],
  ['ipv4-plain', 'http://192.168.1.1/', 'ordinary private IPv4'],
  ['ipv4-plain', 'http://10.0.0.1:8080/admin', 'private IPv4 with port'],
  ['ipv4-plain', 'https://8.8.8.8/', 'public IPv4'],
  ['ipv4-plain', 'http://127.0.0.1:3000/', 'loopback with port'],
  ['ipv4-plain', 'http://169.254.169.254/latest/meta-data/', 'link-local metadata address'],
  ['ipv4-plain', 'http://0.0.0.0/', 'unspecified address'],
  ['ipv4-unicode', 'http://①②⑦.0.0.1/', 'circled digits map to 127'],
  ['ipv4-unicode', 'http://１２７。０。０。１/', 'fullwidth digits with ideographic dots'],
  ['ipv4-unicode', 'http://١٢٧.0.0.1/', 'Arabic-Indic digits are not mapped to ASCII'],
  ['ipv4-unicode', 'http://0x７f.1/', 'fullwidth digit inside hex'],
  ['ipv4-unicode', 'http://127.0.0.1。/', 'ideographic trailing dot after IPv4'],
  ['ipv4-percent', 'http://%31%32%37.0.0.1/', 'percent-encoded digits form IPv4'],
  ['ipv4-percent', 'http://0x7f%2e0.0.1/', 'percent-encoded dot in hex IPv4'],
  ['ipv4-percent', 'http://%30x7f.1/', 'percent-encoded 0 of the hex prefix'],
];
v4.forEach(([t, i, n]) => add(t, i, n));
// ---- IPv6
[
  ['http://[::1]/', 'loopback'],
  ['http://[0:0:0:0:0:0:0:1]/', 'loopback, long form'],
  ['http://[0000:0000:0000:0000:0000:0000:0000:0001]/', 'loopback, zero padded'],
  ['http://[2001:db8::1]:8080/', 'documentation prefix with port'],
  ['http://[2001:DB8::A]/', 'uppercase hex digits'],
  ['http://[2001:0db8:0000:0000:0000:0000:0000:0001]/', 'full form compresses'],
  ['http://[::ffff:192.168.1.1]/', 'IPv4-mapped, dotted tail'],
  ['http://[::ffff:c0a8:101]/', 'IPv4-mapped, hex tail'],
  ['http://[::127.0.0.1]/', 'IPv4-compatible form'],
  ['http://[1:0:0:2:0:0:0:3]/', 'longest zero run compresses'],
  ['http://[::]/', 'unspecified'],
  ['http://[fe80::1]/', 'link-local'],
  ['http://[fe80::1%25eth0]/', 'zone id is rejected'],
  ['http://[::1/', 'missing closing bracket'],
  ['http://::1]/', 'missing opening bracket'],
  ['http://[1:2:3:4:5:6:7:8:9]/', 'nine groups'],
  ['http://[1::2::3]/', 'two compressions'],
  ['http://[12345::1]/', 'group longer than 4 digits'],
  ['http://[::1]foo/', 'junk after bracket'],
  ['http://[::1]:99999/', 'bad port after IPv6'],
  ['http://[v1.x]/', 'IPvFuture is rejected'],
  ['http://[]/', 'empty brackets'],
  ['http://[::ffff:1.2.3.256]/', 'bad IPv4 tail'],
  ['http://[fc00::1]/', 'unique local address'],
  ['https://[2001:db8::1]/login', 'https IPv6 with path'],
  ['http://[::１]/', 'fullwidth digit in IPv6'],
].forEach(([i, n]) => add('ipv6-literal', i, n));
// ---- percent in host
[
  ['https://%62ca.co.id/', 'percent-encoded b decodes to bca.co.id'],
  ['https://bca%2Eco%2Eid/', 'percent-encoded dots'],
  ['https://%EF%BD%82ca.co.id/', 'UTF-8 percent-encoded fullwidth b, mapped after decoding'],
  ['https://b%63a.co.id:443/', 'percent-encoded c, default port'],
  ['https://%42CA.CO.ID/', 'percent-encoded capital B'],
  ['https://bca.co.id%2eexample.com/', 'encoded dot joins brand host to attacker domain'],
  ['https://bca.co.id%00.example.com/', 'encoded NUL in host'],
  ['https://bca.co.id%20.example.com/', 'encoded space in host'],
  ['https://bca.co.id%25.example.com/', 'encoded percent in host'],
  ['https://%zz.example.com/', 'invalid percent escape left as is, then rejected'],
  ['https://bca.co.id%/', 'lone percent at end of host'],
  ['https://bca.co.id%2F.example.com/', 'encoded slash in host'],
  ['https://%C3%9F.de/', 'percent-encoded UTF-8 sharp s'],
  ['https://%E3%80%82.com/', 'percent-encoded ideographic dot as a label'],
  ['https://xn%2D%2Dfa-hia.de/', 'percent-encoded hyphens in an xn-- label'],
  ['https://%58N--fa-hia.de/', 'percent-encoded X of xn--'],
  ['https://%e2%80%8d.com/', 'percent-encoded zero width joiner'],
  ['https://bca.co.id/%2e%2e/%2E/x', 'encoded dots in path are dot segments'],
  ['https://bca.co.id/a%2Fb', 'encoded slash in path stays encoded'],
  ['https://bca.co.id/%zz', 'invalid escape in path'],
].forEach(([i, n]) => add('percent-host', i, n));
// ---- xn-- case and invalid punycode
[
  ['https://XN--FA-HIA.DE/', 'uppercase xn-- label, valid punycode'],
  ['https://Xn--Fa-Hia.de/', 'mixed-case xn-- label'],
  ['https://xN--fa-hia.de/', 'xN-- prefix'],
  ['https://xn--fa-hia.de/', 'lowercase reference for ß'],
  ['https://XN--80AK6AA92E.COM/', 'uppercase xn-- for the well-known Cyrillic apple spoof label'],
  ['https://xn--80ak6aa92e.com/', 'lowercase of the same label'],
  ['https://xn--n3h.com/', 'valid punycode for a snowman'],
  ['https://XN--N3H.com/', 'uppercase of the same'],
  ['https://xn--/', 'bare xn-- label'],
  ['https://xn--.com/', 'empty punycode payload'],
  ['https://xn--a.com/', 'one-character payload'],
  ['https://xn--zzzzzzzzzzzzzzzzzzzz.com/', 'long payload of z characters'],
  ['https://xn--bca-.co.id/', 'trailing hyphen in payload'],
  ['https://xn--bca.co.id/', 'ASCII-only payload that is not punycode of anything'],
  ['https://xn--ls8h.la/', 'valid emoji label'],
  ['https://xn--a-ecp.ru/', 'short payload a-ecp'],
  ['https://xn--ab-.com/', 'invalid trailing delimiter'],
  ['https://xn---a.com/', 'extra hyphens after prefix'],
  ['https://xn--0.com/', 'one-digit payload'],
  ['https://xn--ab--cd.com/', 'double hyphen in payload'],
  ['https://xn--ecker-rus.de/', 'payload ecker-rus'],
  ['https://xn--caf-dma.com/', 'valid punycode for café'],
  ['https://xn--cafe-yvc.com/', 'payload cafe-yvc'],
  ['https://xn--bca-9xa.co.id/', 'plausible-looking payload on a brand label'],
  ['https://www.xn--klikbc-9xa.com/', 'xn-- label in a subdomain'],
].forEach(([i, n]) => add('xn-case-punycode', i, n));
// ---- whitespace and control chars
[
  ['  https://bca.co.id/  ', 'leading and trailing spaces'],
  ['https://bca.co.id/ ', 'trailing space'],
  [' https://bca.co.id/', 'leading space'],
  ['\thttps://bca.co.id/', 'leading tab'],
  ['\nhttps://bca.co.id/\n', 'leading and trailing newline'],
  ['\r\nhttps://bca.co.id/\r\n', 'leading and trailing CRLF'],
  ['\u0000https://bca.co.id/', 'leading NUL'],
  ['https://bca.co.id/\u0000', 'trailing NUL'],
  ['\u0001\u001Fhttps://bca.co.id/', 'leading C0 controls'],
  ['\u000Bhttps://bca.co.id/', 'leading vertical tab'],
  ['\u000Chttps://bca.co.id/', 'leading form feed'],
  ['\u007Fhttps://bca.co.id/', 'leading DEL is not stripped'],
  ['\u0085https://bca.co.id/', 'leading NEL (C1) is not stripped'],
  ['\u00A0https://bca.co.id/', 'leading no-break space'],
  ['https://bca.co.id/\u00A0', 'trailing no-break space'],
  ['\u3000https://bca.co.id/', 'leading ideographic space'],
  ['\u200Bhttps://bca.co.id/', 'leading zero width space'],
  ['\uFEFFhttps://bca.co.id/', 'leading byte order mark'],
  ['\u2028https://bca.co.id/', 'leading line separator'],
  ['https://bca.co.id/\u2029', 'trailing paragraph separator'],
  ['https://bca.co.id/\u0008x', 'C0 control inside the path'],
  ['https://bca.co.id/?a=\u0001', 'C0 control inside the query'],
  ['https://bca.co.id/#\u0001', 'C0 control inside the fragment'],
  ['https://bca\u0000.co.id/', 'NUL inside the host'],
  ['https://bca\u0001.co.id/', 'C0 control inside the host'],
  ['https://bca\u007F.co.id/', 'DEL inside the host'],
  ['https://bca\u0085.co.id/', 'C1 control inside the host'],
  ['https://bca\u00A0.co.id/', 'no-break space inside the host'],
  ['https://bca .co.id/', 'space inside the host'],
  ['https://bca.co.id /x', 'space after the host'],
  ['https://bca.co.id/a b', 'space inside the path'],
  ['https://bca.co.id/?q=a b', 'space inside the query'],
  ['https://bca.co.id/#a b', 'space inside the fragment'],
  ['htt\u0000ps://bca.co.id/', 'NUL inside the scheme'],
].forEach(([i, n]) => add('whitespace-control', i, n));
// ---- tab/newline inside
[
  ['ht\ttps://bca.co.id/', 'tab inside the scheme is removed'],
  ['https:\n//bca.co.id/', 'newline after the colon'],
  ['https:/\t/bca.co.id/', 'tab between slashes'],
  ['https://bca\t.co.id/', 'tab inside the host'],
  ['https://bc\na.co.id/', 'newline inside the host'],
  ['https://bca.co\r.id/', 'carriage return inside the host'],
  ['https://bca.co.id\t/login', 'tab between host and path'],
  ['https://bca.co.id/lo\ngin', 'newline inside the path'],
  ['https://bca.co.id/?q=\ta\nb', 'tab and newline inside the query'],
  ['https://bca.co.id:8\t080/', 'tab inside the port'],
  ['https://bca.co.id@exa\tmple.com/', 'tab inside the real host behind a decoy'],
  ['java\tscript:alert(1)', 'tab turns this into javascript:'],
  ['java\nscript:alert(1)', 'newline turns this into javascript:'],
  ['ja\r\nva\tscript:alert(1)', 'CRLF and tab inside javascript:'],
  ['da\nta:text/html,hi', 'newline inside data:'],
  ['https://bca.co.id/\u2028x', 'line separator inside path is not removed'],
  ['https://bca.co.id/a\u000Bb', 'vertical tab inside path is encoded, not removed'],
  ['http\t:\t/\t/\tbca.co.id', 'tab between every token'],
].forEach(([i, n]) => add('tab-newline-inside', i, n));
// ---- missing slashes and scheme shape
[
  ['https:bca.co.id', 'no slashes after https:'],
  ['http:bca.co.id/login', 'no slashes after http:'],
  ['https:/bca.co.id', 'one slash'],
  ['https:///bca.co.id', 'three slashes'],
  ['https:////bca.co.id', 'four slashes'],
  ['https:\\\\\\bca.co.id', 'three backslashes'],
  ['https://', 'nothing after the slashes'],
  ['https:', 'scheme only'],
  ['http://?q=1', 'query but no host'],
  ['http://#x', 'fragment but no host'],
  ['http://:80/', 'port but no host'],
  ['http:///', 'only slashes'],
  ['//bca.co.id/', 'scheme-relative'],
  ['bca.co.id', 'bare domain'],
  ['www.bca.co.id/login', 'bare domain with www and path'],
  ['/login', 'absolute path only'],
  ['login', 'single word'],
  ['', 'empty string'],
  ['   ', 'spaces only'],
  ['bca.co.id:8080/login', 'host:port with no scheme parses as a scheme named bca.co.id'],
  ['localhost:3000', 'localhost:port parses as a scheme named localhost'],
  ['example.com:443', 'host:443 parses as scheme example.com'],
  ['user@bca.co.id', 'email-like text'],
  ['https//bca.co.id', 'colon missing'],
  ['https;//bca.co.id', 'semicolon for colon'],
  ['https:://bca.co.id', 'double colon'],
  ['https://https://bca.co.id/', 'scheme repeated in host position'],
  ['http://https://bca.co.id/', 'http then https in host position'],
  ['1http://bca.co.id', 'scheme starting with a digit'],
  ['+http://bca.co.id', 'scheme starting with plus'],
  ['h ttp://bca.co.id', 'space inside scheme'],
  ['http://bca.co.id/\u0000', 'trailing NUL after path'],
].forEach(([i, n]) => add('missing-slashes-malformed', i, n));
// ---- scheme case
[
  'HTTP://BCA.CO.ID/', 'HtTpS://bca.co.id/', 'hTTp://bca.co.id/', 'HTTPS://BCA.CO.ID/LOGIN?A=B#C',
  'Https://Bca.Co.Id', 'FTP://example.com/', 'JAVASCRIPT:alert(1)', 'JavaScript:alert(1)',
  'DATA:text/html,hi', 'FILE:///etc/passwd', 'INTENT://scan/#Intent;scheme=zxing;end', 'MARKET://details?id=com.example',
].forEach(i => add('scheme-case', i, 'mixed or upper case scheme'));
// ---- ports
[
  ['https://bca.co.id:443/', 'default https port is dropped'],
  ['http://bca.co.id:80/', 'default http port is dropped'],
  ['https://bca.co.id:80/', 'http default on https is kept'],
  ['http://bca.co.id:443/', 'https default on http is kept'],
  ['https://bca.co.id:8443/', 'non-default port'],
  ['http://bca.co.id:8080/login', 'non-default port with path'],
  ['http://bca.co.id:0080/', 'leading zeros reduce to the default port'],
  ['http://bca.co.id:080/', 'leading zero'],
  ['http://bca.co.id:0/', 'port zero'],
  ['http://bca.co.id:65535/', 'highest port'],
  ['http://bca.co.id:65536/', 'port out of range'],
  ['http://bca.co.id:99999/', 'port far out of range'],
  ['http://bca.co.id:-1/', 'negative port'],
  ['http://bca.co.id:80a/', 'trailing letter in port'],
  ['http://bca.co.id:/', 'empty port'],
  ['https://bca.co.id:/login', 'empty port with path'],
  ['http://bca.co.id:+80/', 'plus sign in port'],
  ['http://bca.co.id:8080:8080/', 'two ports'],
  ['https://bca.co.id:0443/', 'leading zeros on https default'],
  ['http://bca.co.id:00000000000000000080/', 'very many leading zeros'],
  ['ftp://example.com:21/', 'ftp default port'],
  ['ftp://example.com:2121/', 'ftp non-default port'],
  ['ws://example.com:80/', 'ws default port'],
  ['http://[::1]:80/', 'default port after IPv6'],
  ['https://192.168.1.1:443/', 'default port after private IPv4'],
].forEach(([i, n]) => add('port', i, n));
// ---- trailing dot, empty labels
[
  ['https://bca.co.id./', 'one trailing dot'],
  ['https://bca.co.id../', 'two trailing dots'],
  ['https://bca.co.id.:443/', 'trailing dot with default port'],
  ['https://.bca.co.id/', 'leading dot'],
  ['https://./', 'single dot host'],
  ['https://../', 'two-dot host'],
  ['https://bca..co.id/', 'empty label in the middle'],
  ['https://bca...co.id/', 'two empty labels'],
  ['https://bca.co.id.example.com./', 'trailing dot on a decoy domain'],
  ['https://www..bca.co.id/', 'empty label after www'],
  ['https://BCA.CO.ID./', 'uppercase with trailing dot'],
  ['https://bca.co.id.@example.com/', 'trailing dot before userinfo @'],
  ['https://.com/', 'only a dot and a suffix'],
  ['https://a.b.c.d.e.f.g.h.i.j.k/', 'many short labels'],
  ['https://bca。。co.id/', 'two ideographic dots in a row'],
].forEach(([i, n]) => add('trailing-dot-empty-label', i, n));
// ---- long labels / hosts
const lab = n => rep('a', n);
add('long-label', `https://${lab(63)}.com/`, '63-character label, the DNS limit');
add('long-label', `https://${lab(64)}.com/`, '64-character label, one over the DNS limit');
add('long-label', `https://${lab(100)}.com/`, '100-character label');
add('long-label', `https://${lab(255)}.com/`, '255-character label');
add('long-label', `https://${lab(1000)}.com/`, '1000-character label');
add('long-label', `https://${[lab(63), lab(63), lab(63), lab(61)].join('.')}/`, 'host of exactly 253 characters');
add('long-label', `https://${[lab(63), lab(63), lab(63), lab(62)].join('.')}/`, 'host of 254 characters');
add('long-label', `https://${[lab(63), lab(63), lab(63), lab(63), lab(63)].join('.')}/`, 'host of about 319 characters');
add('long-label', `https://${lab(64)}.com@example.com/`, 'long label hidden in userinfo');
add('long-label', `https://bca.co.id/${lab(2000)}`, '2000-character path');
add('long-label', `https://bca.co.id/?${lab(2000)}=1`, '2000-character query key');
add('long-label', `https://${rep('ｂ', 63)}.com/`, '63 fullwidth letters');
add('long-label', `https://${rep('ß', 40)}.de/`, '40 sharp-s characters, punycode grows past 63');
add('long-label', `https://${rep('é', 70)}.com/`, '70 accented characters');
add('long-label', `https://${rep('a-', 40)}a.com/`, 'many hyphens in one label');
add('long-label', `https://${rep('1', 30)}.com/`, 'long run of digits');
// ---- joiners, soft hyphen, bidi, invisible
add('zero-width-joiner', 'https://bc\u200Da.co.id/', 'ZWJ inside a Latin label');
add('zero-width-joiner', 'https://\u200Dbca.co.id/', 'ZWJ at start of a label');
add('zero-width-joiner', 'https://bca\u200D.co.id/', 'ZWJ at end of a label');
add('zero-width-joiner', 'https://bca.co\u200D.id/', 'ZWJ in the suffix');
add('zero-width-joiner', 'https://\u200D.com/', 'ZWJ as a whole label');
add('zero-width-joiner', 'https://xn--bc-n1a.co.id/', 'punycode label of unknown content');
add('zero-width-non-joiner', 'https://bc\u200Ca.co.id/', 'ZWNJ inside a Latin label');
add('zero-width-non-joiner', 'https://\u200Cbca.co.id/', 'ZWNJ at start of a label');
add('zero-width-non-joiner', 'https://bca\u200C.co.id/', 'ZWNJ at end of a label');
add('zero-width-non-joiner', 'https://bca.co.id/\u200C', 'ZWNJ in the path');
add('zero-width-non-joiner', 'https://\u0646\u0627\u0645\u0647\u200C\u0627\u06CC.ir/', 'ZWNJ in a legitimate Persian label (valid joiner context)');
add('zero-width-non-joiner', 'https://\u0646\u0627\u0645\u0647\u200D\u0627\u06CC.ir/', 'ZWJ in the same Persian label');
add('zero-width-non-joiner', 'https://\u0915\u094D\u200D\u0937.in/', 'ZWJ after a Devanagari virama, valid context');
add('zero-width-non-joiner', 'https://\u0915\u094D\u200C\u0937.in/', 'ZWNJ after a Devanagari virama, valid context');
add('soft-hyphen', 'https://bc\u00ADa.co.id/', 'soft hyphen inside a label is dropped');
add('soft-hyphen', 'https://\u00ADbca.co.id/', 'soft hyphen at start');
add('soft-hyphen', 'https://bca\u00AD.co.id/', 'soft hyphen at end');
add('soft-hyphen', 'https://b\u00ADc\u00ADa\u00AD.co.id/', 'several soft hyphens');
add('soft-hyphen', 'https://bca.co.id/\u00AD', 'soft hyphen in the path');
add('soft-hyphen', 'https://bca.co.id\u00AD@example.com/', 'soft hyphen next to a decoy @');
add('soft-hyphen', 'https://\u00AD.com/', 'soft hyphen as a whole label');
add('invisible-other', 'https://bc\u200Ba.co.id/', 'zero width space inside the label');
add('invisible-other', 'https://bc\u2060a.co.id/', 'word joiner inside the label');
add('invisible-other', 'https://bc\uFEFFa.co.id/', 'byte order mark inside the label');
add('invisible-other', 'https://bc\u2062a.co.id/', 'invisible times inside the label');
add('invisible-other', 'https://bc\u180Ea.co.id/', 'Mongolian vowel separator inside the label');
add('invisible-other', 'https://bc\u034Fa.co.id/', 'combining grapheme joiner inside the label');
add('invisible-other', 'https://bc\uFE0Fa.co.id/', 'variation selector-16 inside the label');
add('invisible-other', 'https://bc\u3164a.co.id/', 'Hangul filler inside the label');
add('invisible-other', 'https://bc\u17B4a.co.id/', 'Khmer inherent vowel inside the label');
add('invisible-other', 'https://bc\u{E0041}a.co.id/', 'tag character inside the label');
add('invisible-other', 'https://bc\u2800a.co.id/', 'Braille blank inside the label');
add('invisible-other', 'https://bc\u0640a.co.id/', 'Arabic tatweel inside the label');
add('invisible-other', 'https://bc\u0301a.co.id/', 'combining acute accent on c');
add('invisible-other', 'https://bca.co.id/\u200B', 'zero width space in the path');
add('bidi-control', 'https://bca\u202E.co.id/', 'right-to-left override at end of label');
add('bidi-control', 'https://\u202Ebca.co.id/', 'right-to-left override at start');
add('bidi-control', 'https://bca.co.id/\u202Efdp.exe', 'RLO in path before a file name');
add('bidi-control', 'https://bca\u202D.co.id/', 'left-to-right override');
add('bidi-control', 'https://bca\u202A.co.id/', 'left-to-right embedding');
add('bidi-control', 'https://bca\u202B.co.id/', 'right-to-left embedding');
add('bidi-control', 'https://bca\u202C.co.id/', 'pop directional formatting');
add('bidi-control', 'https://bca\u2066.co.id/', 'left-to-right isolate');
add('bidi-control', 'https://bca\u2067.co.id/', 'right-to-left isolate');
add('bidi-control', 'https://bca\u2069.co.id/', 'pop directional isolate');
add('bidi-control', 'https://bca\u200E.co.id/', 'left-to-right mark');
add('bidi-control', 'https://bca\u200F.co.id/', 'right-to-left mark');
add('bidi-control', 'https://bca.co.id\u202E@example.com/', 'RLO next to a decoy @');
add('bidi-control', 'https://\u05D0bca.co.id/', 'Hebrew letter before Latin in one label (bidi rule)');
add('bidi-control', 'https://\u05D0\u05D1.com/', 'all-Hebrew label');
add('bidi-control', 'https://\u05D0\u05D11.com/', 'Hebrew label ending in a digit');
add('bidi-control', 'https://a\u05D0.com/', 'Latin then Hebrew in one label');
add('bidi-control', 'https://\u0627\u0628.com/', 'all-Arabic label');
// ---- deviation chars
[
  ['https://faß.de/', 'ß is kept under non-transitional processing'],
  ['https://fass.de/', 'reference: ASCII ss'],
  ['https://FASS.de/', 'uppercase SS, differs from ß'],
  ['https://FAẞ.de/', 'capital sharp s maps to ß'],
  ['https://βόλος.com/', 'final sigma ς is kept'],
  ['https://βόλοσ.com/', 'ordinary sigma σ, differs from ς'],
  ['https://ΒΌΛΟΣ.com/', 'capital Σ at the end of a word'],
  ['https://ΟΔΥΣΣΕΎΣ.gr/', 'capital sigma at end, as in the UTS46 examples'],
  ['https://ςbca.co.id/', 'ς at the start of a label'],
  ['https://bcaς.co.id/', 'ς at the end of a Latin label'],
  ['https://bcaß.co.id/', 'ß at the end of a Latin label'],
  ['https://ßbca.co.id/', 'ß at the start of a Latin label'],
  ['https://bßa.co.id/', 'ß inside a Latin label'],
  ['https://ß.co.id/', 'ß as a whole label'],
  ['https://ς.com/', 'ς as a whole label'],
  ['https://straße.example/', 'common German word with ß'],
  ['https://strasse.example/', 'reference for straße'],
  ['https://faß.de:8080/x', 'deviation character with port and path'],
  ['https://ß\u00ADs.de/', 'ß next to a soft hyphen'],
  ['https://faß\u200C.de/', 'ß next to a ZWNJ'],
].forEach(([i, n]) => add('deviation-chars', i, n));
// ---- IDN and homoglyphs (parser level)
[
  ['https://bcа.co.id/', 'Cyrillic а (U+0430) replaces the Latin a'],
  ['https://bсa.co.id/', 'Cyrillic с (U+0441) replaces the Latin c'],
  ['https://bcα.co.id/', 'Greek α (U+03B1) replaces the Latin a'],
  ['https://dаnа.id/', 'two Cyrillic а in dana'],
  ['https://оvо.id/', 'Cyrillic о (U+043E) twice in ovo'],
  ['https://ΟVΟ.id/', 'Greek capital omicron twice'],
  ['https://аррӏе.com/', 'whole-script Cyrillic spoof of a well-known brand'],
  ['https://пример.рф/', 'legitimate all-Cyrillic domain'],
  ['https://例え.jp/', 'legitimate Japanese domain'],
  ['https://中文.中国/', 'legitimate Chinese domain with Chinese suffix'],
  ['https://bücher.de/', 'legitimate German umlaut domain'],
  ['https://café.fr/', 'legitimate accented Latin domain'],
  ['https://İstanbul.com/', 'capital dotted I lowercases to i + combining dot'],
  ['https://ı.com/', 'dotless i'],
  ['https://ⓑⓒⓐ.co.id/', 'circled letters map to ASCII'],
  ['https://𝐛𝐜𝐚.co.id/', 'mathematical bold letters map to ASCII'],
  ['https://ᵇᶜᵃ.co.id/', 'modifier letters map to ASCII'],
  ['https://bca™.co.id/', 'trademark sign maps to tm'],
  ['https://bca½.co.id/', 'vulgar fraction'],
  ['https://bca.co.id/€', 'non-ASCII in path is percent-encoded'],
  ['https://bca.co.id/?q=é', 'non-ASCII in query is percent-encoded'],
  ['https://bca.co.id/#é', 'non-ASCII in fragment is percent-encoded'],
  ['https://bca_.co.id/', 'underscore in host'],
  ['https://bca!.co.id/', 'exclamation mark in host'],
  ['https://-bca.co.id/', 'leading hyphen in label'],
  ['https://bca-.co.id/', 'trailing hyphen in label'],
  ['https://bc--a.co.id/', 'double hyphen at positions 3 and 4 is not xn--'],
  ['https://ab--c.co.id/', 'double hyphen at positions 3 and 4'],
  ['https://BCA.co.ID/', 'uppercase host lowercases'],
  ['https://www.BCA.co.id/', 'mixed case with www'],
  ['https://bca.co.id/Login?A=B#C', 'case in path, query and fragment is kept'],
  ['https://bca<.co.id/', 'less-than in host'],
  ['https://bca>.co.id/', 'greater-than in host'],
  ['https://bca^.co.id/', 'caret in host'],
  ['https://bca|.co.id/', 'pipe in host'],
  ['https://bca[.co.id/', 'bracket in host'],
  ['https://bca{.co.id/', 'brace in host'],
  ['https://bca".co.id/', 'double quote in host'],
  ['https://bca`.co.id/', 'backtick in host'],
].forEach(([i, n]) => add('idn-homoglyph-chars', i, n));
// ---- paths, queries, userinfo shapes
[
  ['https://bca.co.id', 'no path'],
  ['https://bca.co.id/a/../b', 'dot-dot segment'],
  ['https://bca.co.id/a/./b', 'dot segment'],
  ['https://bca.co.id//a//b', 'repeated slashes'],
  ['https://bca.co.id/a?b=c&d=e#f', 'query and fragment'],
  ['https://bca.co.id?x=1', 'query with no path'],
  ['https://bca.co.id#x', 'fragment with no path'],
  ['https://bca.co.id/a#b#c', 'two number signs'],
  ['https://bca.co.id/a?b?c', 'two question marks'],
  ['https://bca.co.id/\\..\\x', 'backslash dot-dot'],
  ['https://bca.co.id/%7Euser', 'encoded tilde in path'],
  ['https://bca.co.id/a%20b', 'encoded space in path'],
  ['https://bca.co.id/?redirect=https://example.com', 'URL inside the query'],
  ['https://bca.co.id/redirect?u=https%3A%2F%2Fexample.com', 'encoded URL inside the query'],
  ['https://bca.co.id/\'"<>`{}', 'characters the path encodes'],
].forEach(([i, n]) => add('path-query-fragment', i, n));
// ---- non-http schemes
[
  ['intent://scan/#Intent;scheme=zxing;package=com.google.zxing.client.android;end', 'intent with host, as Android emits'],
  ['intent:#Intent;scheme=https;package=com.android.chrome;S.browser_fallback_url=https%3A%2F%2Fexample.com;end', 'intent with fallback URL'],
  ['intent://bca.co.id/#Intent;scheme=https;end', 'intent whose host is a brand'],
  ['intent:https://bca.co.id#Intent;end', 'intent carrying an https URL'],
  ['intent://', 'empty intent'],
  ['market://details?id=com.example.app', 'market details'],
  ['market://search?q=pname:com.example', 'market search'],
  ['market:details?id=com.example.app', 'market without slashes'],
  ['javascript:alert(1)', 'javascript'],
  ['javascript://bca.co.id/%0Aalert(1)', 'javascript with a comment and newline'],
  ['javascript:void(0)', 'javascript void'],
  ['javascript:https://bca.co.id', 'javascript carrying a URL'],
  [' javascript:alert(1)', 'leading space before javascript'],
  ['\u0000javascript:alert(1)', 'leading NUL before javascript'],
  ['data:text/html,<script>alert(1)</script>', 'data html'],
  ['data:text/html;base64,PGgxPmhpPC9oMT4=', 'data base64'],
  ['data:,hello', 'data plain'],
  ['data:application/vnd.android.package-archive;base64,AAAA', 'data carrying an APK media type'],
  ['file:///etc/passwd', 'file absolute'],
  ['file://localhost/etc/passwd', 'file localhost'],
  ['file://bca.co.id/share', 'file with a brand host'],
  ['file:///C:/Windows/win.ini', 'file drive path'],
  ['file:C:\\Windows\\win.ini', 'file with backslashes'],
  ['file:///sdcard/Download/a.apk', 'file APK on shared storage'],
  ['content://com.android.providers.media.documents/document/image%3A1', 'content provider'],
  ['content://media/external/file/1', 'content media'],
  ['content://bca.co.id/x', 'content with a brand host'],
  ['ftp://example.com/file.txt', 'ftp'],
  ['ftp://user:pass@example.com/', 'ftp with credentials'],
  ['ftp://bca.co.id/', 'ftp with a brand host'],
  ['ftps://example.com/', 'ftps is not special'],
  ['mailto:someone@example.com', 'mailto'],
  ['tel:+628123456789', 'tel'],
  ['sms:+628123456789?body=hi', 'sms'],
  ['whatsapp://send?phone=628123456789', 'whatsapp deep link'],
  ['tg://resolve?domain=example', 'telegram deep link'],
  ['about:blank', 'about blank'],
  ['blob:https://example.com/550e8400-e29b-41d4-a716-446655440000', 'blob'],
  ['ws://example.com/socket', 'ws is special'],
  ['wss://example.com/socket', 'wss is special'],
  ['view-source:https://bca.co.id/', 'view-source wrapping https'],
  ['jar:https://example.com/a.jar!/', 'jar wrapping https'],
  ['chrome://settings', 'chrome internal'],
  ['http-bca://example.com/', 'scheme containing a dash'],
  ['h+ttp://example.com/', 'scheme containing a plus'],
  ['https.bca://example.com/', 'scheme containing a dot'],
].forEach(([i, n]) => add('non-http-scheme', i, n));
// ---- decoys with real hosts and extra shapes
[
  ['http://bca.co.id.example.com/', 'brand as subdomain of another domain'],
  ['https://bca.co.id.verifikasi-akun.xyz/', 'the plan example'],
  ['https://www.bca.co.id/', 'real brand with www'],
  ['https://m.klikbca.com/', 'real brand mobile subdomain'],
  ['https://bca-co-id.example.com/', 'hyphenated brand'],
  ['https://example.com/bca.co.id', 'brand in the path'],
  ['https://example.com/?u=bca.co.id', 'brand in the query'],
  ['https://example.com/#bca.co.id', 'brand in the fragment'],
  ['https://web.app/', 'public suffix as a host'],
  ['https://xyz/', 'single-label host'],
  ['https://localhost/', 'localhost'],
  ['https://LOCALHOST:8443/', 'localhost uppercase with port'],
  ['https://a/', 'one-letter host'],
  ['https://bca.co.id.\u3002/', 'dot then ideographic dot'],
  ['https://bit.ly/3abcDEF', 'short link'],
  ['https://s.id/abc', 'Indonesian short link'],
  ['http://abc.ngrok-free.app/', 'tunnel host'],
  ['https://example.com/app.apk', 'APK link'],
  ['https://example.com/app.apk?x=1#y', 'APK link with query and fragment'],
  ['https://play.google.com/store/apps/details?id=com.example.app', 'app store link'],
].forEach(([i, n]) => add('decoy-and-misc', i, n));

// ---- evaluate with Node's WHATWG parser
const header = [
  '# parser.tsv: URL parsing cases for the link-checker engine. Browser-parity corpus, own trick URLs (the web-platform-tests data is vendored separately in wpt/).',
  '# date: 2026-11-29',
  `# expect_parse, expect_scheme, expect_host, expect_port and expect_href come from Node ${process.version} (built-in WHATWG URL parser, node:url URL, with its bundled ada/ICU IDNA), run by scripts/gen_parser.js on each input. Nothing was written from memory.`,
  '# source of inputs: written by hand for this corpus (own work, CC0-1.0, redistributable); source of expectations: Node.js, MIT licence (https://github.com/nodejs/node). WPT cases are in wpt/ under the 3-Clause BSD licence.',
  '# columns (tab-separated, UTF-8, first non-comment line is the header):',
  '# id            stable case id, par-NNNN',
  '# input         the raw string given to the parser. Control, format, separator, private-use, unassigned and variation-selector characters are written as \\u{XXXX} (hex code point, at least 4 digits). A backslash is written as itself, except a backslash directly followed by u{ which is written \\u{005C}. To decode, replace each \\u{HEX} with that code point. Spaces and visible non-ASCII characters (fullwidth letters, Cyrillic, CJK) are kept as is. The empty string is an empty field.',
  '# expect_parse  ok if new URL(input) succeeds with no base, else failure',
  '# expect_scheme URL protocol without the colon, lowercase (empty on failure)',
  '# expect_host   URL hostname: ASCII, punycode included, IPv4 serialised as dotted decimal, IPv6 in brackets (empty on failure or when the URL has no host)',
  '# expect_port   URL port as a string; empty means no port or the default port for the scheme (empty on failure)',
  '# expect_href   URL href (empty on failure)',
  '# expect_engine what the engine does per the plan: check = http or https that parses; refuse = parses with any other scheme (refused before the checks); suspicious = cannot be read, so the verdict is suspicious',
  '# trick         the parser trick the case exercises',
  '# note          what the case shows',
].join('\n');
const cols = ['id', 'input', 'expect_parse', 'expect_scheme', 'expect_host', 'expect_port', 'expect_href', 'expect_engine', 'trick', 'note'];
const lines = [header, cols.join('\t')];
const seen = new Set();
let n = 0, okc = 0, failc = 0;
const tricks = {};
for (const r of rows) {
  if (seen.has(r.input)) { console.error('duplicate input skipped:', JSON.stringify(r.input)); continue; }
  seen.add(r.input);
  n++;
  const id = 'par-' + String(n).padStart(4, '0');
  let p = null;
  try { p = new URL(r.input); } catch (e) {}
  let rec;
  if (p) {
    const scheme = p.protocol.replace(/:$/, '');
    rec = ['ok', scheme, p.hostname, p.port, p.href, (scheme === 'http' || scheme === 'https') ? 'check' : 'refuse'];
    okc++;
  } else { rec = ['failure', '', '', '', '', 'suspicious']; failc++; }
  const inp = esc(r.input);
  if (unesc(inp) !== r.input) throw new Error('escape round-trip failed for ' + id);
  for (const f of [...rec, r.trick, r.note]) if (/[\t\n\r]/.test(f)) throw new Error('control char in output field ' + id);
  tricks[r.trick] = (tricks[r.trick] || 0) + 1;
  lines.push([id, inp, ...rec, r.trick, r.note].join('\t'));
}
fs.writeFileSync(OUT, lines.join('\n') + '\n');
console.error(`wrote ${n} cases (ok ${okc}, failure ${failc})`);
console.error(JSON.stringify(tricks));
