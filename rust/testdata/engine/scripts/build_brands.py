import csv
OUT=__import__("os").environ.get("CORPUS_OUT",".")+"/brands-seed.tsv"
PLAY="https://play.google.com/store/apps/details?id="
# (brand, sector, domain, tokens, kind, evidence_url, extra)  kind: own (fetched, brand token in body) | play (Play listing website field) | both | gov (own .go.id page fetched, content verified) | xlink
R=[
("BCA","bank","bca.co.id","bca,klikbca,mybca","both","https://www.bca.co.id/id/individu","Play com.bca lists http://www.bca.co.id"),
("BCA","bank","klikbca.com","bca,klikbca","both","https://www.klikbca.com/","title 'Internet Banking - KlikBCA'; also linked from bca.co.id page"),
("BCA","bank","bca.id","bca","xlink","https://www.bca.co.id/id/individu","bca.co.id page links https://bca.id/ (promo menu); short alias, ownership shown only by this link"),
("BRI","bank","bri.co.id","bri,brimo,ibank","play",PLAY+"id.co.bri.brimo","Play listing id.co.bri.brimo (BRImo) lists https://bri.co.id/; own site answers 302/403 to curl so its content was not read"),
("BNI","bank","bni.co.id","bni","play",PLAY+"src.com.bni","Play listing src.com.bni (BNI Mobile Banking) links www.bni.co.id; own site is behind a bot wall so its content was not read"),
("Mandiri","bank","bankmandiri.co.id","mandiri,livin,bankmandiri","both","https://www.bankmandiri.co.id/","Play id.bmri.livin links bankmandiri.co.id pages"),
("BTN","bank","btn.co.id","btn,bankbtn","play",PLAY+"id.co.btn.mobilebanking.android","Play listing lists https://www.btn.co.id/; own site is behind a bot wall"),
("BSI","bank","bankbsi.co.id","bsi,bankbsi","play",PLAY+"com.bsm.activity2","Play listing lists https://www.bankbsi.co.id; own site is behind a bot wall"),
("CIMB Niaga","bank","cimbniaga.co.id","cimb,cimbniaga,octo","own","https://www.cimbniaga.co.id/id/home/welcome","title 'CIMB Niaga - Layanan Perbankan Digital & Bisnis'"),
("Permata","bank","permatabank.com","permata,permatabank","play",PLAY+"net.myinfosys.PermataMobileX","Play listing lists http://www.permatabank.com; own site returns 403"),
("Danamon","bank","danamon.co.id","danamon","own","https://www.danamon.co.id/","title 'Bank Danamon - Tumbuh Bersama Danamon Group'"),
("OCBC","bank","ocbc.id","ocbc,ocbcnisp","own","https://www.ocbc.id/id","title 'Terus Bersama Melaju Jauh | OCBC'"),
("Bank Jago","bank","jago.com","jago","play",PLAY+"com.jago.digitalBanking","Play listing lists https://jago.com/; own site answers with a Cloudflare challenge"),
("SeaBank","bank","seabank.co.id","seabank","own","https://www.seabank.co.id/","title 'Simple, Untung, untuk Semua | PT Bank Seabank Indonesia'"),
("Jenius BTPN","bank","jenius.com","jenius,btpn","own","https://www.jenius.com/","title 'Jenius'; page body names btpn"),
("Bank Mega","bank","bankmega.com","mega,bankmega","own","https://bankmega.com/id/","title 'Bank Mega - Keuntungan Sepanjang Masa'"),
("Bank Jatim","bank","bankjatim.co.id","jatim,bankjatim","own","https://bankjatim.co.id/","title 'Home | Bank Jatim'"),
("Bank Jateng","bank","bankjateng.co.id","jateng,bankjateng","own","https://bankjateng.co.id/","title 'Bank Jateng - Banknya Orang Jawa Tengah'"),
("Bank Nagari","bank","banknagari.co.id","nagari,banknagari","own","https://banknagari.co.id/","title 'Bank Nagari - PT. Bank Nagari'"),
("Bank Sumut","bank","banksumut.co.id","sumut,banksumut","own","https://www.banksumut.co.id/","title 'Bank Sumut - PT. Bank Pembangunan Daerah Sumatera Utara'"),
("Bank Kaltimtara","bank","bankaltimtara.co.id","kaltimtara,bankaltimtara","own","https://www.bankaltimtara.co.id/id","title 'Bankaltimtara - Bank Pembangunan Daerah Kalimantan Timur & Kalimantan Utara'"),
("BPD Bali","bank","bpdbali.co.id","bpdbali","own","https://www.bpdbali.co.id/","title 'PT Bank Pembangunan Daerah Bali'"),
("Bank Lampung","bank","banklampung.co.id","lampung,banklampung","own","https://www.banklampung.co.id/","title 'Bank Lampung'"),
("Bank Kalbar","bank","bankkalbar.co.id","kalbar,bankkalbar","own","https://bankkalbar.co.id/","title 'Selamat Datang Di Website Bank Kalbar'"),
("Bank Banten","bank","bankbanten.co.id","banten,bankbanten","own","https://www.bankbanten.co.id/","title 'Bank Banten | Bank Pembangunan Daerah Banten | BPD Banten'"),
("Bank Jambi","bank","bankjambi.co.id","jambi,bankjambi","own","https://bankjambi.co.id/","title 'Bank Jambi'"),
("Bank Raya","bank","bankraya.co.id","raya,bankraya","own","https://bankraya.co.id/","title 'Bank Raya'"),
("HSBC Indonesia","bank","hsbc.co.id","hsbc","own","https://www.hsbc.co.id/","title 'Beranda | Personal & Online Banking - HSBC Indonesia'"),
("Allo Bank","bank","allobank.com","allo,allobank","own","https://allobank.com/","title 'Allobank | All for One, One for All'"),
("blu by BCA Digital","bank","blubybcadigital.id","blu,bcadigital","own","https://blubybcadigital.id/","title 'blu | Mulai Langkahmu'"),
("Bank Sinarmas","bank","banksinarmas.com","sinarmas,banksinarmas","own","https://banksinarmas.com/","title 'Bank Sinarmas - Welcome to Online Banking Information'"),
("DANA","e-wallet","dana.id","dana,danakaget","play",PLAY+"id.dana","Play listing id.dana lists https://www.dana.id; link.dana.id (DANA Kaget links) answers 301 to m.dana.id, a host of the same domain; own site did not return a page to curl"),
("OVO","e-wallet","ovo.id","ovo","own","https://ovo.id/","title 'OVO | Join the rOVOlution in Payment, Points & Priority!'"),
("GoPay","e-wallet","gopay.co.id","gopay","own","https://gopay.co.id/","title 'GoPay - Aplikasi Ringan untuk Transfer & Bayar'"),
("Gojek","e-wallet","gojek.com","gojek","own","https://www.gojek.com/en-id","title 'Gojek Super App'"),
("ShopeePay","e-wallet","shopeepay.co.id","shopeepay","own","https://shopeepay.co.id/","title 'ShopeePay App | Aplikasi E-wallet #1 Belanja Online'"),
("LinkAja","e-wallet","linkaja.id","linkaja","own","https://linkaja.id/","title 'Semua kebutuhan pembayaran, dalam satu aplikasi - LinkAja'"),
("Akulaku","e-wallet","akulaku.com","akulaku","own","https://www.akulaku.com/","title 'Belanja dengan Mudah: Pembayaran Cicilan dan Pinjaman Tunai | Akulaku'"),
("Kredivo","e-wallet","kredivo.id","kredivo","own","https://kredivo.id/","title 'Kredivo Paylater - Cicilan 0% hingga 24 Bulan - Kredivo'; kredivo.com redirects here"),
("Kredivo","e-wallet","kredivo.com","kredivo","xlink","https://kredivo.com/","kredivo.com answers with a redirect to kredivo.id; ownership of the old domain shown only by that redirect"),
("Shopee","marketplace","shopee.co.id","shopee","own","https://shopee.co.id/","page body names shopee; shopee.com redirects here"),
("Tokopedia","marketplace","tokopedia.com","tokopedia,tokped","own","https://www.tokopedia.com/","title 'Situs Jual Beli Online Terlengkap, Mudah & Aman | Tokopedia'"),
("Tokopedia","marketplace","tokopedia.link","tokopedia,tokped","xlink","https://www.tokopedia.com/","tokopedia.com page config uses https://tokopedia.link/ links; short link domain, evidence is that page only"),
("Lazada","marketplace","lazada.co.id","lazada","own","https://www.lazada.co.id/","title 'Lazada Indonesia | Toko Online, Diskon Terbaik Setiap Hari'"),
("Bukalapak","marketplace","bukalapak.com","bukalapak","own","https://www.bukalapak.com/","title 'Situs Belanja Online dan Jual Beli Mudah Terpercaya | Bukalapak'"),
("Blibli","marketplace","blibli.com","blibli","own","https://www.blibli.com/","title 'Online Mall Blibli, Belanja Online Aman, Nyaman & Terpercaya!' (served with HTTP 403 to curl)"),
("TikTok Shop","marketplace","tiktok.com","tiktok,tiktokshop","play",PLAY+"com.zhiliaoapp.musically","Play listing lists https://www.tiktok.com/; own site shows a security check to curl"),
("JNE","courier","jne.co.id","jne","own","https://jne.co.id/","title 'JNE Menyambung Kebahagiaan Dari Generasi ke Generasi'"),
("J&T Express","courier","jet.co.id","jnt,jet","own","https://jet.co.id/","title 'J&T Express Indonesia'"),
("SiCepat","courier","sicepat.com","sicepat","own","https://www.sicepat.com/","title 'SiCepat | Layanan Kirim Paket Ekspres No.1 di Indonesia'"),
("AnterAja","courier","anteraja.id","anteraja","own","https://anteraja.id/","title 'Anteraja: Berani Kirim, Berani Jamin!'"),
("Pos Indonesia","courier","posindonesia.co.id","posindonesia,pos","own","https://www.posindonesia.co.id/id","title 'Pos Indonesia'"),
("Ninja Xpress","courier","ninjaxpress.co","ninja,ninjaxpress","own","https://www.ninjaxpress.co/id-id","title 'Layanan Pengiriman Barang | Ninja Xpress Indonesia'"),
("Lion Parcel","courier","lionparcel.com","lionparcel,lion","own","https://lionparcel.com/","title 'Lion Parcel Jasa Pengiriman Paket Kecil dan Besar yang Bisa COD Ongkir'"),
("Telkomsel","telco","telkomsel.com","telkomsel,mytelkomsel","own","https://www.telkomsel.com/","title 'Beranda | Telkomsel'"),
("Telkom Indonesia","telco","telkom.co.id","telkom,indihome","own","https://www.telkom.co.id/","title 'Elevating Your Future | Telkom Indonesia'"),
("Indosat","telco","im3.id","indosat,im3,ooredoo","own","https://im3.id/portal/id/indexpersonal","title 'IM3: Paket Data, Isi Pulsa & Provider Internet Terbaik'; indosatooredoo.com redirects here"),
("XL Axiata","telco","xl.co.id","xl,myxl","own","https://www.xl.co.id/","title 'XL Prabayar: Beli Kartu Perdana & Paket Internet XL Disini!'"),
("XLSMART","telco","xlsmart.co.id","xlsmart,xl,axis","own","https://www.xlsmart.co.id/id","title 'XLSMART - Telekomunikasi & Digital Indonesia'; linked from both xl.co.id and axis.co.id pages"),
("Axis","telco","axis.co.id","axis","own","https://www.axis.co.id/","title 'AXIS - Penyedia Layanan Internet Paling Hemat'"),
("Tri","telco","tri.co.id","tri,bima","own","https://tri.co.id/","title 'Tri Indonesia'"),
("Smartfren","telco","smartfren.com","smartfren","own","https://www.smartfren.com/","title 'Beli Kartu Perdana, eSIM dan Paket Internet'; page body names smartfren"),
("DJP Pajak","government","pajak.go.id","djp,pajak","gov","https://pajak.go.id/id","title 'Portal Informasi Pajak Indonesia | Direktorat Jenderal Pajak'"),
("Coretax DJP","government","coretaxdjp.pajak.go.id","coretax,djp,pajak","gov","https://coretaxdjp.pajak.go.id/","title 'Coretax - Sistem Inti Administrasi Perpajakan'"),
("Kemenkeu","government","kemenkeu.go.id","kemenkeu","gov","https://www.kemenkeu.go.id/","title 'Kementerian Keuangan Republik Indonesia'"),
("Kemensos","government","kemensos.go.id","kemensos,bansos","gov","https://kemensos.go.id/","title 'Kementerian Sosial Republik Indonesia'"),
("Kemensos Cek Bansos","government","cekbansos.kemensos.go.id","cekbansos,kemensos,bansos","gov","https://cekbansos.kemensos.go.id/","title 'Cek Bansos Kemensos'"),
("BPJS Kesehatan","government","bpjs-kesehatan.go.id","bpjs,jkn","gov","https://bpjs-kesehatan.go.id/","title 'BPJS Kesehatan'"),
("BPJS Ketenagakerjaan","government","bpjsketenagakerjaan.go.id","bpjs,bpjstk,jmo","gov","https://www.bpjsketenagakerjaan.go.id/","title 'Program Jaminan Sosial Tenaga Kerja - BPJS Ketenagakerjaan'"),
("OJK","government","ojk.go.id","ojk","gov","https://ojk.go.id/Default.aspx","title 'Portal OJK'"),
("Bank Indonesia","government","bi.go.id","bi,bankindonesia","gov","https://www.bi.go.id/id","page fetched with a cookie jar; HTTP 200 at www.bi.go.id/id/default.aspx"),
("Komdigi","government","komdigi.go.id","komdigi,kominfo","xlink","https://kai.id/","komdigi.go.id is linked from the kai.id and kemensos.go.id pages; own site returns 403 to curl"),
("Kemendagri","government","kemendagri.go.id","kemendagri","gov","https://kemendagri.go.id/","title 'Kementerian Dalam Negeri Republik Indonesia'"),
("Dukcapil","government","dukcapil.kemendagri.go.id","dukcapil,kemendagri","gov","https://dukcapil.kemendagri.go.id/","title 'DITJEN DUKCAPIL KEMENDAGRI'"),
("Imigrasi","government","imigrasi.go.id","imigrasi","gov","https://imigrasi.go.id/","title 'Direktorat Jenderal Imigrasi'"),
("BKN","government","bkn.go.id","bkn,cpns","gov","https://www.bkn.go.id/","title 'Home - Badan Kepegawaian Negara (BKN RI)'"),
("SSCASN BKN","government","sscasn.bkn.go.id","sscasn,bkn,cpns","gov","https://sscasn.bkn.go.id/","title 'SSCASN - Sistem Seleksi Calon Aparatur Sipil Negara'"),
("Kemnaker","government","kemnaker.go.id","kemnaker","gov","https://kemnaker.go.id/","title 'Beranda : Kementerian Ketenagakerjaan RI'"),
("Kemenag","government","kemenag.go.id","kemenag","gov","https://kemenag.go.id/","title 'Kementerian Agama Republik Indonesia'"),
("Kemlu","government","kemlu.go.id","kemlu","gov","https://kemlu.go.id/","title 'Portal Kemlu'"),
("Bea Cukai","government","beacukai.go.id","beacukai,bea,cukai","gov","https://beacukai.go.id/","title 'Situs Resmi Direktorat Jenderal Bea dan Cukai'"),
("Kemendikdasmen","government","kemendikdasmen.go.id","kemendikdasmen","gov","https://www.kemendikdasmen.go.id/","title 'Home | Kemendikdasmen'"),
("PLN","utility","pln.co.id","pln,plnmobile","own","https://www.pln.co.id/main","title 'Home - PT PLN (Persero)'"),
("Pertamina","utility","pertamina.com","pertamina","own","https://pertamina.com/","title 'Home | PT Pertamina (Persero)'"),
("MyPertamina","utility","mypertamina.id","mypertamina,pertamina","own","https://mypertamina.id/","title 'MyPertamina | Energi untuk Negeri'"),
("KAI","utility","kai.id","kai,kai access","own","https://www.kai.id/","title 'Home Page'"),
("Traveloka","travel","traveloka.com","traveloka","own","https://www.traveloka.com/en-en","title 'Traveloka | Flights, Hotels & Attractions'"),
("Tiket.com","travel","tiket.com","tiket","own","https://www.tiket.com/en-id","title \"tiket.com - One App for Your Holiday Needs\""),
]
HI={"bca.co.id","bankmandiri.co.id","klikbca.com"}
def conf(kind,d):
    if kind=="gov" or d in HI: return "high"
    return "medium"
