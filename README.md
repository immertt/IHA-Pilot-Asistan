# İHA Pilot Asistanı

Büyük dil modeli (LLM) tabanlı, doğal dil komutlarıyla kontrol edilen bir İHA pilot asistanı.
Basit bir Python simülasyonu üzerinde çalışır; pilotun doğal dilde verdiği komutları Gemini
API'nin tool-calling özelliğiyle yorumlar, deterministik bir güvenlik katmanından geçirir ve
yalnızca onaylanan araç fonksiyonlarını çalıştırır.

**Milli Teknoloji Akademisi — İleri Seviye Yapay Zeka Programı Bitirme Projesi**

---

## Temel Özellikler

**Minimum kapsam**
- Simülasyon durumu takibi (konum, irtifa, batarya, uçuş modu)
- 5 araç fonksiyonu: `get_telemetry`, `takeoff`, `land`, `return_to_home`, `go_to`
- Doğal dil arayüzü (komut satırı ve web)
- İki katmanlı güvenlik: politika kuralları (validator) + fiziksel tutarlılık (engine)
- Her komutun JSON Lines formatında kalıcı kaydı

**Özgün katkılar**
- **Çok adımlı görev planlama** — tek komutta birden fazla görevin sıralı yürütülmesi
- **Web arayüzü** — canlı telemetri paneli ve renk kodlu komut geçmişi
- **Batarya bazlı eve dönüş önerisi** — proaktif, öneri niteliğinde uyarı
- **Sesli komut desteği** — tarayıcının Web Speech API'si ile (tr-TR)
- **Kural tabanlı red açıklaması** — LLM'siz, deterministik güvenlik gerekçelendirmesi
- **Konuşma hafızası** — oturum boyunca bağlam takibi

---

## Hızlı Başlangıç

### 1. Gereksinimler
- Python 3.10 veya üzeri
- Google AI Studio API anahtarı ([aistudio.google.com](https://aistudio.google.com))
- Sesli komut için: Chrome veya Edge tarayıcı

### 2. Kurulum

```bash
# Sanal ortam oluştur ve aktive et
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
# Windows (Command Prompt)
venv\Scripts\activate.bat
# macOS / Linux
source venv/bin/activate

# Bağımlılıkları kur
python -m pip install -r requirements.txt
```

> **Not (Windows/PowerShell):** `Activate.ps1` çalıştırılamazsa, aynı terminalde önce
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` komutunu çalıştırın.

### 3. API anahtarı

Proje kökünde `.env` adında bir dosya oluşturun:

```
GEMINI_API_KEY=buraya_kendi_anahtarınız
GEMINI_MODEL=gemini-2.5-flash
```

> `.env` dosyası `.gitignore` içinde tanımlıdır ve sürüm kontrolüne dahil edilmez.

### 4. Çalıştırma

**Komut satırı arayüzü:**
```bash
python cli.py
```

**Web arayüzü:**
```bash
python web/app.py
```
Ardından tarayıcıda `http://127.0.0.1:5000` adresini açın.

Ayrıntılı kullanım için [KULLANIM.md](KULLANIM.md) dosyasına bakın.

---

## Proje Yapısı

```
IHAPilotAsistan/
├── simulation/          # Aracın durumu ve fiziksel tutarlılık kuralları
│   ├── state.py         #   SimulationState veri yapısı, FlightMode
│   └── engine.py        #   SimulationEngine: araç fonksiyonları
├── safety/              # Deterministik güvenlik katmanı
│   ├── validator.py     #   Kural tabanlı doğrulama ve red açıklamaları
│   └── battery_advisor.py  # Batarya bazlı eve dönüş önerisi
├── tools/
│   └── schemas.py       # LLM'e sunulan araç tanımları (JSON şema)
├── agent/
│   ├── llm_client.py    # Gemini API entegrasyonu, yanıt yorumlama
│   └── orchestrator.py  # Tüm katmanları bağlayan ana akış
├── logging_/
│   └── logger.py        # JSON Lines formatında kayıt
├── web/                 # Flask tabanlı web arayüzü
│   ├── app.py
│   ├── templates/index.html
│   └── static/style.css
├── tests/
│   ├── test_engine_manual.py   # Motor için 14 senaryo (LLM'siz)
│   └── test_end_to_end.py      # Uçtan uca 25 komut (gerçek LLM)
├── logs/
│   └── command_log.jsonl       # Çalışma zamanı kayıtları
├── cli.py               # Komut satırı arayüzü
├── requirements.txt
└── README.md
```

---

## Mimari

Sistem beş katmandan oluşur. Temel tasarım ilkesi: **LLM, simülasyonun gerçek durumuna asla
doğrudan erişemez.** LLM yalnızca hangi aracı hangi parametreyle çağırmak istediğini önerir;
bu öneri, LLM'den tamamen bağımsız deterministik bir güvenlik katmanından geçmeden hiçbir
gerçek işlem yapılmaz.

```
Pilot komutu (cli.py / web)
        ↓
LLM görev yorumlama (agent/llm_client.py)
        ↓
Güvenlik & doğrulama (safety/validator.py)  ──red──> sebep bildirilir
        ↓
Araç + simülasyon (simulation/engine.py)
        ↓
Sonuç / telemetri → pilota bildirilir

Her karar noktası logging_/logger.py'a kaydedilir.
```

---

## Testler

```bash
# Simülasyon motoru, LLM devre dışı (14 senaryo)
python tests/test_engine_manual.py

# Uçtan uca, gerçek LLM ile (25 komut)
python tests/test_end_to_end.py
```

> `test_end_to_end.py` gerçek API çağrıları yapar; geçerli bir `GEMINI_API_KEY` gerektirir.

---

## Bilinen Sınırlamalar

- Uzun ve çelişkili göreceli komut zincirlerinde (ardışık "X metre yüksel/alçal") tutarlılık
  azalabilir; sistem her turda güncel telemetriye dayanır, adanmış bir durum takip mekanizması
  kullanmaz.
- Sesli komut yalnızca Chrome ve Edge tarayıcılarında çalışır (Firefox Web Speech API'yi
  varsayılan olarak desteklemez).
- Batarya tüketim modeli, mesafe veya süreye değil aksiyon sayısına bağlı olarak
  sadeleştirilmiştir (bilinçli tasarım tercihi).
- Simülasyon durumu bellekte tutulur; sunucu yeniden başlatıldığında sıfırlanır.

---

## Lisans ve Kullanım

Bu proje, eğitim amaçlı bir bitirme projesidir. Gerçek bir uçuş kontrol yazılımı değildir ve
gerçek İHA sistemlerinde kullanılmak üzere tasarlanmamıştır.
