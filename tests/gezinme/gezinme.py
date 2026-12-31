"""Beş Kesit + ana sayfa: ortak gezinme uçtan uca (telefon boyutu, altısı tek adres altında).
Yerelde: python3 tests/gezinme/gezinme.py <altı deponun yan yana durduğu klasör>
Beklentiler: 1) her uygulamada "‹ Kesit" ana sayfaya döner, 2) alt menünün ilk adı uygulamanın adıdır, 3) her derste Önceki/Sonraki
aynı biçimdedir, 4) ana sayfadaki "Devam et" son dersi açar, son çalışılan üsttedir, 5) ana sayfa ve açılmış uygulama çevrimdışı açılır,
6) hiçbir ekranda yatay taşma ve sayfa hatası yok, 7) "İçeriğe geç" dersten çıkarmaz, odağı içeriğe taşır."""
import functools, http.server, os, re, sys, tempfile, threading
from playwright.sync_api import sync_playwright

KOK = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '..')
UYG = [  # yol, depo, alt menü adı, ilk / orta / son ders adresi, özet anahtarı
    ('sql', 'kesit-sql', 'SQL', '#ders-select', '#ders-where', 'sql'),
    ('powerbi', 'kesit-powerbi', 'Power BI', '#ders-arayuz', '#ders-calculate', 'pbi'),
    ('python', 'kesit-python', 'Python', '#/lesson/ilk-program', '#/lesson/kosullar', 'python'),
    ('excel', 'kesit-excel', 'Excel', '#ders/m1-d2', '#ders/m2-d1', 'excel'),
    ('istatistik', 'kesit-istatistik', 'İstatistik', '#lesson/s02', '#lesson/s10', 'istatistik'),
]
CANLI = 'https://kesit.ysfdurak.com/'
hata = []


def kontrol(kosul, ad):
    if not kosul: hata.append(ad); print('  KIRMIZI', ad)