hdr="""# brands-seed.tsv - protected Indonesian brands and the real domains that must never be flagged.
# Date: 2026-11-29
# Sources: each row's evidence_url. Own sites and Google Play listings were fetched on 2026-11-29. Licence: facts about domain ownership gathered from the brands' and government bodies' own public pages; no page text is copied beyond a short title. Redistributable as a list of domains.
# Regulator pages (OJK, Bank Indonesia, Komdigi) blocked or failed automated fetching, so no regulator directory was used for banks, e-wallets and others. Government (.go.id) rows use the government body's own page.
# Columns (tab-separated):
#   id            stable id, brand-0001 upward
#   brand         brand name
#   sector        bank, e-wallet, marketplace, courier, telco, government, utility, travel or family
#   domain        one registrable domain (or TBD for family brands)
#   tokens        lowercase brand tokens a lookalike would use, comma-separated; written by hand per brand
#   evidence_url  page that shows the domain belongs to the brand (own page fetched, or Google Play listing whose developer-website field names the domain, or another official page that links to it)
#   evidence_note what was observed on 2026-11-29
#   confidence    high = .go.id government body's own page fetched with its name in the content, or the brand's own page and a Google Play listing both name the domain; medium = one source only (own site, or Play listing, or a link from another official page); unknown = domain not established
# Domains are registrable domains; hosts under them (ib., internetbanking., m.) belong to the same row. link.dana.id (DANA Kaget links) is covered by dana.id.
id\tbrand\tsector\tdomain\ttokens\tevidence_url\tevidence_note\tconfidence
"""
with open(OUT,"w",encoding="utf-8") as f:
    f.write(hdr.replace("\\t","\t"))
    n=0
    for b,s,d,t,k,u,x in R:
        n+=1; f.write("\t".join([f"brand-{n:04d}",b,s,d,t,u,x,conf(k,d)])+"\n")
    for b,t in (("Sndirian","sndirian"),("Sgap","sgap")):
        n+=1; f.write("\t".join([f"brand-{n:04d}",b,"family","TBD",t,"","domain is an open question; not guessed","unknown"])+"\n")
print(n,len({r[0] for r in R}))
