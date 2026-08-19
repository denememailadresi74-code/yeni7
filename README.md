# BERZAH SERVİSİ v2.0 — Mercü'l-Bahreyn

Astro Pro v9.2.4'ten ayrıştırılmış, **bağımsız hesap mikroservisi**.
FastAPI tabanlı; Render.com Web Service olarak dağıtılır. HTML/JS/AI katmanı
yoktur — bu servis yalnız **sayı ve yorum matrisi** üretir; mevcut Astro Pro
arayüzü ve AI sohbeti bunu JSON olarak tüketir (`/api/v1/ai-context`).

---

## İçerik envanteri

| Katman | Kaynak | Dosya |
|---|---|---|
| **BERZAH v2 kütle motoru** — m(P), barisentr, Φ alanı, KD/AD/Berzah (kararsız denge), mercekleme, 137.508° kurtarıcı, heksagram Hamming ikizleri, öz-modül spektrumu (surrogate p + BH-FDR), yorum matrisi | bu oturumun icadı | `app/engine_mass.py` |
| **Modül 66–74** — Kabz/Bast alanı+ekseni, Einstein–Rosen köprüleri, Olay Ufku/Boğaz, Kuramoto C, 528 Hz imza, LQC ρ/ρc, Kuantum Sıçrama takvimi, Tayy-i Mekân geçit pencereleri (S=0.45·bounce+0.30·C+0.25·ρ/ρc) | v9.2.4 `berzah.py` **AYNEN** | `app/kabzbast_v1.py` + adaptör `app/engine_kabzbast.py` |
| **16 deneme modülü** — KRN/Anti-KRN · Vahdet+H1-12 · Mizan/Sekîne/Berzah · Asabiyye (λ₂ Fiedler) · Arş Ekseni · Felek Saati · Ayna Ekseni · Devr-i Daim · Nokta-i Süveyda · Mizâc Pusulası · Vuslat Kapıları · İkbal Merdiveni · Sahib-Kırân · Nokta-i İcâbet · Nokta-i Noksan · Sevk-i Felek v2 | v9.2.4 CELL 2.8–2.30 matematiği | `app/modules_deneme.py` |
| **Kadim katman** — İsim Tecellîsi (ebced köprüsü + 1°/yıl progresyon) · Kadim Lab (Hyleg-etik, Tasyîr, Kırân-ı Ekber *gerçek efemerisle*, Mısır hudûdu, Dorotheus mütellet, İhtiyârât) · Hüviyet Mührü sentezi | CELL 2.13 / 2.28 / 2.18 | `app/modules_kadim.py` |
| **Human Design** — 64 kapı çarkı, design=88° güneş yayı, kanal-tabanlı Tip/Otorite/Tanım (v9.2 düzeltmesi korunur), profil, not-self tuzakları | v9.2.4 HD bloğu | `app/module_hd.py` |

## Web arayüzü

`/` adresinde tek dosyalık bir arayüz sunulur (`app/static/index.html`) — derleme
adımı, npm veya framework yok. Doğum verisi formu, ardından sonuçların tam dökümü.
İmza öğesi **Φ alan halkası**: zodyak üzerine potansiyel alan çizilir, yüksek alan
içeri çöker (Kara Delik kuyusu), itici (retro) kütleler dışarı sivrilir, Berzah
altın eşik olarak işaretlenir. 390px'e kadar yatay taşmasız test edildi.

## API

| Uç | İçerik |
|---|---|
| `GET /` | **web arayüzü** |
| `GET /api` | servis kartviziti (JSON) |
| `GET /healthz` | sağlık (Render health check) |
| `POST /api/v1/full` | **her şey** tek yanıtta |
| `POST /api/v1/berzah2` | yalnız v2 kütle motoru |
| `POST /api/v1/kabzbast` | yalnız 66–74 |
| `POST /api/v1/deneme` | 16 deneme modülü |
| `POST /api/v1/kadim` | İsim + Lab + Hüviyet |
| `POST /api/v1/hd` | Human Design |
| `POST /api/v1/ai-context` | AI sohbetine kompakt kanıt kartları |
| `GET /docs` | otomatik OpenAPI arayüzü |

**Örnek istek gövdesi:**
```json
{
  "name": "Danışan", "year": 1990, "month": 6, "day": 21,
  "hour": 14, "minute": 30, "lat": 40.80, "lng": 29.43,
  "tz_offset": 3, "sr_year": 2026,
  "isim": "İsa", "anne": "Fatma", "months": 18, "days": 365
}
```
`tz_offset` verilmezse `tz_name` (IANA) kullanılır; o da yoksa
timezonefinder lat/lng'den çözer.

## Render.com dağıtımı

**KRİTİK:** Repo kökündeki `.python-version` dosyası (`3.11.11`) silinmemeli.
Yoksa Render varsayılan Python 3.14'ü seçer, pydantic-core hazır wheel bulamaz,
Rust'tan derlemeye çalışır ve Render'ın salt-okunur cargo dizini yüzünden
build **başarısız olur**.

Blueprint ile: *New → Blueprint → repoyu seç* (render.yaml otomatik okunur).

Elle Web Service kurulumu:

| Alan | Değer |
|---|---|
| Language / Runtime | `Python 3` |
| Branch | `main` |
| Root Directory | *(boş bırak)* |
| Build Command | `bash build.sh` |
| Start Command | `bash start.sh` |
| Health Check Path | `/healthz` |
| Environment Variable | `PYTHON_VERSION` = `3.11.11` |

## Saat dilimi

