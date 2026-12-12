#!/bin/bash
# Check 4 fetcher: for one brand domain, GET the root page (apex, then www) and read the TLS certificate subject. Usage: check4_fetch.sh <domain> <pagedir> <certdir>
d="$1"; P="$2"; C="$3"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
for h in "$d" "www.$d"; do
  r=$(curl -s -L --max-redirs 5 -m 20 -A "$UA" -H 'Accept-Language: id,en;q=0.8' -o "$P/$h.html" -w '%{http_code}\t%{url_effective}' "https://$h/" 2>/dev/null)
  s=$(echo | timeout 12 openssl s_client -connect "$h:443" -servername "$h" 2>/dev/null | openssl x509 -noout -subject -issuer -ext subjectAltName 2>/dev/null | tr '\n' ' ' | cut -c1-900)
  printf '%s\t%s\t%s\n' "$h" "$r" "$s" > "$C/$h.txt"
done
