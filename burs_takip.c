/*
 * ============================================================================
 * PROJE ADI    : Burs Odeme Takip Sistemi (Soru 19.55)
 * DERS         : Algoritma ve Programlama / C Programlama Donem Projesi
 * ACIKLAMA     :
 *   Bir kurum aylik burs verdigi ogrencilerin TC kimlik numarasi ve burs
 *   miktari bilgilerini "burs.txt" dosyasinda tutmaktadir. Elden odeme yapilan
 *   ogrencilerin bilgileri ise "verilen.txt" dosyasina kaydedilmektedir.
 *   Bu program, her iki dosyayi okuyarak burs odemesi yapilmayan ogrencileri
 *   tespit eder, bu ogrencileri ve burs miktarlarini "almayan.txt" dosyasina
 *   yazar ve dosyanin sonuna toplam alinmayan burs tutarini ekler.
 *
 * KULLANILAN YAPILAR:
 *   - struct (Ogrenci) ve dinamik dizi (malloc / realloc)
 *   - pointer (FILE *, fonksiyon parametreleri, pointer aritmetigi)
 *   - Dosya islemleri (fopen, fscanf, fprintf, fclose)
 *   - Karakter dizisi islemleri (strcmp)
 * ============================================================================
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <windows.h> /* Windows konsolunda UTF-8 Turkce karakter destegi icin */
#endif

/* TC kimlik numarasi 11 hane + '\0' sonlandirma karakteri = 12 bayt */
#define TC_UZUNLUK 12

/* Dosya adlari sabit olarak tanimlanmistir */
#define BURS_DOSYASI    "burs.txt"
#define VERILEN_DOSYASI "verilen.txt"
#define ALMAYAN_DOSYASI "almayan.txt"

/* Dinamik dizinin baslangic kapasitesi */
#define BASLANGIC_KAPASITE 16

/*
 * Ogrenci yapisi (struct):
 * Her bir ogrencinin TC kimlik numarasini ve burs miktarini bir arada tutar.
 */
typedef struct {
    char tc[TC_UZUNLUK]; /* Ogrencinin 11 haneli TC kimlik numarasi */
    double miktar;       /* Ogrencinin aylik burs miktari (TL) */
} Ogrenci;

/*
 * Fonksiyon: dosyadanOgrenciOku
 * Amac     : Verilen metin dosyasindan (TC miktar) ciftlerini okuyarak dinamik
 *            bir Ogrenci dizisine aktarir.
 * Parametreler:
 *   - dosyaAdi    : Okunacak dosyanin adi (orn. "burs.txt")
 *   - kayitSayisi : Okunan toplam kayit sayisinin yazilacagi int pointer
 * Donus Degeri:
 *   - Basariliysa malloc/realloc ile olusturulmus Ogrenci dizisinin baslangic
 *     adresi (pointer); dosya acilamaz veya bellek ayrilamazsa NULL.
 */
Ogrenci *dosyadanOgrenciOku(const char *dosyaAdi, int *kayitSayisi) {
    FILE *fp = fopen(dosyaAdi, "r"); /* Dosyayi okuma ("r") modunda ac */
    if (fp == NULL) {
        fprintf(stderr, "Hata: '%s' dosyasi acilamadi!\n", dosyaAdi);
        *kayitSayisi = 0;
        return NULL;
    }

    int kapasite = BASLANGIC_KAPASITE;
    int adet = 0;

    /* Dinamik Ogrenci dizisi icin bellek ayir */
    Ogrenci *liste = (Ogrenci *)malloc((size_t)kapasite * sizeof(Ogrenci));
    if (liste == NULL) {
        fprintf(stderr, "Hata: Bellek ayrilamadi (%s)!\n", dosyaAdi);
        fclose(fp);
        *kayitSayisi = 0;
        return NULL;
    }

    Ogrenci gecici; /* Dosyadan okunan her satirin gecici olarak tutulacagi degisken */

    /* Dosya sonuna (EOF) kadar TC ve burs miktari ciftlerini oku */
    while (fscanf(fp, "%11s %lf", gecici.tc, &gecici.miktar) == 2) {
        /* Dizi kapasitesi dolduysa kapasiteyi iki katina cikar */
        if (adet >= kapasite) {
            kapasite *= 2;
            Ogrenci *yeniListe = (Ogrenci *)realloc(liste, (size_t)kapasite * sizeof(Ogrenci));
            if (yeniListe == NULL) {
                fprintf(stderr, "Hata: Bellek genisletilemedi (%s)!\n", dosyaAdi);
                free(liste);
                fclose(fp);
                *kayitSayisi = 0;
                return NULL;
            }
            liste = yeniListe;
        }

        /* Pointer aritmetigi ile yeni kaydi dizinin siradaki elemanina yerlestir */
        *(liste + adet) = gecici;
        adet++;
    }

    fclose(fp);           /* Islem bitince dosyayi kapat */
    *kayitSayisi = adet;  /* Okunan kayit sayisini pointer uzerinden disari aktar */
    return liste;
}