class Sunucu(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def main():
    d = tempfile.mkdtemp()
    ana = os.path.join(KOK, 'ysfdurak.github.io')
    for f in os.listdir(ana):
        if f != '.git': os.symlink(os.path.join(ana, f), os.path.join(d, f))
    for yol, depo, *_ in UYG: os.symlink(os.path.join(KOK, depo), os.path.join(d, yol))
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Sunucu, directory=d))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    A = f'http://localhost:{s.server_port}/'  # Python service worker'ı 127.0.0.1'de kurmaz
    # Ortak dosya beş depoda aynı mı (Power BI'da tek pakete gömülü; imza satırı aranır)
    ortak = {depo: open(os.path.join(KOK, depo, p), encoding='utf-8').read() for depo, p in
             [('kesit-sql', 'ortak-gezinme.js'), ('kesit-python', 'ortak-gezinme.js'), ('kesit-excel', 'docs/ortak-gezinme.js'), ('kesit-istatistik', 'docs/ortak-gezinme.js')]}
    kontrol(len(set(ortak.values())) == 1, 'ortak-gezinme.js depolarda farklı')
    kontrol('KESIT_GEZINME' in open(os.path.join(KOK, 'kesit-powerbi', 'kesit.js'), encoding='utf-8').read(), 'Power BI paketinde ortak gezinme yok')
    with sync_playwright() as pw:
        b = pw.chromium.launch(**({'executable_path': os.environ['KROM']} if os.environ.get('KROM') else {}))
        c = b.new_context(viewport={'width': 360, 'height': 740}, is_mobile=True, has_touch=True, locale='tr-TR')
        p = c.new_page(); p.set_default_timeout(20000)
        p.on('pageerror', lambda e: hata.append('sayfa hatası: ' + p.url + ' ' + str(e)[:160]))
        # Uygulamalar ana sayfaya canlı adresle bağlanır; testte aynı yol yerelde açılır
        c.route(CANLI + '**', lambda r: r.fulfill(status=302, headers={'Location': A + r.request.url[len(CANLI):]}))
        c.route(re.compile(r'https://olcum\.'), lambda r: r.abort())
        tasma = lambda ad: kontrol(p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), 'yatay taşma: ' + ad)
        resim = os.environ.get('RESIM')
        cek = lambda ad, **k: resim and p.screenshot(path=os.path.join(resim, ad + '.png'), **k)
        p.goto(A); p.wait_for_load_state('networkidle')
        kontrol(p.locator('.hero').is_visible(), 'ilk gelen tanıtımı görmüyor'); kontrol(p.locator('.app.devam').count() == 0, 'ilk gelende Devam et var')
        kontrol(p.locator('.app .go').first.inner_text() == "SQL'e başla →", 'ilk gelende kart sırası/metni'); tasma('ana sayfa (ilk)'); cek('ana_ilk')
        # Uygulamaya bakıp ders açmayan kişiye "Devam et" gösterilmez
        for yol, *_ in UYG: p.goto(A + yol + '/'); p.locator('header .kesit-don').wait_for(); p.wait_for_timeout(1200)
        p.goto(A); kontrol(p.locator('.app.devam').count() == 0 and p.locator('.hero').is_visible(), 'ders açmayana Devam et: ' + ', '.join(p.locator('.app.devam h3').all_inner_texts()))
        # Kısa düzende hiç açılmamış uygulamanın kartı boş kalmaz (26 Aralık 2026: telefona yüklenince Excel ve İstatistik'te yalnız ad görünüyordu)
        p.evaluate("localStorage.setItem('kesit.son.sql', JSON.stringify({ad:'Deneme', adres:'#ders-select'}))"); p.reload()
        gorunen = p.locator('.app p:visible').count()
        kontrol(not p.locator('.hero').is_visible() and gorunen == 4 and not p.locator('.app[data-k="sql"] p').is_visible(), f'dönen ana sayfada tanıtımı görünen kart {gorunen}/4'); tasma('ana sayfa (dönen, tek uygulama)')
        p.evaluate("localStorage.removeItem('kesit.son.sql')")
        for yol, depo, ad, ilk, orta, k in UYG:
            print(yol)
            p.goto(A + yol + '/' + ('docs/' if yol in ('excel', 'istatistik') else '') + ilk); g = p.locator('main .ders-gecis'); g.wait_for(state='attached')
            p.wait_for_timeout(600)
            baslik = p.locator('main h1').first.inner_text()
            alt = p.locator('#tabbar span, .mobile-tabs span').all_inner_texts()
            kontrol(alt == [ad, 'Yolum', 'Dersler', 'Pratik', 'Menü'], f'{yol}: alt menü {alt}')
            kontrol(g.count() == 1 and g.locator('small').all_inner_texts() == ['← Önceki', 'Sonraki →'], f'{yol}: ders geçişi {g.locator("small").all_inner_texts()}')
            # checkVisibility: kapalı <details> içindeki düğmenin offsetParent'ı vardır ama ekranda yoktur (KIS-02 sonrası yanlış alarm)
            kontrol(p.evaluate("()=>{const g=document.querySelector('main .ders-gecis').getBoundingClientRect(),t=[...document.querySelectorAll('main .btn')].filter(e=>e.offsetParent&&e.checkVisibility()&&!e.closest('.ders-gecis,.lfoot')).map(e=>e.getBoundingClientRect().bottom);return Math.max(...t)<=g.bottom+1}"), f'{yol}: ders geçişi dersin sonunda değil')
            don = p.locator('header .kesit-don'); kutu = don.bounding_box()
            kontrol(kutu and kutu['height'] >= 44 and kutu['x'] < 30, f'{yol}: ‹ Kesit düğmesi {kutu}')
            tasma(yol + ' ders'); cek(yol + '_ders'); g.scroll_into_view_if_needed(); cek(yol + '_gecis')
            # "İçeriğe geç" (31 Aralık 2026): klavyeyle basınca dört uygulama dersten ana sayfaya atıyordu
            gec = p.locator('a[href="#main"]').first; adres = p.url; gec.focus(); p.keyboard.press('Enter'); p.wait_for_timeout(700)
            kontrol(p.locator('main h1').first.inner_text() == baslik and p.url == adres, f'{yol}: "İçeriğe geç" dersten çıkardı: {p.url}')
            kontrol(p.evaluate("()=>document.activeElement&&document.activeElement.id==='main'"), f'{yol}: "İçeriğe geç" odağı içeriğe taşımadı')
            if p.url != adres: p.goto(adres); p.locator('main .ders-gecis').wait_for(state='attached'); p.wait_for_timeout(600)
            g.locator('.ileri').click(); p.wait_for_timeout(700)
            kontrol(p.locator('main h1').first.inner_text() != baslik, f'{yol}: Sonraki başka ders açmadı')
            p.locator('main .ders-gecis .geri').click(); p.wait_for_timeout(700)
            kontrol(p.locator('main h1').first.inner_text() == baslik, f'{yol}: Önceki geri dönmedi')
            p.goto(p.url.split('#')[0] + orta); p.reload(); p.locator('main .ders-gecis').wait_for(state='attached'); p.wait_for_timeout(600)
            sonad = p.locator('main h1').first.inner_text()
            p.locator('header .kesit-don').click(); p.wait_for_url(A); p.wait_for_timeout(400)
            kart = p.locator(f'.app[data-k="{k}"]')
            kontrol(p.locator('.app').first.get_attribute('data-k') == k, f'{yol}: son çalışılan üstte değil')
            kontrol(kart.locator('.son').is_visible() and sonad in kart.locator('.son').inner_text(), f'{yol}: kartta son ders yok: {kart.inner_text()!r} / {sonad!r}')
            kart.locator('.go').click(); p.wait_for_timeout(1200); p.locator('main .ders-gecis').wait_for(state='attached')
            kontrol(p.locator('main h1').first.inner_text() == sonad, f'{yol}: Devam et dersi açmadı: ' + p.url)
            p.locator('header .kesit-don').click(); p.wait_for_url(A)
        kontrol(not p.locator('.hero').is_visible(), 'dönen kullanıcıda tanıtım duruyor'); tasma('ana sayfa (dönen)'); cek('ana_donen', full_page=True)
        # Kartın kalanı uygulamanın ana sayfasını açar
        p.locator('.app[data-k="excel"] h3 a').click(); p.wait_for_url(re.compile('/excel/')); p.wait_for_timeout(1500); kontrol('#ders' not in p.url, 'kart uygulama ana sayfasını açmıyor: ' + p.url)
        kontrol(p.locator('main .continue b').inner_text() in p.evaluate("JSON.parse(localStorage.getItem('kesit.son.excel')||'{\"ad\":\"\"}').ad"), 'Excel ana sayfası ile kart farklı ders söylüyor')
        # Son ders bittiyse kart sıradaki dersi açar (kayıt ana sayfada değiştirilir: uygulama açıkken yazsaydık çıkışta eskisi üstüne yazılırdı)
        for yol, anahtar, js, sonraki in [('sql', 'sqlpatika.v1', "d.done.where=1", None), ('powerbi', 'pbipatika.v1', "d.done.calculate=true", None), ('python', None, "(d.read=d.read||{}).kosullar=true", None),
                                          ('excel', 'kesit-excel-v1', "d.dersler['m2-d1']={a:{},t:1}", '#ders/m2-d2'), ('istatistik', None, "[0,1,2].forEach(i=>d.answers['s10-'+i]=true)", '#lesson/s11')]:
            k = next(u[5] for u in UYG if u[0] == yol); p.goto(A)
            once = p.evaluate("k=>JSON.parse(localStorage.getItem('kesit.son.'+k)).adres", k)
            anahtar = anahtar or p.evaluate("y=>Object.keys(localStorage).find(k=>{try{const v=JSON.parse(localStorage[k]);return y==='python'?v&&v.pilot&&v.last==='kosullar':v&&v.answers&&v.last==='s10'}catch(e){return false}})", yol)
            p.evaluate("([a,js])=>{const d=JSON.parse(localStorage.getItem(a));new Function('d',js)(d);localStorage.setItem(a,JSON.stringify(d))}", [anahtar, js])
            p.goto(A + yol + '/' + ('docs/' if yol in ('excel', 'istatistik') else '')); p.locator('header .kesit-don').wait_for(); p.wait_for_timeout(1500); p.goto(A); p.wait_for_timeout(300)
            kart = p.locator(f'.app[data-k="{k}"]'); href = kart.locator('.go').get_attribute('href')
            kontrol('Sıradaki ders' in kart.inner_text() and not href.split('@')[0].endswith(once.split('@')[0]) and (not sonraki or href.endswith(sonraki)), f'{yol}: biten dersten sonra kart {href} · {kart.inner_text()!r}')
        # Bozuk kayıt sayfayı bozmaz, adres dışarı götüremez
        p.goto(A); p.evaluate("""()=>{localStorage.setItem('kesit.son.sql','{bozuk');localStorage.setItem('kesit.son.python',JSON.stringify({ad:'<img src=x onerror=alert(1)>',adres:'https://kotu.example',t:1}));localStorage.setItem('kesit.son.pbi',JSON.stringify({ad:'<b>x</b>'.repeat(30),adres:'#ders-calculate',t:9e15}))}"""); p.reload()
        kontrol(p.locator('.app[data-k="python"] .go').get_attribute('href') == '/python/', 'yabancı adres kabul edildi'); kontrol(p.locator('.son b, .son img').count() == 0, 'ders adı HTML olarak basıldı'); tasma('uzun ders adı')
        # Çevrimdışı: ana sayfa ve açılmış uygulama açılır; hiç açılmamışsa açıklama çıkar
        p.wait_for_timeout(2500); s.shutdown(); s.server_close()
        p.goto(A); kontrol(p.locator('.app').count() == 5, 'ana sayfa çevrimdışı açılmadı')
        for yol, *_ in UYG:
            p.goto(A + yol + '/'); p.wait_for_timeout(2500); kontrol('henüz bu cihazda yok' not in p.content() and p.locator('.mobile-tabs, #tabbar').count() == 1, f'{yol}: çevrimdışı açılmadı ' + p.url)
        b.close()
    print('Gezinme:', 'TEMİZ' if not hata else f'{len(hata)} bulgu'); [print(' -', h) for h in hata]
    sys.exit(1 if hata else 0)


main()
