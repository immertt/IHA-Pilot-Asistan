# Kullanım Kılavuzu

Bu belge, İHA Pilot Asistanı'nın tüm özelliklerinin nasıl kullanılacağını örneklerle açıklar.
Kurulum adımları için [README.md](README.md) dosyasına bakın.

---

## İçindekiler

1. [Komut Satırı Arayüzü (CLI)](#1-komut-satırı-arayüzü-cli)
2. [Web Arayüzü](#2-web-arayüzü)
3. [Komut Türleri ve Örnekler](#3-komut-türleri-ve-örnekler)
4. [Özel Komutlar](#4-özel-komutlar)
5. [Güvenlik Kuralları](#5-güvenlik-kuralları)
6. [Logların Okunması](#6-logların-okunması)
7. [Sık Karşılaşılan Sorunlar](#7-sık-karşılaşılan-sorunlar)

---

## 1. Komut Satırı Arayüzü (CLI)

```bash
python cli.py
```

Açılışta şu satırı görürsünüz:

```
İHA Pilot Asistanı — çıkmak için 'q', hafızayı sıfırlamak için 'sıfırla' yaz

Komut>
```

Komutunuzu yazıp Enter'a basın. Sistem, komutu işlerken her adımı gösterir:

```
Komut> 40 metreye kalk
  [1/8] takeoff -> 40 metreye kalkış tamamlandı.
  [2/8] Tamamlandı: 40 metreye kalkış tamamlandı. Mevcut durum: (0.0, 0.0)
        konumunda, 40 metre irtifada, batarya %99.5, havada.
```

`[1/8]`, `[2/8]` gibi ifadeler, çok adımlı planlama döngüsündeki adım numarasını gösterir.
Sistem en fazla 8 adım çalışır (sonsuz döngü koruması).

**CLI'dan çıkış:** `q`, `quit` veya `exit`

---

## 2. Web Arayüzü

```bash
python web/app.py
```

Tarayıcıda `http://127.0.0.1:5000` adresini açın.

### Arayüz bölümleri

| Bölüm | Açıklama |
|---|---|
| **Telemetri paneli** | Uçuş modu, irtifa, konum ve batarya seviyesini canlı gösterir. Batarya %20'nin altına düştüğünde gösterge amber renge döner. |
| **Komut Ver** | Yazılı komut girişi ve mikrofon butonu (sesli komut). |
| **Komut Geçmişi** | Verilen komutlar ve sonuçları. Başarılı komutlar camgöbeği, reddedilenler amber kenarlıkla işaretlenir. |
| **Yeni Oturum** | Konuşma hafızasını ve simülasyon durumunu birlikte sıfırlar. |

### Sesli komut kullanımı

1. Mikrofon (🎤) butonuna tıklayın
2. Tarayıcı ilk kullanımda mikrofon izni isteyecektir — "İzin Ver" seçin
3. Buton camgöbeği renginde yanıp sönmeye başlar, altında "Dinliyorum..." yazar
4. Komutunuzu söyleyin
5. Algılanan metin komut kutusuna yazılır ve otomatik gönderilir

> **Not:** Sesli komut yalnızca Chrome ve Edge tarayıcılarında çalışır.
> Firefox kullanıyorsanız mikrofon butonu devre dışı görünür.

Sistem, düzgün komutların yanı sıra günlük konuşma dilini de anlayabilir:
- *"Hadi bakalım şimdi kırk metreye çıkalım"* → kalkış komutu olarak yorumlanır
- *"Şu an ne yapıyorsun, biraz anlatıver bakayım"* → telemetri sorgusu olarak yorumlanır

### "Neden reddedildi?" butonu

Bir komut güvenlik katmanı tarafından reddedildiğinde, geçmişteki kaydın altında bu buton
belirir. Tıkladığınızda sistem, hangi kuralın neden uygulandığını ayrıntılı olarak açıklar.
Bu açıklama tamamen kod tabanlıdır; LLM'e danışılmaz.

---

## 3. Komut Türleri ve Örnekler

### Telemetri sorgulama
```
şu an durumun ne
neredesin
bataryan yüzde kaç
havada mısın
```

### Kalkış
```
50 metreye kalk
40 metreye kalkış yap
havalan 30 metreye
```

### İniş
```
iniş yap
in
yere in
```

### Belirli noktaya gitme
```
(50, 20) noktasına 30 metre irtifada git
100, 50 koordinatlarına 25 metrede uç
```

### Eve dönüş
```
eve dön
başlangıç noktasına git
```

### Çok adımlı komutlar (özgün katkı)

Tek bir komutta birden fazla görev tanımlayabilirsiniz; sistem bunları sırayla yürütür:

```
30 metreye kalk, sonra (50,20) noktasına git, durumu bildir ve eve dön
kalk 40 metreye, biraz bekle, sonra in
20 metreye çık, batarya durumunu söyle, ardından eve dön
```

### Konuşma hafızasını kullanan sorular (özgün katkı)

Sistem, oturum boyunca verilen komutları hatırlar:

```
az önce ne yaptım
kaç metreye çıkmıştım
daha önce sana hangi komutları verdim
```

---

## 4. Özel Komutlar

Bu komutlar LLM'e gönderilmez; doğrudan sistem tarafından işlenir (API maliyeti oluşturmaz).

| Komut | Arayüz | İşlev |
|---|---|---|
| `neden`, `niye`, `açıkla`, `neden reddedildi` | CLI ve Web | Son reddedilen komutun ayrıntılı gerekçesini gösterir |
| `sıfırla`, `reset` | CLI | Konuşma hafızasını ve simülasyon durumunu temizler |
| "Yeni Oturum" butonu | Web | Aynı işlevi görsel olarak sunar |
| `q`, `quit`, `exit` | CLI | Programdan çıkar |

> **"neden" komutu hakkında:** Bu komut, "neden", "niye", "niçin", "sebep", "açıkla",
> "gerekçe" kelimelerinden herhangi birini içeren cümlelerde de çalışır. Örneğin
> *"niye reddedildi ya?"* veya *"bunun sebebi ne"* ifadeleri de tanınır.
> Ortada reddedilmiş bir komut yoksa, cümle normal bir komut olarak LLM'e iletilir.

---

## 5. Güvenlik Kuralları

Sistem iki bağımsız güvenlik katmanı kullanır.

### Katman 1 — Politika kuralları (`safety/validator.py`)

LLM'in önerdiği araç çağrısı, motora ulaşmadan önce denetlenir:

| Kural | Değer | Açıklama |
|---|---|---|
| `MAX_ALTITUDE` | 120.0 m | Güvenli görüş hattı (VLOS) ve hava sahası kısıtlamaları |
| `MIN_ALTITUDE` | 1.0 m | Zemin engelleri ve zemin etkisi riski |
| `MISSING_PARAMETER` | — | Zorunlu parametre eksikse varsayım yapılmaz |
| `INVALID_TYPE` | — | Parametre sayısal olmalıdır |
| `INVALID_COORDINATE` | — | x ve y geçerli sayısal değerler olmalıdır |
| `UNKNOWN_TOOL` | — | Yalnızca tanımlı araçlar çalıştırılabilir |

### Katman 2 — Fiziksel tutarlılık (`simulation/engine.py`)

Doğrulamadan geçen komutlar, motor katmanında fiziksel olarak da kontrol edilir:

- Havadayken tekrar kalkış yapılamaz
- Yerdeyken iniş komutu uygulanamaz
- Havada olmayan araç eve dönemez veya bir noktaya gidemez
- Batarya %10'un altındayken kalkış yapılamaz

**Örnek:** Araç yerdeyken "eve dön" komutu verilirse, doğrulama katmanı bunu onaylar
(parametresi olmayan güvenli bir işlemdir), ancak motor katmanı fiziksel olarak reddeder.

### Batarya uyarıları (`safety/battery_advisor.py`)

| Eşik | Davranış |
|---|---|
| %20 altı | `[uyarı] Batarya %X — eve dönüşü planlamanızı öneririm.` |
| %10 altı | `[kritik] Batarya %X — hemen eve dönüş yapmanızı öneririm.` |

Bu uyarılar **öneri niteliğindedir**; sistem hiçbir aracı otomatik çalıştırmaz, karar pilotta
kalır. Uyarı yalnızca araç havadayken gösterilir.

---

## 6. Logların Okunması

Tüm komutlar `logs/command_log.jsonl` dosyasına kaydedilir. Her satır bağımsız bir JSON
kaydıdır (JSON Lines formatı).

**Örnek kayıt:**
```json
{
  "timestamp": "2026-07-11T14:59:57",
  "step": 1,
  "command": "40 metreye kalk",
  "tool_name": "takeoff",
  "params": {"target_altitude": 40},
  "validation_reason": "Kalkış parametreleri güvenli sınırlar içinde.",
  "success": true,
  "result_message": "40 metreye kalkış tamamlandı."
}
```

**Alan açıklamaları:**

| Alan | Açıklama |
|---|---|
| `timestamp` | Komutun işlendiği an |
| `step` | Çok adımlı planlamadaki adım numarası |
| `command` | Kullanıcının verdiği ham komut |
| `tool_name` | LLM'in çağırmak istediği araç (`null` ise araç çağrılmadı) |
| `params` | Araca gönderilen parametreler |
| `validation_reason` | Güvenlik katmanının kararı ve gerekçesi |
| `success` | İşlemin başarılı olup olmadığı |
| `result_message` | Kullanıcıya döndürülen sonuç |

Kayıtları Python ile okumak için:
```python
import json

with open("logs/command_log.jsonl", encoding="utf-8") as f:
    for line in f:
        kayit = json.loads(line)
        print(kayit["command"], "->", kayit["result_message"])
```

---

## 7. Sık Karşılaşılan Sorunlar

### `ModuleNotFoundError: No module named 'flask'` (veya başka bir paket)
Sanal ortam aktif değil ya da paketler farklı bir Python sürümüne kurulmuş.
```bash
# Sanal ortamın aktif olduğundan emin olun (satır başında (venv) görünmeli)
python -m pip install -r requirements.txt
```
`pip install` yerine `python -m pip install` kullanmak, paketin doğru Python'a kurulmasını
garanti eder.

### `API key not valid` hatası
- `.env` dosyasındaki `GEMINI_API_KEY` değerinin doğru olduğundan emin olun
- Sistemde aynı isimde eski bir ortam değişkeni tanımlıysa `.env` geçersiz kalabilir;
  kontrol için: `echo $env:GEMINI_API_KEY` (PowerShell)

### `404 NOT_FOUND ... model is not found`
`.env` dosyasındaki `GEMINI_MODEL` değeri geçersiz. Hesabınızın erişebildiği modelleri
görmek için:
```bash
curl "https://generativelanguage.googleapis.com/v1beta/models?key=ANAHTARINIZ"
```

### `429 RESOURCE_EXHAUSTED`
API kota sınırına ulaşıldı. Sistem, dakikalık sınırlarda otomatik olarak bekleyip yeniden
dener. Günlük sınıra ulaşıldıysa kota sıfırlanana kadar beklemek veya farklı bir model
kullanmak gerekir.

### `getaddrinfo failed` / bağlantı hatası
Geçici bir ağ veya DNS sorunudur. İnternet bağlantınızı kontrol edip komutu tekrar deneyin.
Sistem bu hatada çökmez; hata mesajı gösterip çalışmaya devam eder.

### Sesli komut çalışmıyor
- Chrome veya Edge kullandığınızdan emin olun (Firefox desteklemiyor)
- Tarayıcının mikrofon iznini kontrol edin (adres çubuğundaki kilit ikonu → Site ayarları)
- Mikrofonunuzun sistem düzeyinde çalıştığını doğrulayın

### Sunucu yeniden başlatıldığı halde eski veriler görünüyor
Windows'ta Flask'ın hata ayıklama modu bazen alt süreci düzgün sonlandırmaz. Çalışan Python
süreçlerini kontrol edin:
```powershell
netstat -ano | findstr :5000
```
`LISTENING` durumunda bir kayıt varsa, ilgili süreci kapatın.