/*
 * Fonksiyon: odemeYapildiMi
 * Amac     : Verilen bir TC kimlik numarasinin, odeme yapilan ogrenciler
 *            listesinde (verilenListesi) bulunup bulunmadigini kontrol eder.
 * Parametreler:
 *   - arananTC       : Kontrol edilecek TC kimlik numarasi (const char *)
 *   - verilenListesi : Odeme yapilan ogrencilerin dizisi (const Ogrenci *)
 *   - verilenSayisi  : Odeme yapilan ogrenci sayisi
 * Donus Degeri:
 *   - TC listede varsa 1 (odeme yapildi), yoksa 0 (odeme yapilmadi).
 */
int odemeYapildiMi(const char *arananTC, const Ogrenci *verilenListesi, int verilenSayisi) {
    /* Pointer aritmetigi ile dizinin basindan sonuna kadar ilerle */
    for (const Ogrenci *ptr = verilenListesi; ptr < verilenListesi + verilenSayisi; ptr++) {
        if (strcmp(ptr->tc, arananTC) == 0) {
            return 1; /* Eslesme bulundu: bu ogrenci bursunu almistir */
        }
    }
    return 0; /* Liste sonuna kadar eslesme bulunamadi: bursunu almamistir */
}

/*
 * Fonksiyon: almayanlariBul
 * Amac     : bursListesi icinde yer alip verilenListesi icinde yer almayan
 *            ogrencileri tespit eder ve dinamik bir dizide toplar.
 * Parametreler:
 *   - bursListesi     : Tum burslu ogrencilerin dizisi
 *   - bursSayisi      : Tum burslu ogrenci sayisi
 *   - verilenListesi  : Bursunu alan ogrencilerin dizisi
 *   - verilenSayisi   : Bursunu alan ogrenci sayisi
 *   - almayanSayisi   : Bulunan almayan ogrenci sayisinin yazilacagi int pointer
 *   - toplamAlinmayan : Toplam alinmayan burs tutarinin yazilacagi double pointer
 * Donus Degeri:
 *   - Almayan ogrencileri iceren dinamik Ogrenci dizisinin adresi (pointer);
 *     bellek hatasi olursa NULL.
 */
Ogrenci *almayanlariBul(const Ogrenci *bursListesi, int bursSayisi,
                        const Ogrenci *verilenListesi, int verilenSayisi,
                        int *almayanSayisi, double *toplamAlinmayan) {
    /* En kotu ihtimalle hicbir ogrenci odeme almamis olabilir (bursSayisi kadar yer ayir) */
    size_t ayir = (bursSayisi > 0) ? (size_t)bursSayisi : 1;
    Ogrenci *almayanListesi = (Ogrenci *)malloc(ayir * sizeof(Ogrenci));
    if (almayanListesi == NULL) {
        fprintf(stderr, "Hata: Almayan listesi icin bellek ayrilamadi!\n");
        *almayanSayisi = 0;
        *toplamAlinmayan = 0.0;
        return NULL;
    }

    int sayac = 0;
    double toplam = 0.0;

    /* Pointer kullanarak tum burslu ogrencileri sirayla incele */
    for (const Ogrenci *p = bursListesi; p < bursListesi + bursSayisi; p++) {
        /* Eger ogrenci verilen.txt listesinde yoksa almayanlara ekle */
        if (!odemeYapildiMi(p->tc, verilenListesi, verilenSayisi)) {
            *(almayanListesi + sayac) = *p;
            toplam += p->miktar; /* Alinmayan burs miktarini toplama ekle */
            sayac++;
        }
    }

    /* Sonuclari pointer parametreleri uzerinden cagiran fonksiyona aktar */
    *almayanSayisi = sayac;
    *toplamAlinmayan = toplam;
    return almayanListesi;
}

/*
 * Fonksiyon: almayanlariDosyayaYaz
 * Amac     : Burs odemesi yapilmayan ogrencileri ve toplam alinmayan burs
 *            tutarini "almayan.txt" dosyasina kitap ornegine uygun bicimde yazar.
 * Parametreler:
 *   - dosyaAdi        : Yazilacak dosyanin adi (orn. "almayan.txt")
 *   - almayanListesi  : Almayan ogrencilerin dizisi
 *   - almayanSayisi   : Almayan ogrenci sayisi
 *   - toplamAlinmayan : Alinmayan toplam burs tutari
 * Donus Degeri:
 *   - Basariliysa 1, dosya acilamazsa 0.
 */
