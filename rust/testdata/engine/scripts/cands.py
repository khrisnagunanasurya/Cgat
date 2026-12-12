# brand, sector, domain, tokens
C = """
BCA|bank|bca.co.id|bca,klikbca,mybca
BCA|bank|klikbca.com|bca,klikbca
BRI|bank|bri.co.id|bri,brimo,ibank
BNI|bank|bni.co.id|bni
BNI|bank|bni.id|bni
Mandiri|bank|bankmandiri.co.id|mandiri,livin,bankmandiri
Mandiri|bank|livin.co.id|mandiri,livin
BTN|bank|btn.co.id|btn,bankbtn
BSI|bank|bankbsi.co.id|bsi,bankbsi
CIMB Niaga|bank|cimbniaga.co.id|cimb,cimbniaga,octo
Permata|bank|permatabank.com|permata,permatabank
Danamon|bank|danamon.co.id|danamon
OCBC|bank|ocbc.id|ocbc,ocbcnisp
Maybank Indonesia|bank|maybank.co.id|maybank
Bank Jago|bank|jago.com|jago
SeaBank|bank|seabank.co.id|seabank
Jenius BTPN|bank|jenius.com|jenius,btpn
Jenius BTPN|bank|btpn.com|jenius,btpn
Bank Mega|bank|bankmega.com|mega,bankmega
Panin|bank|panin.co.id|panin,paninbank
BJB|bank|bankbjb.co.id|bjb,bankbjb
Bank DKI|bank|bankdki.co.id|dki,bankdki,jakone
Bank Jatim|bank|bankjatim.co.id|jatim,bankjatim
Bank Jateng|bank|bankjateng.co.id|jateng,bankjateng
Bank Nagari|bank|banknagari.co.id|nagari,banknagari
Bank Sumut|bank|banksumut.co.id|sumut,banksumut
Bank Kaltimtara|bank|bankaltimtara.co.id|kaltimtara,bankaltimtara
Bank Aceh|bank|bankaceh.co.id|aceh,bankaceh
BPD Bali|bank|bpdbali.co.id|bpdbali
UOB Indonesia|bank|uob.co.id|uob
HSBC Indonesia|bank|hsbc.co.id|hsbc
Bank Muamalat|bank|bankmuamalat.co.id|muamalat
Bank Neo Commerce|bank|bankneocommerce.co.id|neo,neocommerce
Allo Bank|bank|allobank.com|allo,allobank
blu by BCA Digital|bank|blubybcadigital.id|blu,bcadigital
Bank Sinarmas|bank|banksinarmas.com|sinarmas
KB Bukopin|bank|kbbukopin.com|bukopin,kbbukopin
DANA|ewallet|dana.id|dana
DANA|ewallet|link.dana.id|dana,danakaget
OVO|ewallet|ovo.id|ovo
GoPay|ewallet|gopay.co.id|gopay
Gojek|ewallet|gojek.com|gojek
ShopeePay|ewallet|shopeepay.co.id|shopeepay
LinkAja|ewallet|linkaja.id|linkaja
Akulaku|ewallet|akulaku.com|akulaku
Kredivo|ewallet|kredivo.com|kredivo
Shopee|marketplace|shopee.co.id|shopee
Tokopedia|marketplace|tokopedia.com|tokopedia,tokped
Lazada|marketplace|lazada.co.id|lazada
Bukalapak|marketplace|bukalapak.com|bukalapak
Blibli|marketplace|blibli.com|blibli
TikTok Shop|marketplace|tiktok.com|tiktok,tiktokshop
JNE|courier|jne.co.id|jne
J&T Express|courier|jet.co.id|jnt,jet
SiCepat|courier|sicepat.com|sicepat
AnterAja|courier|anteraja.id|anteraja
Pos Indonesia|courier|posindonesia.co.id|posindonesia,pos
Ninja Xpress|courier|ninjaxpress.co|ninja,ninjaxpress
Lion Parcel|courier|lionparcel.com|lionparcel,lion
Telkomsel|telco|telkomsel.com|telkomsel,mytelkomsel
Indosat|telco|indosatooredoo.com|indosat,ooredoo
Indosat|telco|indosat.com|indosat,im3
XL Axiata|telco|xl.co.id|xl,myxl
Axis|telco|axis.co.id|axis
Tri|telco|tri.co.id|tri,bima
Smartfren|telco|smartfren.com|smartfren
DJP Pajak|government|pajak.go.id|djp,pajak
Coretax DJP|government|coretaxdjp.pajak.go.id|coretax,djp,pajak
Kemenkeu|government|kemenkeu.go.id|kemenkeu
Kemensos|government|kemensos.go.id|kemensos,bansos
Kemensos|government|cekbansos.kemensos.go.id|kemensos,bansos
BPJS Kesehatan|government|bpjs-kesehatan.go.id|bpjs,jkn
BPJS Ketenagakerjaan|government|bpjsketenagakerjaan.go.id|bpjs,bpjstk,jmo
Prakerja|government|prakerja.go.id|prakerja
OJK|government|ojk.go.id|ojk
Bank Indonesia|government|bi.go.id|bi
Komdigi|government|komdigi.go.id|komdigi,kominfo
Polri|government|polri.go.id|polri
PLN|utility|pln.co.id|pln,plnmobile
Pertamina|utility|pertamina.com|pertamina
MyPertamina|utility|mypertamina.id|mypertamina,pertamina
KAI|utility|kai.id|kai
Traveloka|travel|traveloka.com|traveloka
Tiket.com|travel|tiket.com|tiket
"""
rows=[l.split("|") for l in C.strip().splitlines()]
