# gazi-cproje-burstakip
Ebrar Şahin 26181616041
Ruveyda Zengin 26181616007
Göktuğ Beken Ardıç 26181617014

---

## Fonksiyon Bazlı Akış Şemaları (HyperFrames)

`burs_takip.c` içindeki 6 fonksiyonun her biri için [HyperFrames](https://hyperframes.heygen.com) (`hyperframes v0.10.84` + GSAP + ISO 5807 SVG sembolleri) kullanılarak ayrı ayrı animasyonlu akış şeması kompozisyonları oluşturulmuş ve `hyperframes snapshot` ile yüksek çözünürlüklü PNG çıktıları alınmıştır.

| # | Fonksiyon | Satırlar | HyperFrames Kompozisyonu | Görsel |
|---|---|---|---|---|
| 1 | `dosyadanOgrenciOku()` | 58–105 | [01_dosyadanOgrenciOku.html](akis_semalari/compositions/01_dosyadanOgrenciOku.html) | [01_dosyadanOgrenciOku.png](akis_semalari/renders/01_dosyadanOgrenciOku.png) |
| 2 | `odemeYapildiMi()` | 119–127 | [02_odemeYapildiMi.html](akis_semalari/compositions/02_odemeYapildiMi.html) | [02_odemeYapildiMi.png](akis_semalari/renders/02_odemeYapildiMi.png) |
| 3 | `almayanlariBul()` | 143–173 | [03_almayanlariBul.html](akis_semalari/compositions/03_almayanlariBul.html) | [03_almayanlariBul.png](akis_semalari/renders/03_almayanlariBul.png) |
| 4 | `almayanlariDosyayaYaz()` | 188–206 | [04_almayanlariDosyayaYaz.html](akis_semalari/compositions/04_almayanlariDosyayaYaz.html) | [04_almayanlariDosyayaYaz.png](akis_semalari/renders/04_almayanlariDosyayaYaz.png) |
| 5 | `konsolaOzetYazdir()` | 212–238 | [05_konsolaOzetYazdir.html](akis_semalari/compositions/05_konsolaOzetYazdir.html) | [05_konsolaOzetYazdir.png](akis_semalari/renders/05_konsolaOzetYazdir.png) |
| 6 | `main()` | 245–298 | [06_main.html](akis_semalari/compositions/06_main.html) | [06_main.png](akis_semalari/renders/06_main.png) |

Tüm kompozisyonları sırayla oynatan ana zaman çizelgesi: [akis_semalari/index.html](akis_semalari/index.html)

```bash
cd akis_semalari
npm run dev      # HyperFrames canlı önizleme (Studio)
npm run check    # Doğrulama
npm run render   # Tüm 6 fonksiyonu 30s MP4 video olarak render et
```

### 1. `dosyadanOgrenciOku()`
![dosyadanOgrenciOku Akış Şeması](akis_semalari/renders/01_dosyadanOgrenciOku.png)

### 2. `odemeYapildiMi()`
![odemeYapildiMi Akış Şeması](akis_semalari/renders/02_odemeYapildiMi.png)

### 3. `almayanlariBul()`
![almayanlariBul Akış Şeması](akis_semalari/renders/03_almayanlariBul.png)

### 4. `almayanlariDosyayaYaz()`
![almayanlariDosyayaYaz Akış Şeması](akis_semalari/renders/04_almayanlariDosyayaYaz.png)

### 5. `konsolaOzetYazdir()`
![konsolaOzetYazdir Akış Şeması](akis_semalari/renders/05_konsolaOzetYazdir.png)

### 6. `main()`
![main Akış Şeması](akis_semalari/renders/06_main.png)
