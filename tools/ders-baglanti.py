"""Ana sayfa, ders listelerine ve derslere doğrudan bağlanıyor mu; bağlanan her ders depoda var mı, yazılan ders sayısı listedeki kadar mı?

Kullanım: python3 tools/ders-baglanti.py <kardeş depoların yan yana durduğu klasör>
Neden: 28 Aralık 2026'da Search Console 752 Kesit adresinin 355'ini "keşfedildi, taranmadı" gösterdi; ana sayfa hiçbir ders
listesine bağlanmıyordu, bir ders dört adım ötedeydi."""
import os, re, sys

KOK = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '..')
ANA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')


def denetle(html, kok):
    hata = []
    for u in ('sql', 'powerbi', 'python', 'istatistik'):
        ders = os.path.join(kok, 'kesit-' + u, 'ders')
        if not re.search(rf'href="/{u}/ders/"', html):
            hata.append(f'ana sayfada /{u}/ders/ bağlantısı yok')
        bag = re.findall(rf'href="/{u}/ders/([^"/]+)/"', html)
        if len(bag) < 5: hata.append(f'{u}: ana sayfadan yalnız {len(bag)} derse bağlantı var')
        for b in bag:
            if not os.path.isfile(os.path.join(ders, b, 'index.html')): hata.append(f'{u}: {b} dersi depoda yok')
        m = re.search(rf'href="/{u}/ders/">[^<]*<small>([\d.]+) ders', html)
        var = sum(os.path.isfile(os.path.join(ders, x, 'index.html')) for x in os.listdir(ders)) if os.path.isdir(ders) else 0
        if not m or int(m[1].replace('.', '')) != var: hata.append(f'{u}: ana sayfada {m and m[1]} ders yazıyor, depoda {var} ders sayfası var')
    return hata


if __name__ == '__main__':
    h = denetle(open(ANA, encoding='utf-8').read(), KOK)
    print('Ders bağlantıları:', 'TEMİZ' if not h else f'{len(h)} bulgu'); [print(' -', x) for x in h]
    sys.exit(1 if h else 0)