int almayanlariDosyayaYaz(const char *dosyaAdi, const Ogrenci *almayanListesi,
                          int almayanSayisi, double toplamAlinmayan) {
    FILE *fp = fopen(dosyaAdi, "w"); /* Dosyayi yazma ("w") modunda ac */
    if (fp == NULL) {
        fprintf(stderr, "Hata: '%s' dosyasi olusturulamadi!\n", dosyaAdi);
        return 0;
    }

    /* Her bir almayan ogrenciyi "TC MIKTAR" biciminde dosyaya yaz */
    for (const Ogrenci *p = almayanListesi; p < almayanListesi + almayanSayisi; p++) {
        fprintf(fp, "%s %.2f\n", p->tc, p->miktar);
    }

    /* Dosyanin sonuna toplam alinmayan burs tutarini ekle */
    fprintf(fp, "Toplam    : %.2f TL\n", toplamAlinmayan);

    fclose(fp); /* Dosyayi guvenle kapat */
    return 1;
}

/*
 * Fonksiyon: konsolaOzetYazdir
 * Amac     : Program ciktisini ve ozet bilgileri ekranda (konsolda) gosterir.
 */
void konsolaOzetYazdir(int bursSayisi, int verilenSayisi,
                       const Ogrenci *almayanListesi, int almayanSayisi,
                       double toplamAlinmayan) {
    printf("==================================================\n");
    printf("        BURS ODEME TAKIP PROGRAMI (19.55)         \n");
    printf("==================================================\n");
    printf("burs.txt icinden okunan ogrenci sayisi    : %d\n", bursSayisi);
    printf("verilen.txt icinden okunan ogrenci sayisi : %d\n", verilenSayisi);
    printf("Odeme yapilmayan ogrenci sayisi           : %d\n", almayanSayisi);
    printf("--------------------------------------------------\n");
    printf("Bursunu Almayan Ogrenciler:\n");

    if (almayanSayisi == 0) {
        printf("  Tum ogrencilere burs odemesi yapilmistir.\n");
    } else {
        for (const Ogrenci *p = almayanListesi; p < almayanListesi + almayanSayisi; p++) {
            printf("  %s  %8.2f TL\n", p->tc, p->miktar);
        }
    }

    printf("--------------------------------------------------\n");
    printf("Toplam Alinmayan Burs : %.2f TL\n", toplamAlinmayan);
    printf("Sonuclar '%s' dosyasina basariyla kaydedildi.\n", ALMAYAN_DOSYASI);
    printf("==================================================\n");
}

/*
 * Fonksiyon: main
 * Amac     : Programin giris noktasidir. Dosyalari okur, karsilastirma yapar,
 *            sonucu hem dosyaya hem ekrana yazar ve ayrilan bellekleri serbest birakir.
 */
int main(void) {
#ifdef _WIN32
    /* Windows konsolunda UTF-8 cikti destegi */
    SetConsoleOutputCP(65001);
#endif

    int bursSayisi = 0;
    int verilenSayisi = 0;
    int almayanSayisi = 0;
    double toplamAlinmayan = 0.0;

    /* 1. Adim: burs.txt dosyasini oku */
    Ogrenci *bursListesi = dosyadanOgrenciOku(BURS_DOSYASI, &bursSayisi);
    if (bursListesi == NULL) {
        printf("Program sonlandirildi. Lutfen '%s' dosyasinin programla ayni klasorde oldugunu kontrol edin.\n",
               BURS_DOSYASI);
        return 1;
    }

    /* 2. Adim: verilen.txt dosyasini oku */
    Ogrenci *verilenListesi = dosyadanOgrenciOku(VERILEN_DOSYASI, &verilenSayisi);
    if (verilenListesi == NULL) {
        free(bursListesi); /* Hata durumunda onceki bellegi serbest birak */
        printf("Program sonlandirildi. Lutfen '%s' dosyasinin programla ayni klasorde oldugunu kontrol edin.\n",
               VERILEN_DOSYASI);
        return 1;
    }

    /* 3. Adim: Bursunu almayan ogrencileri ve toplam tutari hesapla */
    Ogrenci *almayanListesi = almayanlariBul(bursListesi, bursSayisi,
                                             verilenListesi, verilenSayisi,
                                             &almayanSayisi, &toplamAlinmayan);
    if (almayanListesi == NULL) {
        free(bursListesi);
        free(verilenListesi);
        return 1;
    }

    /* 4. Adim: Sonuclari almayan.txt dosyasina yaz */
    if (!almayanlariDosyayaYaz(ALMAYAN_DOSYASI, almayanListesi, almayanSayisi, toplamAlinmayan)) {
        free(bursListesi);
        free(verilenListesi);
        free(almayanListesi);
        return 1;
    }

    /* 5. Adim: Konsola ozet raporu yazdir */
    konsolaOzetYazdir(bursSayisi, verilenSayisi, almayanListesi, almayanSayisi, toplamAlinmayan);

    /* 6. Adim: Dinamik olarak ayrilan tum bellek alanlarini serbest birak */
    free(bursListesi);
    free(verilenListesi);
    free(almayanListesi);

    return 0;
}