`timezonefinder` bilinçli olarak **opsiyonel**dir (numpy+h3 çeker, build'i uzatır).
Öncelik sırası: `tz_offset` → `tz_name` (IANA, stdlib zoneinfo) → timezonefinder
(kuruluysa) → boylamdan kaba tahmin. Kullanılan yol her yanıtta `tz_kaynak`
alanında görünür; sessiz yanlış saat dilimi imkânsızdır.

`ephe/` klasöründeki üç `.se1` dosyası repoda kalırsa **SWIEPH** hassasiyeti
otomatik açılır; silinirse motor **MOSEPH**'e (dosyasız) düşer ve Chiron
dışında her şey çalışmaya devam eder.

## Kütüphane kararları

**Tutulanlar (6):** fastapi, uvicorn, pydantic, pyswisseph, timezonefinder, tzdata.

**Bilinçli ATILANLAR ve sebepleri:**
- `numpy/pandas/scipy` → tüm matematik stdlib ile yazıldı (Fiedler λ₂ için
  Jacobi özdeğer çözücü dahil). Render free-tier build 3-4 dk kısalır,
  bellek yarıya iner.
- `matplotlib/seaborn/plotly/sklearn/IPython/tqdm/tabulate/openpyxl` →
  notebook bagajı; API servisi görsel üretmez.
- `Flask/gunicorn` → FastAPI+uvicorn'a geçildi: pydantic doğrulama + otomatik
  `/docs` + async hazır.
- `requests/httpx/python-dotenv` → bu servis DIŞARIYI ARAMAZ (AI anahtarı yok,
  gateway yok); mevcut Astro Pro AI katmanı bu servisi çağırır, tersi değil.
- `geopy/reportlab/pytz` → geokodlama ve PDF mevcut uygulamanın işi;
  pytz yerine stdlib `zoneinfo`+tzdata.

## Test

```bash
python smoke_test.py     # 7 aşamalı uçtan uca duman testi (~0.4 sn)
```

## v2.1 — doğruluk denetimi ve düzeltmeler

Çekirdek astronomi bağımsız olarak doğrulandı:
- Yükselen, küresel trigonometriyle elle türetilen değerle **0.003° içinde** uyuşuyor
- Efemeris, bilinen güneş boylamıyla 0.02° içinde
- Astro Pro v9.2.4 boru hattıyla altı zorlu tarihte (1962, 1978, **1983 UTC+4**, 1990, 2005)
  fark **0.000 saniye / 0.00 yay saniyesi**

Bulunan ve giderilen altı hata:

| # | Hata | Etki | Çözüm |
|---|---|---|---|
| 1 | **Berzah sahte kök** — tam alanın kuvvet taraması 1/r² tekilliklerinde işaret değiştiriyor, denge noktası bir gezegenin tam üstüne (0.00°) oturabiliyordu | Ana modül anlamsız sonuç veriyordu | Analitik iki-deniz dengesi + tekillik yasağı (≥2.5°) + doğrulanamayınca dürüst "alan bozucu" bildirimi |
| 2 | **Gauquelin ekliptik boylamla** ölçülüyordu; artı bölgeler mundan konumda tanımlıdır | Enlemi yüksek cisimlerde kütle hatası, tüm katmanlara yayılıyordu | `swe.house_pos` ile gerçek mundan konum |
| 3 | **Yaz saati tuzakları sessizdi** — var olmayan / belirsiz saatler uyarısız 1 saat kaydırıyordu | Yılda iki saatlik pencerede sessiz hata | Her iki tuzak yakalanıp bildiriliyor (Astro Pro'nun pytz yaklaşımıyla aynı) |
| 4 | **Kutup dairesinde çöküyordu** — Placidus tanımsız, servis 422 dönüyordu | 66.5° üstü doğumlar hiç hesaplanamıyordu | Whole Sign'a otomatik düşüş |
| 5 | **Felek Saati ↔ Kadim Lab çelişkisi** — biri ortalama hareket, diğeri gerçek efemeris kullanıyordu | Jüpiter–Satürn kavuşumu iki modülde farklı çıkıyordu | Her ikisi de efemeris taraması; ikisi de 2040-10-31 |
| 6 | **Asabiyye λ₂ dejenere** — kopuk grafta λ₂ daima 0, Fiedler "kampları" rastgele | Anlamsız fay hattı bildiriliyordu | Bağlı bileşenler gerçek yapı olarak bildiriliyor, iç bağlılık en büyük blokta ölçülüyor |

Ayrıca `cusps` 12/13 elemanlı iki pyswisseph davranışına karşı savunma eklendi.

## Girdi doğrulama

`POST /api/v1/tz-check` haritayı kurmadan saat dilimini ve koordinatı denetler;
arayüz bunu yazarken canlı çağırır. Ekranda UTC karşılığı, yaz saati durumu ve
şu uyarılar görünür: var olmayan/belirsiz saat, kutup dairesi, **boylam ile saat
diliminin çelişmesi** (doğu/batı işareti hatası). Form 81 il listesi sunar ama
koordinatlar her zaman görünür ve düzenlenebilir — ilçe doğumlarında elle
ince ayar yapılabilir.

## Mimari notlar

- `ensure_ephe()`: tüm swisseph çağrıları yol-garantili tek kanaldan geçer
  (FastAPI thread havuzunda efemeris yolu kaybolması sorununa karşı).
- Kırân-ı Ekber gerçek efemeris taramasıyla bulunur (2040-10-31 · 17°56' Terazi
  doğrulandı); ortalama-hareket projeksiyonu değil.
- v1.0 motoru (`kabzbast_v1.py`) TEK SATIR değiştirilmeden taşındı — icat
  bütünlüğü korunur; tüm uyarlama adaptörde yapılır.
- Model dili semboliktir: "kara delik / LQC / 528 Hz" fiziksel nedensellik
  iddiası değildir (kaynak v9.2 notu aynen korunur).

### v2.2 — Asabiyye Matrisi

Jacobi özdeğer çözücüsü bilinen spektrumlara (P3, C4, K5) karşı **tam** doğrulandı;
10×10'da iz 7e-15 hassasiyetle korunuyor — hata çözücüde değildi. Dört kusur bulundu:

| Hata | Etki | Çözüm |
|---|---|---|
| Açı orbları 2.5/2.0/1.5° yazılmıştı; Astro Pro v9.2.4 tablosu **8/8/7/7/5** | Graf açlıktan kopuyordu (45 çiftin yalnız 6'sı bağlıydı), λ₂ hep 0, her harita "kopuk" | Orb tablosu referansla birebir hizalandı, minör açılar eklendi → 16 kenar |
| Kenar gücü sabit σ=1° Gauss'tu, orbtan bağımsız | 2°'nin ötesindeki her açı fiilen siliniyordu | Astro Pro'nun kendi eğrisi: (1−sapma/orb)^1.35 |
| Yorum eşikleri (λ₂>1.2 güçlü, >0.4 orta) yanlış ölçekteydi | 400 haritanın **397'si** "zayıf" çıkıyordu; sınıflandırma hiçbir şeyi ayırt etmiyordu | 400 haritalık referans dağılımdan yüzdelik ölçeği |
| Menteşe, kopuk grafta global Fiedler vektöründen seçiliyordu | Anlamsız cisim bildiriliyordu | En büyük blok içinden seçiliyor |

Kart artık bağlılık dilimini, bağ sayısını, en güçlü üç bağı ve yalnız kalan
cisimleri de gösteriyor. Not: orb tablosu `_aspects_to` üzerinden KRN ve
İsim Tecellîsi modüllerini de besler; onlar da bu düzeltmeden yararlandı.

### v2.3 — modül denetimi + arayüz yeniden tasarımı

`audit.py` tüm boru hattını çeşitli haritalar üzerinde koşturur (Türkiye, güney
yarımküre, kutup dairesi) ve eksik / istisna atan / boş dönen / ölü modülleri
işaretler. 40 haritalık denetim: **29/29 modül üretiliyor, ölü modül yok.**
Bulunan iki kusur giderildi:

| Hata | Çözüm |
|---|---|
| Vendor edilmiş `kabzbast_v1.py` kutup dairesinde çöküyordu (`swe.houses` korumasızdı) | Whole Sign düşüşü eklendi — artık 0 istisna |
| Kurtarıcı orbu 1.5° idi: 40 haritanın 37'sinde liste boş, "tek somut talimat" vaadi karşılanmıyordu | Orb 3°; orb dışında kalsa bile en yakın aday sapmasıyla ve kapı durumuyla her zaman bildiriliyor |

Arayüz Bauhaus/geometrik dile taşındı: kâğıt zemin + ızgara, kalın siyah kontur
ve ofset gölge, birincil renk üçlüsü. Zodyak halkası artık **unsur kodlu**
(ateş kırmızı, toprak turkuaz, hava sarı, su mavi) — süs değil bilgi taşır.
Okuma protokolü (şikâyet → sebep → karar → talimat) numaralandırıldı; numaralar
gerçek bir sıra kodladığı için gerekçelidir. Önceki krem/serif tasarım
`app/static/index_klasik.html` olarak duruyor; iki dosyayı takas ederek geri
dönülebilir.

### v2.4 — minimalist Bauhaus/Memphis

Aynı geometrik dil, sesi kısılmış hâli. Kalın konturlar, sert ofset gölgeler ve
dolu renk blokları kaldırıldı; yerini saç teli çizgiler, boşluk ve seyrek renk
vurguları aldı. Cesaret tek yere — **alan halkasına** — saklandı, çevresindeki
her şey sessiz tutuldu.

- Zemin ızgarası ve gölgeler kaldırıldı; ayırıcı olarak 1px saç teli çizgi
- Girdi alanları kutu değil, alt çizgi; odakta kırmızıya döner
- Bölüm başlıkları dolu renk bandı değil: 11px geometrik im + mono numara + ince kural
- Kart ızgarası arka planı sızdıran 2px boşlukla ayrılıyor, kenarlık yok
- Zodyak hücreleri dolu renk yerine unsur **tinti** (%12–20 opaklık); kodlama korunur
- Archivo Black yalnız iki yerde: sayfa başlığı ve çatalın sorusu

Üç tasarım da pakette; `app/static/` içinde dosyaları takas ederek geçilebilir:
`index.html` (minimalist · aktif) · `index_bauhaus_kalin.html` (kalın Bauhaus) ·
`index_klasik.html` (krem/serif).

### v2.5 — analiz modu, tam ilçe listesi, AI danışman

**Analiz modu** (başlığın hemen altında): Kişisel · Sinastri · Kompozit.
Sinastri/kompozit seçilince ikinci doğum verisi bloğu açılır.
- `app/relationship.py` — çapraz açılar, ev bindirmesi, kompozit orta nokta haritası
- **Alan bükmesi**: BERZAH'a özgü sinastri ölçüsü. Bir kişinin kütleleri ötekinin
  Φ alanına eklenir ve KD ile Berzah'ın kaç derece kaydığı ölçülür. Klasik
  sinastri açı sayar; bu ölçü *karar noktasının yerinden oynayıp oynamadığını*
  sorar.
- Kompozitte tam v2 motoru koşar: ilişkinin de kendi Kara Deliği ve Berzahı olur.

**Doğum yeri: 81 il + 1037 ilçe** (`app/data/yerler.json`, `/api/v1/yerler`).
İki bağımsız açık kaynak birleştirildi ve çapraz doğrulandı: medyan sapma
**0.26 km**, %95.2'si 5 km içinde uyuşuyor. 25 km üstü ayrışan 9 kayıt tek tek
incelendi (ör. bir kaynak Alanya'yı Antalya merkezine, diğeri Tarsus'u 50 km
kuzeye koymuştu). Koordinatlar seçimden sonra da düzenlenebilir kalır.

**12. bölüm — AI danışman** (`app/ai.py`, `/api/v1/chat`). Analiz bittiğinde
chatbox açılır ve sonucun tamamı üzerinden soru yanıtlar.
- 33 KB'lik ham analiz, danışmanlık için gereken çekirdek bulgulara süzülür
  (~2.3 KB): KD/AD/Berzah, çatal, kurtarıcı, kütleler, KRN, Vahdet, Asabiyye,
  Süveyda, Noksan, İcâbet, Mizâc, İkbal, Sahib-Kırân, Kabz/Bast, Hüviyet, HD.
- Sistem promptu okuma protokolünü zorunlu kılar ve sınır koyar: tıbbî teşhis,
  ömür/ölüm, kesin hukukî-finansal tavsiye yok; psikolojik kriz belirtisinde
  insan desteğine yönlendirme var.
- Ağ istemcisi stdlib `urllib` — yeni bağımlılık yok.
- Gateway şeması dışarıdan bilinemediği için **protokol otomatik seçilir**:
  önce OpenAI `/v1/chat/completions`, olmazsa Anthropic `/v1/messages`.
  Kimlik doğrulama iki sözleşmeyi birden gönderir (`Authorization: Bearer`
  ve `x-api-key`). `/api/v1/ai-health` kurulumu doğrular.

Bu turda ayrıca gizli bir hata yakalandı: `isim_tecellisi` içinde `min()`
anahtarsız kullanılıyordu; iki Mizan tepesi tam eşit uzaklıkta olduğunda
Python sözlükleri karşılaştırmaya çalışıp `TypeError` atıyordu.

### v2.6 — danışman seçimi ve yanıt kalitesi

**Model seçici.** Chatbox'ın üstüne açılır menü eklendi; modeller gateway'den
canlı çekilir (`GET /api/v1/ai-models` → önce `/v1/models`, olmazsa `/models`).
OpenAI ve Anthropic liste biçimlerinin ikisi de tanınır. **`AI_MODEL` ortam
değişkeni artık zorunlu değil**; yazılırsa menüde ön seçili gelir. Liste hiç
alınamazsa menü yerine serbest metin kutusu açılır.

**Yarım kalan cevaplar.** Üç ayrı sebep vardı, üçü de giderildi:

| Sebep | Çözüm |
|---|---|
| `max_tokens` 1400 idi, uzun yanıt sınırda kesiliyordu | 3000'e çıkarıldı |
| Kesilme sessizce yutuluyordu | `finish_reason` / `stop_reason` okunuyor; kesilirse **otomatik devam** isteniyor ve parçalar birleştiriliyor (en fazla 2 tur) |
| Sistem promptu bitirmeyi zorunlu kılmıyordu | "Cevabı BİTİR, yarım bırakma; kısa ama tamam cevap, uzun ve kesik cevaptan iyidir" kuralı en başa alındı |

**Ham markdown ekranda görünüyordu.** Model `#`, `**`, `---` yazıyor, arayüz
düz metin basıyordu. İki taraftan birden çözüldü: sistem promptu başlık ve
yıldız kullanımını yasaklıyor, arayüzde ise güvenli bir hafif markdown
dönüştürücü var (önce kaçışlama, sonra sınırlı etiket — XSS testi geçti).
Başlıklar silinmiyor, kalın satıra çevriliyor: silinseydi "## 1. Eşik" satırı
numaralı liste sanılıp `<li>` oluyordu.

**Danışman sesi.** Prompt yeniden yazıldı: ilk paragrafta soruya doğrudan cevap,
sonra bulguya bağlama, sonra gerçek hayattaki karşılığı, son paragrafta bu hafta
yapılabilecek tek somut adım. Rapor değil konuşma metni.

**Düşünme durumu.** Bekleme sırasında "Düşünüyorum… 0 sn" görünür; süre sayılır
ve dört saniyede bir aşama değişir (Haritayı okuyorum → Berzah'ı tartıyorum →
Kütleleri karşılaştırıyorum → Çatalı açıyorum → Somut adımı arıyorum → Cevabı
toparlıyorum).

### v2.7 — ZÎC: marka, katmanlı halka, bölüm analizleri

**Yeni ad: ZÎC.** Zîc, klasik İslam astronomisinde konum hesabı için kullanılan
tablo külliyatıdır — bu servisin yaptığı işin tam karşılığı. "Berzah" terk
edilmedi; modelin çekirdek kavramı olarak kod ve yorum içinde duruyor, yalnız
ürün adı olmaktan çıktı. Banner yeniden kuruldu: amblem + marka şeridi, tez
cümlesi, dört rakamlı özet şerit.

**Ek katman hatası.** Sinastri/kompozit modunda "Ek katmanlar" paneli tekti ve
kişi B'nin altındaydı; A'nın ebced/anne/Solar Return girdileri hiç
uygulanmıyordu. Artık **her iki kişinin kendi paneli var** ve `/api/v1/iliski`
ikisi için de İsim Tecellîsi ve Solar Return hesaplıyor (`A_isim`, `B_isim`,
`A_solar`, `B_solar`).

**Katmanlı alan halkası.** Beş katman açılıp kapanabiliyor: Φ alanı · Açılar
(sertlik kırmızı, akış turkuaz) · Evler (uçlar ve numaralar, köşeler kalın) ·
64 kapı (heksagram dilimleri + yapısal ikiz bağları) · Açısallık (Gauquelin
ağırlığını altın halka kalınlığıyla gösterir). Gezegenin üzerine gelince kütle
bileşenleri alt panelde açılıyor.

**Bölüme özel AI analizi.** 2–11 arası her bölüm başlığının sağında düğme var;
basınca sayfanın önünde oval bir modal açılıyor. Sağ üstteki çarpı, dışarı
tıklama veya Esc ile kapanıyor; yanıt kopyalanabiliyor.
Uç: `POST /api/v1/chat-bolum`.

**Zaman aşımı.** `AI_TIMEOUT` varsayılanı 60 → **120 sn**. Otomatik devam turları
için toplam süre bütçesi eklendi (`AI_TOTAL_BUDGET`, 210 sn): bütçe dolarsa
devam edilmiyor — yarım ama teslim edilmiş cevap, zaman aşımı hatasından iyidir.

**Kategori kapsamı.** Danışman bağlamı 35 kategoriden yalnız **16'sını**
taşıyordu; Mizan, Arş Ekseni, Felek Saati, Ayna Ekseni, Devr-i Daim, Sevk-i
Felek, 528 Hz, LQC, Kuramoto, Olay Ufku, Hyleg, Tasyîr, İhtiyârât, İsim
Tecellîsi, spektrum, yapısal ikizler, asal açılar, mercekleme ve Solar Return
hiç girmiyordu. Kapsam **30/33**'e çıkarıldı (kalan üçü bu haritada gerçekten
boş olan koşullu bulgular); bağlam 2.2 KB'den 6.7 KB'ye çıktı.

### v2.8 — kişiselleştirme, çoklu harita, kota dayanıklılığı

**"Herkes için aynı sonuç" — ölçüldü ve ayrıştırıldı.** Altı farklı harita
karşılaştırıldığında **sayılar 6/6 benzersiz** çıktı (KD, AD, Berzah hepsi
farklı); ama **yorum metni yalnız 3/6** benzersizdi. Sebep: çatal cümleleri
12 satırlık burç tablosundan geliyordu, Hüküm satırları ise herkes için
birebir aynı şablon metindi. Hesap doğruydu, metin genel geçerdi.

**Otomatik kişiselleştirme.** Analiz bitince arka planda `POST /api/v1/kisisellestir`
çağrılıyor; AI çekirdek bulguları okuyup Hüküm'ün dört satırını ve Çatal'ın
dört alanını **bu haritaya özgü** cümlelerle değiştiriyor. Değişen satırlar
kısa bir vurguyla beliriyor, üstte durum rozeti var. Başarısız olursa şablon
metin yerinde kalıyor ve rozet sebebini söylüyor — sessiz bozulma yok.
Jeton disiplini: bu çağrı tam bağlamı (6.7 KB) değil, süzülmüş çekirdeği
(~900 karakter) gönderiyor ve çıktısı JSON şemasıyla 700 jetona sınırlı.

**Halkada çoklu harita.** Artık natal dışında **Solar Return** haritası da
çiziliyor ve seçicinden geçiş yapılabiliyor. İlişki modunda liste: Kişi A ·
Kişi B · A'nın SR'si · B'nin SR'si · Kompozit. Her harita kendi Φ alanını,
kendi Kara Deliği'ni ve Berzah'ını gösteriyor.

**429 kota hatası — çift yakım düzeltildi.** Ekran görüntüsündeki hatada hem
`[openai]` hem `[anthropic]` 429 alıyordu: protokol otomatik seçimi, kota
hatasında da öteki şemayı deniyor ve **kotayı iki kat yakıyordu**. Kota hesap
düzeyinde olduğu için ikinci deneme hiçbir zaman işe yaramaz. Artık 429'da
anında duruluyor, mesaj Türkçeleştirilip kullanılan/limit jeton ve sıfırlanma
süresi gösteriliyor. Ayrıca genel tüketim düşürüldü: sohbet geçmişi 8→4 mesaj
ve mesaj başına 4000→1200 karakter, varsayılan `max_tokens` 3000→2200,
bölüm analizi 2000→1600.

### v2.9 — mobil kullanılabilirlik ve hata temizliği

Gerçek dokunmatik tarayıcıda 360 / 390 / 430 / 820 piksel genişliklerde ölçüldü.
Öncesinde bulunan ve giderilen kusurlar:

| Kusur | Ölçüm | Çözüm |
|---|---|---|
| AI düğmesi mobilde yalnız bir noktaya iniyordu | 21×27 px | "AI" kısa etiketi + en az 40 px yükseklik |
| Katman / harita / öneri düğmeleri | 25–28 px | `@media(hover:none)` altında en az 44 px |
| `<summary>` (ek katmanlar) | 17 px | 44 px, dikey ortalanmış |
| Girdi fontu 15 px | iOS odakta sayfayı yakınlaştırıyordu | mobilde 16 px'e sabitlendi |
| Sayısal alanlarda genel klavye | enlem/boylam için ondalık yok | `inputmode="decimal"` / `"numeric"` |
| "Üzerine gelin" ipucu | dokunmatikte hover yok | "dokunun (veya üzerine gelin)" |
| Kahraman bölümü bir tam ekran yiyordu | forma 640 px'te ulaşılıyordu | 462 px'e indi; rakamlar 2×2 ızgara |
| Form her alan tam genişlik | çok uzun kaydırma | tarih+saat, enlem+boylam yan yana (≤380 px'te tekrar tek sütun) |
| 11 bölüm arasında gezinme yoktu | sonsuz kaydırma | **yapışkan bölüm şeridi** + görünen bölümü işaretleyen IntersectionObserver + başa dön düğmesi |
| CSS'te Türkçe karakterli sınıf (`.çalışıyor`) | kırılgan; `"boş"` sınıfının karşılığı yoktu | ASCII sınıf adları |
| Kompozit modunda blok numarası 3 atlanıyordu | 2 → 4 | sıra kesintisiz sayaca bağlandı |

Doğrulama: dört genişlikte de yatay taşma yok, **40 px altı dokunma hedefi yok**,
JS hatası yok. Çekirdek regresyon korunuyor (Astro Pro ile fark 0.0000).

## v3.0 — Alan topolojisi ve dinamiği (dört yeni icat)

Model şimdiye kadar Φ alanının yalnız uç noktalarını kullanıyordu: KD, AD ve
Berzah. Bu sürüm alanın geri kalanını konuşturur. Hepsi `app/field_dynamics.py`.

**C · Havza Tayini.** Kişi çatalın hangi tarafında *yaşıyor*? Yükselen, Güneş,
Ay ve MC'den λ̇ = +dΦ/dλ ile yokuş yukarı akılır; varılan tepe havzayı verir.
Göstergeler farklı havzalara dağılmışsa çatal kuramsal değil fiilîdir.

**B · Himmet — eşik yüksekliği.** Berzah bir ayırıcıdır; geçmek enerji ister:
ΔΦ = Φ(havza tepesi) − Φ(su bölümü). İki taraf farklı çıkar — test haritasında
Jüpiter havzasından çıkmak Plüton'dan **altı kat** zor. Üstüne bariyerin zaman
içindeki dalgalanması ölçülür: **dayanıklılık** = ortalama/std, ve bariyerin
çöktüğü aylar **geçirgenlik pencereleri** olarak listelenir — danışman için
"çıkmanın en ucuz olduğu zaman".

**D · Kalıcılık diyagramı.** Φ'nin bütün kritik noktaları çıkarılıp 1B persistent
homology ile sıralanır: kalıcılık = Φ(tepe) − Φ(birleşme çukuru). Alan genliğine
bölünüp 0..1 ölçeğine indirilir; ≥0.25 yapısal, ≥0.08 sınırda. Mizan'daki
Sekîne/Berzah listeleri artık filtresiz gelmiyor.

**A · Yürüyen Berzah.** Transitler kütle ekledikçe eşik yer değiştirir. B(t)
yörüngesi, eşik hızı ve **çatallanma** anları çıkarılır: bir seçeneğin açıldığı
ya da kapandığı tarihler. `POST /api/v1/dinamik` (ayrı uçta; ana analizi
yavaşlatmaz).

### Geliştirme sırasında düzeltilen dört metodolojik hata

| Hata | Belirti | Çözüm |
|---|---|---|
| Analitik Berzah gerçek bir Φ çukuru olmayabilir | iki yandan yokuş çıkınca **aynı** tepeye varılıyor, bariyer anlamsız | bariyer daima en yakın **gerçek su bölümünden** ölçülür |
| Mutlak kalıcılık/bariyer haritalar arası kıyaslanamaz | Φ genliği haritadan haritaya değişiyor | alan genliğine bölünüp oransal ölçeğe indirildi |
| Aylık örneklemede **Ay örtüşmesi** | yılda 13 tur atan Ay 12 örnekle rastgeleye dönüyor, 24 yılda 200+ sahte çatallanma | yapısal taramada yalnız yavaş cisimler (Mars→Plüton) |
| Eşik civarında titreme | sayı 6→5→6→7 gidip geliyor | **Schmitt tetikleyici** (0.15 üst / 0.09 alt bant) + üç ay gecikmeli onay → 24 yılda 1–3 çatallanma |

Dayanıklılık ve hız bantları uydurma eşiklerle değil, 40–60 rastgele harita
üzerinde ölçülen dağılımın çeyrekliklerine oturtuldu.

Çekirdek regresyon korunuyor: Astro Pro ile fark **0.0000**.

## v3.1 — Mimari denetimi ve ŞİRÂ ÇEVRİMİ

### Denetim: 10.66 sn → 0.67 sn

Profil çıkarıldı; dört gerçek israf bulundu ve giderildi. Yapı kopuk değildi
ama pahalıydı.

| İsraf | Ölçüm | Çözüm |
|---|---|---|
| `ensure_ephe` her efemeris çağrısından önce `set_ephe_path` çalıştırıyordu | tek analizde **21.476 çağrı**, 0.5 sn | tek seferlik bayrak |
| `en_yakin_esik` ~18 kritik noktanın **hepsini** altın oran aramasıyla rafine ediyordu; 100 kez çağrılıyordu | **3.338 rafine**, 8.8 sn | yalnız gereken 3 nokta rafine edilir |
| `phi_field` sıcak yolunda `sep()` + `norm360()` fonksiyon çağrıları | **6.6 milyon** `sep()`, 5.9 sn | matematik gövdeye gömüldü |
| Solar Return haritası için tam alan topolojisi hesaplanıyordu | gereksiz ikinci tur | `full_v2(..., topoloji=False)` |
| `isim_tecellisi` Mizan ve Vahdet'i yeniden hesaplıyordu | üçüncü tekrar | hazır sonuçlar parametreyle geçirilir |

Üç mod da bir saniyenin altında: kişisel 0.67 · sinastri 0.74 · kompozit 0.98.

### Yeni icat: ŞİRÂ ÇEVRİMİ — Tarık Nefesi

**Neden Şi'râ?** BERZAH'ın çekirdeği ikili bir yapıdır: görünen ağız (Ak Delik)
ve görünmeyen yoğun merkez (Kara Delik). Gökyüzünde bunun birebir karşılığı
vardır — Şi'râ gerçek bir ikili yıldızdır. Şi'râ A gökyüzünün en parlak
yıldızı; Şi'râ B çıplak gözle görülmeyen, Güneş kütlesinde ama Dünya
büyüklüğünde bir beyaz cücedir. İkisi **50.13 yılda** bir birbirinin çevresinde
döner — insan ömrüne oturan tek gökcismi çevrimi. Necm 49'da "Şi'râ'nın Rabbi"
geçer; Târık sûresi "delip geçen yıldız"dan söz eder.

**Hesap, tabloya bakılarak değil türetilerek yapılır:**
- Şi'râ A'nın ekliptik boylamı, **özdevinim ve presesyon dahil** (Swiss
  Ephemeris sabit yıldız kataloğu). 1900'de 12°43' Yengeç → 2050'de 14°47'
  Yengeç; 150 yılda 2.07° kayar.
- Şi'râ B'nin fazı **Kepler denklemi** ile çözülür: P = 50.1284 yıl,
  e = 0.59142, T = 1994.5715 (Bond ve ark. 2017, HST astrometrisi).
  Doğrulandı: perigeonda r/a = 0.409 = 1−e, apogeonda 1.591 = 1+e.
  Yörünge çok basık olduğu için hız tekdüze değil — çevrim saat değil **nefes**.
- Osmanlı yıldıznâmesi: ebced(ad + anne adı) mod 12 → yıldız burcu ve tabiat.
- Menâzil-i kamer: Şi'râ'nın 28 ay menzilindeki yeri (Tarf).

**Sekiz alan önerisi — her biri AYRI bir ölçümden türer**, aynı sayı farklı
adlarla tekrarlanmaz:

| Alan | Kaynak büyüklük |
|---|---|
| Fikir | ayrıklık r/a (geniş = paralel fikirler, dar = tek eksen) |
| Düşünce | açısal hız dν/dt (hızlı = sıçrayan, yavaş = tek iz) |
| Duygu | doğum fazı çeyreği + Ay–Şi'râ teması |
| Plan | Tarık dönüşüne kalan süre (~50 yaşta doğum fazına dönüş) |
| Alışkanlıklar | v3.0 dayanıklılık ölçüsü |
| Kararlılık | v3.0 havza tayini + bariyer asimetrisi |
| Yaşam tarzı | Şi'râ A'nın evi ve natal temasları |
| Değişim | ayrıklığın türevi (yaklaşıyor / uzaklaşıyor) |

Beşinci ve altıncı alanlar v3.0 topolojisine bağlanır: icat mevcut modele
eklenti değil, devamıdır.

Geliştirme sırasında bir eşzamanlılık tehlikesi yakalandı: ev hesabı için
modül düzeyinde paylaşılan bir liste kullanılmıştı; FastAPI'de eşzamanlı
istekler birbirinin verisini bozardı. Parametreye çevrildi.

## v3.2 — Derin doğrulama

`verify.py`: duman testi "çöküyor mu" diye sorar, bu koşum **"doğru mu"** diye
sorar. Her modülün çıktısı bağımsız bir yoldan yeniden hesaplanır veya
matematiksel bir değişmezle sınanır. **96 kontrol**, `build.sh` içinde deploy
sırasında koşar.

Kapsam: dairesel matematik (antisya evrimselliği, L1 medyan, Rayleigh) ·
efemeris (bağımsız yükselen formülü, Solar Return dönüşü) · alan (F = dΦ/dλ
sayısal türevle, KD küresel tepe, barisentr/denge ayrımı) · heksagram (King Wen
bit tablosu, 11↔12 tersliği) · Human Design (88° güneş yayı 1e-5 hassasiyetle,
64 kapı tam kapsama, 36 kanal) · topoloji (çemberde tepe=çukur, tek küresel
tepe) · Şi'râ (Kepler yakınsaması, r/a=1∓e, **Kepler 2. yasası r²·dν/dt sabit**)
· kompozit simetrisi · ebced (محمد=92, الله=66) · yedi uç durum.

### Denetimin bulduğu

**Kodda hesaplama hatası çıkmadı.** 200 rastgele harita (Türkiye, güney
yarımküre, kutup bölgesi; 1900–2020) üzerinde sıfır istisna, sıfır değişmez
ihlali. Bulunanlar:

| Bulgu | Durum |
|---|---|
| "Barisentr hafif kütleye yakın" savı | **Testim yanlıştı.** Barisentr ağır kütleye yakındır (Güneş–Dünya barisentri Güneş içindedir); hafif kütleye yakın olan L1 denge noktasıdır. İkisi de kodda doğru; sav düzeltildi ve ayrım artık ayrıca sınanıyor. |
| Kepler artığı 3.9e-4 | **Testim yanlıştı.** Çözücünün iç artığı tam 0.0; sapma yayımlanan değerin 4 haneye yuvarlanmasından geliyordu. |
| Şi'râ çıktı hassasiyeti | **Gerçek kusur.** faz ve ayrıklık 4 haneye yuvarlanıyor, bu değerler öneri üretimine akıyordu. 6 haneye çıkarıldı. |

Sinodik dönemler bilinen değerlerle karşılaştırıldı: Jüpiter–Satürn 19.87
(bilinen 19.86), Satürn–Neptün 35.84 (35.87), Satürn–Uranüs 45.21 (45.36),
Uranüs–Neptün 172.9 (171.4) — hepsi %1 içinde.

Astro Pro regresyonu: **0.0000**. Başarım: kişisel 0.80 · sinastri 0.79 ·
kompozit 1.11 saniye.

## v3.2 — Danışan deneyimi, gerçek çark ve derin doğrulama

### Kullanıcıya sızan hatalar giderildi

| Sorun | Sebep | Çözüm |
|---|---|---|
| Ekranda `<think>` bloğu görünüyordu | bazı modeller yanıtı akıl yürütmeyle açıyor | `temizle()` tüm düşünme etiketlerini (think/thinking/reasoning/analysis) siler; kapanmamış blok da kırpılır |
| `502 unknown provider for model gpt-4o-mini` | varsayılan `AI_MODEL` gateway'de yoktu | `AI_MODEL` boşsa gateway'in listesinden ilk model **otomatik** seçilir |
| 02 Hüküm'de kırmızı ham hata kutusu | arayüz önce şablonu basıp sonra ayrı çağrı yapıyordu | kişiselleştirme **sunucuda, analizle aynı istekte** tamamlanır; başarısız olursa şablon sessizce kalır, hata kutusu yok |
| `seas_18.se1 not found` | v3.1'deki tek seferlik efemeris bayrağı, yol kaybolursa kurtulmuyordu | ilk hatada yol zorla yeniden kurulup işlem bir kez tekrarlanır; `/healthz` artık efemeris kipini bildirir |

### Danışman dili

Sistem promptu baştan yazıldı. Artık **mekanizma anlatılmıyor**: "Kara Delik
7. evde olduğu için…" veya "Güneş 3. evde" gibi cümleler yasak. Terim, derece,
ev numarası ve modül adı kullanılmıyor; hesap arka planda yapılıp ekrana yalnız
anlam ve tavsiye yazılıyor. (Danışan doğrudan teknik açıklama isterse istisna.)

### Banner

Marka yazısı **"İsa ile astrolojiye farklı bakış"**, alt metin "Bilgilerini gir,
chat box'ı kullan, dilediğini sor." Rakam bandı koddan kaldırıldı.
Buton: **"Haritamı yorumla"**.

### Alan halkası artık gerçek bir çark

Evler varsayılan açık. **11 hesaplanmış nokta** (Kara Delik, Ak Delik, Berzah,
KRN, Anti-KRN, Vahdet, Süveyda, İcâbet, Noksan, Ayna Ekseni, Şi'râ) çark
üzerinde gezegen gibi konumlanıyor ve gezegenlerle **açı yapıyor**
(`nokta_acilari`; orb, gezegen açılarının %60'ı — türetilmiş noktalara klasik
gelenekte dar orb verilir). Noktaya dokununca konumu, evi ve açıları görünüyor.

Kuşaklar çakışmayacak biçimde yeniden ayrıldı: burç 168–186, hesaplanan noktalar
146–162, gezegenler 106–140, Φ alanı 44–100. Önceki düzende gezegenlerin
görünmez tıklama alanı noktaların üstüne biniyor ve noktalar tıklanamıyordu.

### Derin doğrulama

`verify.py` — **96 kontrol**, `build.sh` içinde deploy sırasında koşar.
Duman testi "çöküyor mu", bu koşum "doğru mu" diye sorar: her modül bağımsız
bir yoldan yeniden hesaplanır veya bir değişmezle sınanır (F = dΦ/dλ sayısal
türevle, Kepler 2. yasası r²·dν/dt sabit, çemberde tepe=çukur, HD 88° güneş
yayı 1e-5 hassasiyetle, kompozit simetrisi, ebced محمد=92 …). 200 rastgele
harita üzerinde sıfır istisna, sıfır değişmez ihlali. Astro Pro regresyonu
**0.0000**.

## v3.3 — İstek denetimi: kendi kuralımı uygulamadığım yerler

v3.2'de "AI mekanizma anlatmasın, yorum versin" kuralını koydum ama üç yerde
kendim uygulamamıştım. Kod üzerinden denetleyince çıktılar:

| Boşluk | Durum |
|---|---|
| **Bölüm analizi talimatları** hâlâ terimle yazılmıştı ("Berzah çatalını aç: iki deniz neyi temsil ediyor", "Φ alanının biçimini yorumla") | 17 bölüm talimatı danışan diline çevrildi; hiçbirinde terim geçmiyor |
| **Sohbet öneri çipleri** terim soruyordu ("Berzahım ne anlatıyor?", "Kara Deliğim nasıl görünüyor?") | Sade sorularla değiştirildi. Terimle sorulunca model terimle cevaplıyordu |
| **İlişki modunda kişiselleştirme yoktu** | Sinastri ve kompozitte de Hüküm/Çatal satırları AI ile doldurulur |

### Denetimin bulduğu iki hesaplama kusuru

**Tautolojik açı.** Nokta–nokta listesinin başında "Kader Rezonansı ☍ Anti-KRN,
orb 0.00" duruyordu. Anti-KRN tanım gereği KRN+180'dir; bu bulgu değil tanımın
tekrarıdır ve listenin başına oturup gerçek bulguları aşağı itiyordu. Tanım
gereği bağlı çiftler artık atlanıyor.

**Izgara artefaktı.** İcâbet ve Noksan 1°'lik ızgarada bulunuyor, yani tam sayı
derecelere yapışıyordu. Çark üzerinde açı hesabına girince bu YAPAY tam açılar
üretiyordu. Her ikisi altın oran aramasıyla alt-derece hassasiyetine çıkarıldı:
İcâbet 314.000 → 313.672, Noksan 176.000 → 175.933; sahte tam üçgen 0.00° →
0.33° oldu.

Ayrıca **nokta–nokta açıları** eklendi (v3.2'de yalnız nokta–gezegen vardı).

## v3.4 — Rektifikasyon aracı ve halka kullanılabilirliği

### Rektifikasyon (`app/rektifikasyon.py`, `POST /api/v1/rektifikasyon`)

Modelin kendi belgesi en zayıf karnını söylüyordu: Berzah kararsız denge
noktasıdır, ±15 dakikadan sonra ev katmanı güvenilmez. Danışanların çoğunun
saati yuvarlaktır. Bu araç saati hayat olaylarından geri çözer.

**Opsiyonel.** Form içinde "Doğum saatimden emin değilim" paneli; kullanıcı
3–6 tarihli olay yazar, hesap arka planda çalışır ve sonuç Hüküm'ün üstünde
görünür.

**Puanlama** — yalnız saate DUYARLI göstergeler: yavaş transitlerin natal
köşelere kavuşum/karşıtlığı, ilerletilmiş Ay ve ASC/MC temasları, ve modele
özgü alan yüklemesi. Puan, açıklanan olay oranının karesiyle çarpılır.

**Geliştirme sırasında bulunan üç kusur:**

| Kusur | Belirti | Çözüm |
|---|---|---|
| **30° örtüşmesi** | 5 açı × 4 köşe deseni 30°'de tekrar ediyor; bozulmuş dört saatin dördü de aynı sahte çözüme (12:42) yakınsadı | Köşe temaslarında yalnız kavuşum/karşıtlık; tekrar 90°'ye (≈6 saat) çıktı, pencere dışına düştü |
| **Çoklu karşılaştırma** | Gerçek tarama 61 aday, surrogate 12 aday üzerinde yapılıyordu; daha çok adaydan alınan azami puan doğal olarak yüksek çıkıp p-değerini şişiriyordu — rastgele tarihlerle 8 denemenin 2'sinde "kesin" deniyordu | İki aşamalı tarama: anlamlılık kaba ızgarada (gerçek ve surrogate aynı aday sayısıyla), saat ince ızgarada |
| **Izgara adımı orbdan büyük** | Kaba adım 12 dk = 3° ASC, orb ise 2°; doğru saat ızgaraya düşmediğinde puanı sulanıyor, p=0.5 gibi saçma değerler çıkıyordu | Adım orba bağlandı (6 dk ≈ 1.5°) |

**Doğrulama.** Bilinen saat (14:30) bozulup geri bulunabiliyor mu: +40, −40,
+75, −75 ve −120 dakika kaydırmalarda **beşinde de 0–1 dakika hatayla** doğru
saat bulundu. Rastgele tarihlerle 10 denemede **sıfır yanlış "kesin"**.
"Kesin" demek için dört şart birden aranıyor: keskinlik ≥ 3.0, p ≤ 0.03,
en az 5 olay, açıklanan olay oranı ≥ 0.8. Sonuç belirsizse **saat
değiştirilmez**. Maliyet: analiz 0.61 → 1.33 saniye.

### Alan halkası

- Gezegene tıklayınca **açıları vurgulanıyor** (diğerleri soluklaşıyor) ve
  gezegen–gezegen ile nokta–gezegen açıları alt panelde listeleniyor
- Retrograd gezegenlerde **℞** işareti
- Katlanabilir **konum tablosu**: 10 gezegen + 11 hesaplanmış nokta, konum, ev
  ve kütle sütunlarıyla

## v3.5 — Giriş sayfası ve rol ayrımı

Girişte iki seçenekli karşılama sayfası: **Yönetici** ve **Misafir**.
Yönetici bütün modüllere erişir (14 bölüm). Misafir analiz modunu seçer,
**haritasını** ve **danışman sohbetini** görür; teknik modül dökümü
gösterilmez (2 bölüm).

### Kısıtlama gerçek, kozmetik değil

Arayüzde bölüm gizlemek kısıtlama sayılmaz — konsoldan gelen JSON okunabilirdi.
Öte yandan sohbetin iyi cevap vermesi analizin tamamına bağlı. Çözüm
`app/oturum.py`:

- Analiz **sunucuda** tutulur (bellek içi, 3 saat ömür, azami 300 oturum)
- Misafire yalnız harita çizimi için gereken alanlar gider: **54 KB → 11 KB**;
  `deneme_modulleri`, `kabzbast_v1_m66_74`, `kadim_katman`, `human_design`,
  `sira_cevrimi`, `alan_topolojisi` hiç gönderilmez
- Sohbet ve bölüm analizi **oturum kimliğiyle** çalışır; sunucu tam bağlamı
  kendi belleğinden okur, böylece misafir eksiksiz danışmanlık alır

### Yönetici parolası

`ADMIN_SIFRE` tanımlıysa "Yönetici" düğmesi parola sorar
(`POST /api/v1/rol-dogrula`); değilse giriş serbesttir ve rol yalnız görünüm
ayrımı olur. Arayüz bunu `/api/v1/rol-bilgi` ile öğrenip parola alanını yalnız
gerekliyse gösterir. **Misafir kısıtlaması parola olmadan da geçerlidir.**

### Yakalanan hata

`blok(1, …)` çağrısında `IMLER[(1-2) % 5]` hesaplanıyordu; JavaScript'te
`(-1) % 5 = -1` olduğu için erişim `undefined` dönüyor ve destructuring
"undefined is not iterable" ile patlıyordu. Misafir görünümü 1'den başladığı
için ilk kez orada ortaya çıktı. Modülo sarmalandı.

## v3.6 — Sızma testi ve güvenlik sertleştirmesi

`pentest.py` zafiyet listesi çıkarmaz, **saldırıyı dener**: 14 test, her biri
gerçek istek atar. İlk koşumda **4 açık** bulundu, hepsi kapatıldı.

| Bulgu | Ağırlık | Çözüm |
|---|---|---|
| Yönetici parolası sınırsız denenebiliyordu (12 deneme de kabul edildi) | YÜKSEK | IP başına 15 dakikada 5 deneme; başarılı girişte sayaç sıfırlanır |
| Metin alanlarında uzunluk sınırı yoktu (60.000 karakterlik ad kabul edildi) | ORTA | `max_length`: ad 80, isim 120, anne 80, model 120, olay 12 kayıt |
| Sağlık ucu API anahtarının ilk 8 karakterini gösteriyordu | ORTA | Yalnız uzunluk bildirilir; önek arama uzayını daraltıyordu |
| İstemci istediği model adını yollayabiliyordu (pahalı model → hızlı kota yakımı) | ORTA | Model gateway listesiyle sınırlanır; izinsizse varsayılana düşer |

Ayrıca bir **raporlama hatası** yakalandı: model kısıtlaması çalışıyordu ama
yanıt *istenen* modeli bildiriyordu, bu yüzden kısıtlamanın çalışıp çalışmadığı
dışarıdan anlaşılamıyordu. Artık gerçekten kullanılan model bildiriliyor.

### Eklenen korumalar

- **Erişim anahtarı** (`ZIC_ERISIM_ANAHTARI`): tanımlıysa arayüz ve API'nin
  tamamı kapanır; `/healthz` açık kalır. Bu, en büyük pratik riski kapatır —
  servis herkese açık bir URL'de duruyor ve her analiz AI kotası harcıyor.
- **Hız sınırı** (`app/limit.py`): parola 5/15dk, AI 30/saat, ağır hesap 60/saat.
- **Zamanlama güvenli parola** karşılaştırması (`secrets.compare_digest`).
- **CORS daraltılabilir** (`CORS_ORIGINS`); varsayılan `*` ama üretimde kendi
  alan adınıza kısılmalı.
- **İstem enjeksiyonu sertleştirmesi**: danışan sorusu `<danisan_sorusu>`
  içine sarılıp açıkça VERİ olarak işaretlenir; sahte etiketler ve rol
  işaretleri girdiden temizlenir; sistem promptuna değiştirilemez gizlilik
  kuralı eklendi.

### Testin dürüstçe söylediği sınırlar

İstem enjeksiyonu testi **sahte gateway** ile yapıldı; sahte sunucu sabit yanıt
döndüğü için sonuç **kesin değildir** ve gerçek modelle yeniden denenmelidir.
Ayrıca erişim anahtarı tanımlanmazsa hız sınırı kötüye kullanımı yavaşlatır
ama engellemez.

## v3.7 — İkinci sızma testi turu

Kullanıcının gönderdiği tarama scriptinden üç test uyarlandı (uçlar bu servisin
gerçek yollarına göre düzeltilerek): CORS ön kontrolü, girdi fuzzing'i ve
eşzamanlı istekle hız sınırı denemesi. **Üç yeni açık** çıktı.

| Bulgu | Ağırlık | Çözüm |
|---|---|---|
| **X-Forwarded-For sahteciliğiyle hız sınırı tamamen atlatılıyordu** — 40 parola denemesi, sıfır engelleme | KRİTİK | İki katman: (1) XFF'ye ancak `ZIC_TRUST_PROXY=1` iken güvenilir ve **en sağdan** okunur; (2) IP'den bağımsız **küresel** parola tavanı (15 dakikada 20) |
| CORS her kaynağa açıktı | ORTA | Varsayılan **kapalı**; arayüz zaten aynı kaynaktan sunuluyor. `CORS_ORIGINS` ile açıkça izin verilir |
| XSS yükü yanıtta kaçışsız yansıyordu | ORTA | Ad/isim/anne alanlarında `<` `>` girdide temizlenir (arayüzdeki `esc()` üstüne ikinci katman) |

### XFF düzeltmesinin mantığı

Önceden başlığın **en soldaki** değeri alınıyordu. O değeri istemci kendisi
yazar. Doğrusu en sağdan saymaktır: zincirin sağ ucundaki değerler isteği
gerçekten gören güvenilir vekiller tarafından eklenir, istemcinin uydurdukları
sola itilir.

Ama bu tek başına yetmez — vekil yoksa sahte başlık tek eleman olarak kalır ve
yine geçer. Bu yüzden XFF'ye yalnız `ZIC_TRUST_PROXY=1` verildiğinde güvenilir.
Üstüne, IP tabanlı her sınırın ilkece atlatılabilir olduğu kabul edilerek
parola için **kimlikten bağımsız küresel bir tavan** kondu; başlık sahteciliği
onu etkilemez. Sonuç: aynı saldırıda 40 istekten 25'i engellendi.

### Girdi fuzzing'i

Sekiz kötü girdi denendi (takvimde olmayan gün, ay 13, yıl 999999, enlem 999,
`None` boylam, geçersiz saat dilimi, XSS, 1e308): **hiçbiri 500 üretmedi**,
hepsi temiz 422 döndü.

### Hız sınırları artık ayarlanabilir

`ZIC_LIMIT_AUTH`, `ZIC_LIMIT_AI`, `ZIC_LIMIT_AGIR`, `ZIC_LIMIT_AUTH_KURESEL`
biçiminde `izin/saniye`. `0/0` kovayı kapatır — yalnız test için.

**Sonuç: 26 testin 26'sı kapalı.**

## v3.8 — Kod içi güvenlik taraması ve profesyonel çark

### Statik tarama (HTTP testinin göremediği yerler)

- `eval`, `exec`, `pickle`, `subprocess`, `os.system`, `shell=True`: **yok**
- Dosya yolları tamamen sabit; kullanıcı girdisiyle yol kurulmuyor → yol
  aşımı yok
- Dışarıya giden tek istek AI gateway'ine; adres **yalnız ortam
  değişkeninden** geliyor, kullanıcı girdisinden değil → SSRF yok
- **ReDoS**: girdi temizleme ve düşünme bloğu ayıklama düzenli ifadeleri
  20.000 karakterlik saldırı yükleriyle denendi — en kötü durum 145 ms,
  geri izleme patlaması yok
- **Eşzamanlılık**: swisseph bir C kütüphanesi ve iş parçacığı güvenliği
  garanti değil. 12 iş parçacığı, aynı girdiyle 24 eşzamanlı istek atıldı:
  **24'ü de birebir aynı sonucu** verdi. (Serileşme nedeniyle verim sınırlı:
  24 istek 17 saniye.)

### Çark profesyonelleştirildi

| Ekleme | Ayrıntı |
|---|---|
| **Burç glifleri** | Üç harfli kısaltma yerine ♈♉♊… |
| **Derece taksimatı** | 360 çizgi: 1° kısa, 5° orta, 10° uzun |
| **Derece etiketleri** | Ayrı katman (varsayılan kapalı, çark kalabalıklaşmasın) |
| **Açı ızgarası** | Profesyonel üçgen matris; sert açılar kırmızı, akış turkuaz, kavuşum siyah; her hücrede orb |
| **SVG dışa aktarım** | Çark 1000×1000 vektör olarak indirilir, beyaz zemin gömülü |

Bu turda bir yama **sessizce uygulanmamıştı** (hedef metin önceki düzenlemede
değişmişti) ve derece katmanı çalışmıyor görünüyordu; doğrulama bunu yakaladı,
düzeltildi.

## v3.9 — HUDÛD-I FELEK: deklinasyon katmanı ve küresel alan

Modelin bugüne kadarki kör noktası: Φ alanı **yalnız boylamda** hesaplanıyordu.
Gökyüzü iki boyutludur ve bu iki hataya yol açıyordu:

- Boylamda 3° yakın ama deklinasyonda 45° uzak iki cisim "kavuşum" sayılıyordu;
  gökküre üzerinde 45° ayrıdırlar.
- Boylamda hiç açı yapmayan ama aynı deklinasyonda duran iki cisim
  "ilişkisiz" sayılıyordu; klasik gelenekte bu kavuşum kadar güçlüdür.

**A · Paralel / karşıt-paralel.** Aynı deklinasyon (paralel) ya da eşit
büyüklükte zıt işaret (karşıt-paralel), orb 1°. Asıl değer **gizli bağlarda**:
boylamda hiçbir açı yapmayan ama deklinasyonda bağlı çiftler. Test haritasında
**5 gizli bağ** çıktı — model bunları şimdiye kadar hiç görmüyordu.

**B · Hudûd dışı.** Deklinasyonu tarihe ait gerçek eğikliği aşan cisim,
Güneş'in hiç ulaşamadığı bir enlemdedir: iki denizin de dışına taşmış bir
kapasite. Test haritasında Ay **+26.42°** — eğikliğin 2.98° dışında.

**C · Küresel alan Φ(α, δ).** Alan gerçek açısal ayrımla gökküre üzerinde
kurulur (`cos d = sinδ₁sinδ₂ + cosδ₁cosδ₂cosΔα`). Küresel Kara Delik boylam
okumasından saparsa tek boyutlu okuma yanıltıcıdır. Küresel Berzah, iki baskın
kütleyi birleştiren büyük çember üzerindeki en düşük Φ noktasıdır.

Sapma haritadan haritaya çok değişiyor: test setinde 1990 haritasında **0.19°**
(boylam okuması doğru), 1975 haritasında **18.7°** (boylam okuması yanıltıcı).

### Geliştirme sırasında düzeltilen üç kusur

| Kusur | Çözüm |
|---|---|
| **Güneş "hudûd dışı" çıkıyordu** — gündönümünde doğanlarda Güneş'in deklinasyonu eğikliğe tam eşit oluyor, kayan nokta hatası onu dışarı atıyordu. Fiziksel olarak imkânsız: eğiklik zaten Güneş'in azami deklinasyonudur | Güneş yapısal olarak hariç; ayrıca 0.05° pay ve 0.5° altı aşımlar "sınırda" olarak ayrı işaretleniyor |
| **Sağ açıklık atılıyordu** — ekvatoral çağrı zaten yapılıyor ama yalnız deklinasyon saklanıyordu; küresel alan için RA şart | `BodyPos.ra` eklendi |
| **Büyük çember tekilliği** — iki baskın kütle 180°'ye yakınsa aralarından sonsuz büyük çember geçer, eşik tanımsızdır | 179° üstünde eşik bildirilmiyor, sebep açıkça yazılıyor |

Sabit 23.44 kullanılmıyor: eğiklik tarihe göre hesaplanıyor (yüzyılda ~0.013°
azalır ve hudûd sınırını doğrudan belirler).

Çarkta yeni **Deklinasyon** katmanı: paralel bağlar merkezden geçen yaylarla
(gizli olanlar kalın), hudûd dışı cisimler dış halkada mor çemberle.

40 rastgele harita (dünya geneli, 1930–2020): sıfır istisna, sıfır değişmez
ihlali. Analiz süresi 0.67 → 0.80 saniye.

## v4.0 — Model yedekleme, klasik çark düzeni, misafir tasarımı

**Plan kapalı model hatası.** Gateway listesinde planın erişemediği modeller
vardı ve ilk sıradaki seçiliyordu; kullanıcı ekranda ham `403 "Model MiniMax-M2
is not available on the tok5 plan"` görüyordu. Artık 403 permission_error alan
model **kara listeye** alınıp sıradaki deneniyor (en fazla 6 aday). Model
listesinde erişilemeyenler `(plan kapalı)` etiketiyle ve seçilemez olarak
görünüyor. `ai-health` gerçekten çalışan modeli ve erişilemeyenleri bildiriyor.

**Çark klasik düzene geçti.** Önceden 0° Koç tepede sabitti — bu astronomik bir
çizim, astrolojik değil. Artık **Yükselen solda** (saat 9 yönü), **MC yukarıda**
ve 1. ev doğrudan Yükselen'den başlıyor; evler saat yönünün tersine ilerliyor.
Dört köşe (ASC/IC/DSC/MC) çizgi ve etiketle işaretli.

**Noktalara tıklama.** Gezegenlerde olan davranış hesaplanmış noktalara da
geldi: tıklayınca o noktanın açıları çarkta vurgulanıyor, diğerleri soluklaşıyor.

**Yönetici girişi.** Artık seçilince **daima parola soruyor**. Sunucuda
`ADMIN_SIFRE` tanımlı değilse bunu açıkça söylüyor — önceden sessizce içeri
alıyordu ve koruma var sanılıyordu.

**Misafir tasarımı.** Karşılama bloğu eklendi: haritanın hazır olduğu bilgisi,
üç kutuluk özet (tekrar eden tema / dile gelen yan / karar eşiği) ve ne
yapabileceğini anlatan kısa yönerge.

**Prompt.** "Haritanızda", "verilere göre", "analiz gösteriyor ki" gibi
girizgâhlar yasaklandı; hesabın varlığından bile söz edilmiyor. Yasaklı kelime
listesi eklendi (harita, gezegen, burç, ev, derece, açı, transit, modül,
deklinasyon ve bütün gezegen adları).

Ortam değişkenlerinin tamamı `RENDER_ENV.txt` dosyasında.

## v4.1 — Misafir: bütün kategoriler, sıfır teknik terim

Misafir artık **on kategoriyi de** görüyor; hiçbirinde terim geçmiyor.

| İç modül | Misafirin gördüğü |
|---|---|
| Hüküm (KD/AD/Berzah) | Tekrar eden döngün |
| Çatal | Şu an neyin arasındasın |
| Kütleler | Seni yöneten eğilim |
| Alan topolojisi | Değişime direncin |
| Hudûd-ı Felek | Görünmeyen bağların |
| Şi'râ Çevrimi | İçinde bulunduğun dönem |
| Kabz / Bast | Toparlanma mı, açılma mı |
| 16 deneme modülü | Karakter dokun |
| Kadim katman | Hayat çağın |
| Human Design | Doğal karar biçimin |

**Tek çağrı, on yorum.** Kategori başına ayrı AI isteği 10 çağrı demekti ve
kotayı hızla yakardı. Hepsi tek istekte, JSON şemasıyla üretiliyor
(`misafir_yorumlari`). Derinlik isteyen kullanıcı kartın altındaki
"Bu konuyu derinleştir" düğmesiyle yalnız o kategori için ek çağrı yapıyor.

**Terim sızıntısı üç yerden kapatıldı:**
1. Prompt — yasaklı kelime listesi (harita, gezegen, burç, ev, derece, açı,
   transit, Human Design ve bütün gezegen adları)
2. Kategori başlıkları — sunucudan tek kaynaktan geliyor
3. Çark — misafirde efsane ve nokta adları sadeleşiyor: "Kara Delik" →
   "Asıl sebep", "Vahdet" → "Toplanma noktası", "Hudûd dışı" → "Sınır dışı"

Doğrulandı: misafir görünümünde `Kara Delik`, `Ak Delik`, `Berzah`,
`Human Design`, `deklinasyon`, `Kabz`, `Hudûd` kelimelerinin **hiçbiri
geçmiyor**; yönetici görünümünde hepsi yerinde.

## v4.2 — Çark: çift çark, tam ekran, denge dağılımı

**Çift çark (bi-wheel).** Profesyonel yazılımların standardı: içeride natal,
dışarıda ikinci bir harita. Üç seçenek — Kapalı · **Bugünkü gökyüzü** ·
**Solar Return**. Dış halka zodyak bandının dışına çiziliyor, böylece iç
çarkın geometrisi hiç bozulmuyor; dış cisimler mavi, geri hareketteler
kırmızı. Transit kipinde dış–iç açı çizgileri de geliyor (sunucuda
`transit_konumlari` + `capraz_acilar_basit`, hafif tutuldu).

**Tam ekran.** Çark mobilde küçük kalıyordu. "⤢ Büyüt" düğmesi çarkı ekranı
kaplayacak biçimde açıyor; katman değişiklikleri açıkken de yansıyor.
Esc veya dışarı tıklama kapatıyor.

**Denge dağılımı.** Her profesyonel haritada bulunan üç ölçü: unsur (ateş /
toprak / hava / su), nitelik (öncü / sabit / değişken) ve yarımküre (iç–dış,
doğu–batı). Klasik yöntem cisim sayar; burada **kütleyle ağırlıklandırılıyor**
çünkü bu modelde her cismin ağırlığı farklı — ham sayım parantezde veriliyor.

### Yakalanan iki hata

**Sınıf çakışması.** Çift çark düğmelerine verdiğim `.cift` sınıfı, Çatal
bölümündeki iki sütunlu yerleşimin sınıfıyla aynıydı; seçici Çatal içeriğini
de yakalıyordu. `.ccark` olarak ayrıldı.

**`HALKA_SETI[NaN]`.** Yeni düğmeleri harita seçicisiyle aynı şeride koyunca
`.harita` sınıfına bağlı olay dinleyicisi onları da yakalıyor, `data-h`
olmadığı için `+undefined = NaN` çıkıyor ve çark çizilmiyordu. Dinleyici
artık yalnız `data-h` taşıyanlara bağlanıyor.

Ayrıca `transit` alanı sonuç sözlüğüne eklenmemişti (hesaplanıyor ama
gönderilmiyordu) — bu turda üçüncü kez aynı tuzağa düşüldü, doğrulama yakaladı.
