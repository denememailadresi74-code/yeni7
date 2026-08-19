#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BERZAH SERVİSİ — FastAPI uygulaması.
Render.com Web Service olarak dağıtım için tasarlandı (bkz. render.yaml).

Uçlar:
  GET  /                        WEB ARAYÜZÜ (tek dosya, derleme gerektirmez)
  GET  /healthz                 sağlık kontrolü
  GET  /api                     servis kartviziti (JSON)
  POST /api/v1/full             HER ŞEY (v2 + 66-74 + 16 deneme + kadim + HD)
  POST /api/v1/berzah2          yalnız v2 kütle motoru (KD/AD/B)
  POST /api/v1/kabzbast         yalnız 66-74 (Kabz/Bast v1)
  POST /api/v1/deneme           yalnız 16 deneme modülü
  POST /api/v1/kadim            İsim Tecellîsi + Kadim Lab + Hüviyet Mührü
  POST /api/v1/hd               Human Design
  POST /api/v1/ai-context       mevcut Astro Pro AI sohbetine kanıt kartları
"""
from __future__ import annotations
import os
import time

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse

from .schemas import (BirthInput, IliskiInput, SohbetInput, BolumInput,
                      KisiselInput, DinamikInput, RektifikasyonInput)
from .astro import (build_chart, jd_to_iso, chart_at_jd,
                    solar_return_jd, CORE10)
from .circular import fmt_lon
from .engine_mass import full_v2
from .engine_kabzbast import run_kabzbast
from .modules_deneme import run_all_deneme
from .modules_kadim import isim_tecellisi, kadim_lab, huviyet_muhru
from .module_hd import human_design
from .relationship import sinastri, kompozit
from .sira import sira_cevrimi
from .hudud import hudud_katmani
from . import ai as ai_mod
from . import oturum as oturum_mod
from . import limit as limit_mod
import secrets as _secrets
from fastapi import Request

VERSION = "ZÎC v4.2 · İsa ile astrolojiye farklı bakış"

app = FastAPI(
    title="BERZAH Servisi",
    version="2.0.0",
    description=("Kütle motoru (KD/AD/Berzah) + Kabz/Bast v1 (modül 66-74) + "
                 "16 deneme modülü + Kadim Arap–Osmanlı katmanı + Human Design. "
                 "Astro Pro v9.2.4'ten ayrıştırılmış, bağımsız hesap mikroservisi."))

# CORS: varsayılan açık ama ortam değişkeniyle daraltılabilir. Servis kendi
# arayüzünü sunduğu için üretimde kendi alan adınıza kısmanız önerilir:
#   CORS_ORIGINS=https://siteniz.onrender.com
# Arayüz servisin kendisinden sunulduğu için çapraz kaynak erişimine gerek
# yoktur. Varsayılan artık KAPALI; başka bir siteden çağırmak gerekirse
# CORS_ORIGINS ile açıkça izin verilir (CORS_ORIGINS=* eski davranışı verir).
_ORIGINS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
if _ORIGINS:
    app.add_middleware(CORSMiddleware, allow_origins=_ORIGINS,
                       allow_methods=["*"], allow_headers=["*"])


@app.middleware("http")
async def _erisim_ara_katman(request: Request, call_next):
    """
    Erişim anahtarı tanımlıysa tüm API ve arayüz kapalıdır. Sağlık kontrolü
    (Render'ın kullandığı /healthz) her zaman açık bırakılır.
    """
    yol = request.url.path
    if ERISIM_ANAHTARI and yol not in ("/healthz",):
        verilen = (request.headers.get("x-zic-anahtar")
                   or request.query_params.get("anahtar") or "")
        if not _secrets.compare_digest(str(verilen), ERISIM_ANAHTARI):
            from fastapi.responses import JSONResponse, HTMLResponse
            if yol == "/":
                return HTMLResponse(
                    "<!doctype html><meta charset='utf-8'>"
                    "<title>ZÎC</title>"
                    "<body style=\"font-family:system-ui;padding:40px;"
                    "background:#F0EEE8;color:#14110F\">"
                    "<h1 style='font-size:20px'>Erişim anahtarı gerekli</h1>"
                    "<p>Bağlantıya <code>?anahtar=…</code> ekleyin.</p></body>",
                    status_code=401)
            return JSONResponse({"detail": "Erişim anahtarı gerekli."},
                                status_code=401)
    return await call_next(request)


# X-Forwarded-For'a ancak GERÇEKTEN bir vekil arkasındaysak güvenilir.
# Render'da ZIC_TRUST_PROXY=1 verin. Doğrudan açıkta çalışırken kapalı
# kalmalı: aksi hâlde istemci başlığı uydurup kendini her istekte başka
# biri gibi gösterir ve IP tabanlı her sınır anlamsızlaşır.
TRUST_PROXY = os.environ.get("ZIC_TRUST_PROXY", "").strip().lower() in ("1", "true", "evet")
PROXY_HOPS = max(1, int(os.environ.get("ZIC_PROXY_HOPS", "1")))


def _ip(req: Request) -> str:
    """
    İstemci kimliği.

    KRİTİK DÜZELTME: önceden X-Forwarded-For'un EN SOLDAKİ değeri alınıyordu.
    O değeri istemci kendisi yazabilir; sızma testinde başlığı her istekte
    değiştirerek 40 parola denemesinin hiçbiri engellenmedi — kaba kuvvet
    koruması tamamen atlatılabiliyordu.

    Doğrusu EN SAĞDAN saymaktır: zincirin sağ ucundaki değerler, isteği
    gerçekten gören güvenilir vekiller tarafından EKLENİR; istemcinin
    uydurduğu değerler sola itilir. Tek vekil arkasında (Render) sağdan
    birinci değer, vekilin doğrudan gördüğü gerçek istemci adresidir.
    """
    if TRUST_PROXY:
        xff = req.headers.get("x-forwarded-for", "")
        parcalar = [p.strip() for p in xff.split(",") if p.strip()]
        if parcalar:
            return parcalar[-min(PROXY_HOPS, len(parcalar))]
    return req.client.host if req.client else "bilinmiyor"


def _sinir(req: Request, kova: str) -> None:
    # "_kuresel" ile biten kovalar tek bir sayaç kullanır: istemci kimliğinden
    # bağımsızdır, dolayısıyla başlık sahteciliğiyle atlatılamaz.
    kimlik = "hepsi" if kova.endswith("_kuresel") else _ip(req)
    ok, kalan = limit_mod.kontrol(kova, kimlik)
    if not ok:
        raise HTTPException(
            status_code=429,
            detail=f"Çok fazla istek. {kalan // 60 + 1} dakika sonra tekrar deneyin.")


def _rektifiye_et(inp: BirthInput):
    """
    Kullanıcı seçtiyse ve yeterli olay verdiyse doğum saatini olaylardan çözer.
    Sonuç 'belirsiz' ise SAAT DEĞİŞTİRİLMEZ — yanlış saatle analiz üretmek,
    belirsiz saatle üretmekten kötüdür.
    """
    from .rektifikasyon import rektifikasyon
    ol = [o if isinstance(o, dict) else o.model_dump() for o in (inp.olaylar or [])]
    ol = [o for o in ol if o.get("tarih")]
    if not inp.rektifiye or len(ol) < 3:
        return None, inp.hour, inp.minute
    r = rektifikasyon(inp.year, inp.month, inp.day, inp.hour, inp.minute,
                      inp.lat, inp.lng, ol, inp.tz_name, inp.tz_offset,
                      inp.house_system)
    if r.get("onerilen_saat"):
        hh, mm = (int(x) for x in r["onerilen_saat"].split(":"))
        return r, hh, mm
    return r, inp.hour, inp.minute


@app.post("/api/v1/rektifikasyon")
def api_rektifikasyon(inp: RektifikasyonInput, request: Request):
    _sinir(request, "agir")
    """Doğum saatini hayat olaylarından geri çözer (tek başına kullanım)."""
    from .rektifikasyon import rektifikasyon
    ol = [o.model_dump() for o in inp.olaylar]
    if len(ol) < 3:
        raise HTTPException(status_code=422,
                            detail="En az 3 tarihli olay gerekiyor.")
    try:
        return rektifikasyon(inp.year, inp.month, inp.day, inp.hour, inp.minute,
                             inp.lat, inp.lng, ol, inp.tz_name, inp.tz_offset,
                             inp.house_system, inp.pencere_dk, inp.adim_dk)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Rektifikasyon: {e}")


def _chart(inp: BirthInput):
    try:
        return build_chart(inp.year, inp.month, inp.day, inp.hour, inp.minute,
                           inp.lat, inp.lng, inp.tz_name, inp.tz_offset,
                           label=inp.name, house_system=inp.house_system)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Harita kurulamadı: {e}")


@app.get("/healthz")
def healthz():
    """Efemeris kipini de bildirir — 'seas_18.se1 not found' teşhisi için."""
    import swisseph as swe
    from . import astro as _a
    ephe_var = os.path.isdir(_a._EPHE_DIR) and any(
        f.endswith(".se1") for f in os.listdir(_a._EPHE_DIR)) \
        if os.path.isdir(_a._EPHE_DIR) else False
    return {"ok": True, "service": VERSION, "ts": time.time(),
            "efemeris": {"kip": "SWIEPH" if _a.EPHFLAG & swe.FLG_SWIEPH else "MOSEPH",
                         "dizin": _a._EPHE_DIR, "se1_dosyalari_var": ephe_var}}


_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


@app.get("/", response_class=HTMLResponse)
def arayuz():
    """Web arayüzü. Dosya yoksa servis kartvizitine düşer."""
    index = os.path.join(_STATIC, "index.html")
    if os.path.isfile(index):
        return FileResponse(index, media_type="text/html; charset=utf-8")
    return HTMLResponse("<h1>BERZAH Servisi</h1><p>Arayüz dosyası bulunamadı. "
                        "API için <a href='/docs'>/docs</a>.</p>")


@app.get("/api")
def root():
    return {"service": VERSION,
            "arayuz": "/",
            "endpoints": ["/api/v1/full", "/api/v1/berzah2", "/api/v1/kabzbast",
                          "/api/v1/deneme", "/api/v1/kadim", "/api/v1/hd",
                          "/api/v1/ai-context", "/docs"],
            "not": "POST gövdesi için /docs içindeki BirthInput şemasına bakın."}


@app.post("/api/v1/tz-check")
def api_tz_check(inp: BirthInput):
    """
    Hesaplamadan ÖNCE saat dilimini ve koordinatı doğrula.
    Arayüz bunu canlı çağırır; kullanıcı UTC ofsetini ve yaz saati durumunu
    haritayı kurmadan görür. Sessiz saat dilimi hatasının panzehri budur.
    """
    import datetime as dt
    from .astro import resolve_tz
    try:
        when = dt.datetime(inp.year, inp.month, inp.day, inp.hour, inp.minute)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=f"Geçersiz tarih/saat: {e}")
    try:
        off, kaynak = resolve_tz(inp.lat, inp.lng, when, inp.tz_name, inp.tz_offset)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    utc = when - dt.timedelta(hours=off)
    uyarilar = []
    if kaynak.startswith("⚠"):
        uyarilar.append(kaynak)
    if abs(inp.lat) > 66.5:
        uyarilar.append("Kutup dairesi ötesi — Placidus tanımsız, Whole Sign kullanılacak.")
    # Boylam ile saat dilimi tutarlılığı: 1 saat = 15° boylam
    beklenen = inp.lng / 15.0
    if abs(beklenen - off) > 3.0:
        uyarilar.append(
            f"Boylam {inp.lng:.2f}° güneş saati olarak UTC{beklenen:+.1f} demek, "
            f"ama seçilen dilim UTC{off:+.1f}. Koordinat ile saat dilimi uyuşmuyor "
            "olabilir — doğu/batı işaretini kontrol edin.")
    return {"yerel_saat": when.strftime("%d.%m.%Y %H:%M"),
            "utc_ofseti": off,
            "utc_karsiligi": utc.strftime("%d.%m.%Y %H:%M") + " UTC",
            "kaynak": kaynak,
            "enlem": inp.lat, "boylam": inp.lng,
            "uyarilar": uyarilar}


@app.post("/api/v1/berzah2")
def api_berzah2(inp: BirthInput):
    ch = _chart(inp)
    return {"girdi": {"an": jd_to_iso(ch.jd_ut), "tz": ch.tz_offset, "tz_kaynak": ch.tz_source},
            "berzah_v2": full_v2(ch)}


@app.post("/api/v1/kabzbast")
def api_kabzbast(inp: BirthInput):
    ch = _chart(inp)
    return {"girdi": {"an": jd_to_iso(ch.jd_ut), "tz": ch.tz_offset, "tz_kaynak": ch.tz_source},
            "kabzbast_v1": run_kabzbast(ch, days=inp.days, sr_year=inp.sr_year)}


@app.post("/api/v1/deneme")
def api_deneme(inp: BirthInput):
    ch = _chart(inp)
    return {"girdi": {"an": jd_to_iso(ch.jd_ut), "tz": ch.tz_offset, "tz_kaynak": ch.tz_source},
            "deneme": run_all_deneme(ch, months=inp.months)}


@app.post("/api/v1/kadim")
def api_kadim(inp: BirthInput):
    ch = _chart(inp)
    den = run_all_deneme(ch, months=inp.months)
    v2 = full_v2(ch)
    out = {"kadim_lab": kadim_lab(ch),
           "huviyet_muhru": huviyet_muhru(ch, den, v2)}
    if inp.isim:
        out["isim_tecellisi"] = isim_tecellisi(ch, inp.isim, inp.anne)
    return {"girdi": {"an": jd_to_iso(ch.jd_ut)}, "kadim": out}


@app.post("/api/v1/hd")
def api_hd(inp: BirthInput):
    ch = _chart(inp)
    return {"girdi": {"an": jd_to_iso(ch.jd_ut)}, "human_design": human_design(ch)}


@app.post("/api/v1/full")
def api_full(inp: BirthInput, request: Request):
    _sinir(request, "agir")
    rekt, s_h, s_mi = _rektifiye_et(inp)
    if rekt and (s_h, s_mi) != (inp.hour, inp.minute):
        inp = inp.model_copy(update={"hour": s_h, "minute": s_mi})
    ch = _chart(inp)
    v2 = full_v2(ch)
    kb = run_kabzbast(ch, days=inp.days, sr_year=inp.sr_year)
    den = run_all_deneme(ch, months=inp.months)
    kad = {"kadim_lab": kadim_lab(ch),
           "huviyet_muhru": huviyet_muhru(ch, den, v2)}
    if inp.isim:
        # deneme çıktısındaki mizan/vahdet yeniden hesaplanmasın
        kad["isim_tecellisi"] = isim_tecellisi(ch, inp.isim, inp.anne,
                                               mz=den.get("mizan"), vh=den.get("vahdet"))
    # Solar Return haritasının KENDİ alanı — halkada ayrı katman olarak seçilir.
    solar = None
    if inp.sr_year:
        try:
            sjd = solar_return_jd(ch, inp.sr_year)
            sch = chart_at_jd(sjd, ch.lat, ch.lng, f"SR {inp.sr_year}",
                              inp.house_system)
            solar = {"yil": inp.sr_year, "an": jd_to_iso(sjd),
                     # topoloji=False: SR haritası halkada çizilir, havza/eşik
                     # analizi natal harita üzerinden yapılır. Tekrar hesap yok.
                     "berzah_v2": full_v2(sch, topoloji=False)}
        except Exception as e:
            solar = {"yil": inp.sr_year, "hata": str(e)[:200]}
    # Çift çark için o anki gök konumları (hafif)
    try:
        from .engine_mass import transit_konumlari, capraz_acilar_basit
        tr = transit_konumlari(ch)
        tr["acilar"] = capraz_acilar_basit(
            [(ch.bodies[k].name_tr, ch.bodies[k].lon) for k in CORE10]
            + [("Yükselen", ch.asc), ("MC", ch.mc)], tr["cisimler"])
    except Exception as e:
        tr = {"hata": str(e)[:150]}
    # HUDÛD-I FELEK — deklinasyon katmanı ve küresel alan
    try:
        hudud = hudud_katmani(ch)
    except Exception as e:
        hudud = {"hata": str(e)[:200]}
    # ŞİRÂ ÇEVRİMİ — ikili yıldız saati ve sekiz alan önerisi
    try:
        sira = sira_cevrimi(ch, v2.get("alan_topolojisi"), inp.isim, inp.anne)
    except Exception as e:
        sira = {"hata": str(e)[:200]}
    sonuc = {"servis": VERSION,
             "girdi": {"ad": inp.name, "an": jd_to_iso(ch.jd_ut),
                       "tz": ch.tz_offset, "tz_kaynak": ch.tz_source,
                       "ev_sistemi": ch.house_system},
             "berzah_v2": v2,
            "solar_v2": solar,
            "hudud_felek": hudud,
            "transit": tr,
            "sira_cevrimi": sira,
            "kabzbast_v1_m66_74": kb,
            "deneme_modulleri": den,
             "kadim_katman": kad,
             "human_design": human_design(ch)}
    # Kişiselleştirme ARKA PLANDA, aynı istekte tamamlanır. v3.1'de arayüz
    # önce şablon metni gösterip sonra ayrı bir çağrıyla değiştiriyordu;
    # çağrı düşünce kullanıcı ekranda ham hata görüyordu. Artık tek seferde
    # biter; başarısız olursa şablon metin sessizce kalır.
    # Halkada gösterilecek hesaplanmış noktaları topla ve gezegenlerle
    # açılarını çıkar — kullanıcı bunları çark üzerinde gezegen gibi görecek.
    try:
        from .engine_mass import nokta_acilari
        ek = []
        krn = den.get("krn", {})
        if krn.get("KRN"):
            ek.append({"ad": "Kader Rezonansı", "kod": "KRN",
                       "lon": krn["KRN"]["lon"], "glif": "⊕"})
            ek.append({"ad": "Anti-KRN", "kod": "aKRN",
                       "lon": krn["Anti_KRN"]["lon"], "glif": "⊖"})
        vh = (den.get("vahdet") or {}).get("vahdet_noktasi")
        if vh:
            ek.append({"ad": "Vahdet", "kod": "VHD", "lon": vh["lon"], "glif": "✦"})
        sv = (den.get("suveyda") or {}).get("suveyda")
        if sv:
            ek.append({"ad": "Süveyda", "kod": "SVY", "lon": sv["lon"], "glif": "♥"})
        ic = (den.get("nokta_i_icabet") or {}).get("icabet")
        if ic:
            ek.append({"ad": "İcâbet", "kod": "İCB", "lon": ic["lon"], "glif": "▲"})
        nk = (den.get("nokta_i_noksan") or {}).get("noksan")
        if nk:
            ek.append({"ad": "Noksan", "kod": "NKS", "lon": nk["lon"], "glif": "▽"})
        ay = (den.get("ayna_ekseni") or {}).get("eksen")
        if ay:
            ek.append({"ad": "Ayna Ekseni", "kod": "AYN", "lon": ay["lon"], "glif": "⇔"})
        sr = (sira or {}).get("sira_a", {}).get("dogumda", {})
        if sr.get("lon") is not None:
            ek.append({"ad": "Şi'râ", "kod": "ŞRA", "lon": sr["lon"], "glif": "★"})
        v2["noktalar"] = (v2.get("noktalar") or []) + ek
        for n in v2["noktalar"]:
            n["ev"] = ch.house(n["lon"])
            n["konum"] = fmt_lon(n["lon"])
        v2["nokta_acilari"] = nokta_acilari(ch, v2["noktalar"])
    except Exception as e:
        v2["nokta_acilari"] = {"hata": str(e)[:150]}

    if rekt:
        sonuc["rektifikasyon"] = rekt
    if inp.rol == "misafir":
        # Misafir BÜTÜN kategorileri görür ama ham veriyi almaz: her kategori
        # AI tarafından terimsiz bir yoruma çevrilir ve yalnız o yorum gider.
        try:
            sonuc["misafir_kategoriler"] = ai_mod.misafir_yorumlari(
                sonuc, "Kişisel", inp.model)
        except Exception as e:
            sonuc["misafir_kategoriler"] = {"_hata": str(e)[:200]}
        kimlik = oturum_mod.kaydet(sonuc, "Kişisel")
        pay = oturum_mod.misafir_payi(sonuc)
        pay["oturum"] = kimlik
        return pay
    if inp.yorumla:
        try:
            sonuc["kisisel"] = ai_mod.kisisellestir(sonuc, "Kişisel", inp.model)
        except Exception:
            sonuc["kisisel"] = {}
    return sonuc


@app.get("/api/v1/misafir-kategoriler")
def api_misafir_kategoriler():
    """Misafir kategorilerinin kimlik ve başlıkları — arayüz sırayı buradan alır."""
    return {"kategoriler": [{"kod": k, "ad": ad}
                            for k, ad, _o in ai_mod.MISAFIR_KATEGORI]}


@app.get("/api/v1/yerler")
def api_yerler():
    """81 il ve 1037 ilçenin koordinatları — arayüz doğum yeri seçicisi."""
    yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "yerler.json")
    if not os.path.isfile(yol):
        raise HTTPException(status_code=500, detail="Yer verisi bulunamadı.")
    return FileResponse(yol, media_type="application/json")


@app.post("/api/v1/iliski")
def api_iliski(inp: IliskiInput, request: Request):
    _sinir(request, "agir")
    """Sinastri veya kompozit. Kompozitte ilişkinin kendi BERZAH haritası kurulur."""
    ca, cb = _chart(inp.a), _chart(inp.b)
    ad_a, ad_b = inp.a.name or "A", inp.b.name or "B"
    ortak = {"servis": VERSION,
             "girdi": {"mod": inp.mod, "A": {"ad": ad_a, "an": jd_to_iso(ca.jd_ut),
                                             "tz": ca.tz_offset, "tz_kaynak": ca.tz_source},
                       "B": {"ad": ad_b, "an": jd_to_iso(cb.jd_ut),
                             "tz": cb.tz_offset, "tz_kaynak": cb.tz_source},
                       "an": jd_to_iso(ca.jd_ut), "tz": ca.tz_offset,
                       "tz_kaynak": ca.tz_source, "ev_sistemi": ca.house_system}}
    if inp.mod == "kompozit":
        ortak["kompozit"] = kompozit(ca, cb, ad_a, ad_b)
    else:
        ortak["sinastri"] = sinastri(ca, cb, ad_a, ad_b)
    ortak["A_berzah"] = full_v2(ca)
    ortak["B_berzah"] = full_v2(cb)   # her iki kişi kendi topolojisini alır
    # Ek katmanlar artık HER İKİ kişi için de uygulanır (v2.7). Önceden yalnız
    # kişisel modda ve yalnız A için hesaplanıyordu; ilişki modunda hiç yoktu.
    if inp.a.isim:
        ortak["A_isim"] = isim_tecellisi(ca, inp.a.isim, inp.a.anne)
    if inp.b.isim:
        ortak["B_isim"] = isim_tecellisi(cb, inp.b.isim, inp.b.anne)
    for etiket, kis, gir in (("A", ca, inp.a), ("B", cb, inp.b)):
        if not gir.sr_year:
            continue
        ortak[f"{etiket}_solar"] = run_kabzbast(
            kis, days=180, sr_year=gir.sr_year).get("solar_return")
        try:
            sjd = solar_return_jd(kis, gir.sr_year)
            sch = chart_at_jd(sjd, kis.lat, kis.lng, f"SR {gir.sr_year}",
                              gir.house_system)
            ortak[f"{etiket}_solar_v2"] = {"yil": gir.sr_year, "an": jd_to_iso(sjd),
                                           "berzah_v2": full_v2(sch, topoloji=False)}
        except Exception:
            pass
    # İlişki modunda da Hüküm/Çatal satırları kişiselleştirilir; v3.2'de yalnız
    # kişisel modda çalışıyordu ve sinastri/kompozit şablon metinle kalıyordu.
    if inp.rol == "misafir":
        mod_ad = "Sinastri" if inp.mod == "sinastri" else "Kompozit"
        try:
            ortak["misafir_kategoriler"] = ai_mod.misafir_yorumlari(
                ortak, mod_ad, inp.a.model)
        except Exception as e:
            ortak["misafir_kategoriler"] = {"_hata": str(e)[:200]}
        kimlik = oturum_mod.kaydet(ortak, mod_ad)
        pay = oturum_mod.misafir_payi(ortak)
        pay["oturum"] = kimlik
        pay["girdi"]["mod"] = inp.mod
        return pay
    if getattr(inp.a, "yorumla", True):
        try:
            ortak["kisisel"] = ai_mod.kisisellestir(
                ortak, "Sinastri" if inp.mod == "sinastri" else "Kompozit",
                inp.a.model)
        except Exception:
            ortak["kisisel"] = {}
    return ortak


@app.get("/api/v1/ai-health")
def api_ai_health(request: Request):
    _sinir(request, "ai")
    """Gateway ayarlarını doğrular — Render'da kurulum sonrası buraya bakın."""
    return ai_mod.saglik()


ADMIN_SIFRE = os.environ.get("ADMIN_SIFRE", "")
# Siteye erişim anahtarı: tanımlıysa arayüz ve API'nin tamamı kapalı hâle gelir.
# Servis herkese açık bir URL'de duruyor ve her analiz AI kotası harcıyor;
# bu anahtar, bağlantıyı bilen herkesin kotayı yakmasını engeller.
ERISIM_ANAHTARI = os.environ.get("ZIC_ERISIM_ANAHTARI", "")


def _erisim_kontrol(request: "Request") -> None:
    if not ERISIM_ANAHTARI:
        return
    verilen = (request.headers.get("x-zic-anahtar")
               or request.query_params.get("anahtar") or "")
    if not _secrets.compare_digest(str(verilen), ERISIM_ANAHTARI):
        raise HTTPException(status_code=401,
                            detail="Erişim anahtarı gerekli.")


@app.get("/api/v1/rol-bilgi")
def api_rol_bilgi():
    """Yönetici girişinin parola isteyip istemediğini bildirir."""
    return {"parola_gerekli": bool(ADMIN_SIFRE),
            "not": ("ADMIN_SIFRE ortam değişkeni tanımlı değilse yönetici "
                    "girişi korumasızdır; rol yalnız görünüm ayrımı olur.")}


@app.post("/api/v1/rol-dogrula")
def api_rol_dogrula(govde: dict, request: Request):
    if not ADMIN_SIFRE:
        return {"ok": True, "not": "Parola tanımlı değil, giriş serbest."}
    _sinir(request, "auth")            # IP başına: 15 dakikada 5 deneme
    # IP tabanlı sınır ilkece atlatılabilir (vekil başlığı, IPv6 havuzu, botnet).
    # Bu yüzden parola için IP'den BAĞIMSIZ küresel bir tavan da var: kaynağı
    # ne olursa olsun 15 dakikada en fazla 20 başarısız deneme.
    _sinir(request, "auth_kuresel")
    # compare_digest: uzunluk ve içerik farkını sabit sürede karşılaştırır
    if _secrets.compare_digest(str(govde.get("parola", "")), ADMIN_SIFRE):
        limit_mod.sifirla("auth", _ip(request))
        return {"ok": True}
    raise HTTPException(status_code=401, detail="Parola hatalı.")


@app.get("/api/v1/ai-models")
def api_ai_models():
    """Gateway'deki modelleri listeler — arayüzdeki danışman seçici bunu kullanır."""
    try:
        return ai_mod.modelleri_getir()
    except ai_mod.OranSiniri as e:
        raise HTTPException(status_code=429, detail=str(e))
    except ai_mod.AIHatasi as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.post("/api/v1/chat")
def api_chat(inp: SohbetInput, request: Request):
    _sinir(request, "ai")
    """Analiz JSON'u üzerinden astroloji danışmanı yanıtı."""
    analiz, mod = inp.analiz, inp.mod
    if inp.oturum:
        o = oturum_mod.getir(inp.oturum)
        if not o:
            raise HTTPException(status_code=410,
                                detail="Oturum süresi doldu. Analizi yeniden çalıştırın.")
        analiz, mod = o["analiz"], o["mod"]
    if not analiz:
        raise HTTPException(status_code=422, detail="Analiz verisi yok.")
    try:
        baglam = ai_mod.baglam_ozeti(analiz, mod)
        metin, protokol, devam = ai_mod.danisman_yaniti(
            inp.soru, baglam, [m.model_dump() for m in inp.gecmis],
            mod, inp.model)
        # Gerçekten KULLANILAN model bildirilir. Önceden istenen model
        # yansıtılıyordu; izin verilmeyen bir model ikame edilse bile yanıt
        # onu kullanmış gibi görünüyor, kısıtlamanın çalışıp çalışmadığı
        # dışarıdan anlaşılamıyordu.
        return {"yanit": metin, "protokol": protokol,
                "model": ai_mod.izinli_model(inp.model),
                "devam_turu": devam, "baglam_karakter": len(baglam)}
    except ai_mod.OranSiniri as e:
        raise HTTPException(status_code=429, detail=str(e))
    except ai_mod.AIHatasi as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.post("/api/v1/chat-bolum")
def api_chat_bolum(inp: BolumInput, request: Request):
    _sinir(request, "ai")
    """Tek bölüm için odaklı danışman analizi — bölüm başlığındaki AI düğmesi."""
    analiz, mod = inp.analiz, inp.mod
    if inp.oturum:
        o = oturum_mod.getir(inp.oturum)
        if not o:
            raise HTTPException(status_code=410, detail="Oturum süresi doldu.")
        analiz, mod = o["analiz"], o["mod"]
    try:
        baslik, metin, protokol = ai_mod.bolum_analizi(
            inp.bolum, analiz, mod, inp.model)
        return {"baslik": baslik, "yanit": metin, "protokol": protokol}
    except ai_mod.OranSiniri as e:
        raise HTTPException(status_code=429, detail=str(e))
    except ai_mod.AIHatasi as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.post("/api/v1/dinamik")
def api_dinamik(inp: DinamikInput, request: Request):
    _sinir(request, "agir")
    """
    A · YÜRÜYEN BERZAH — eşiğin zaman içindeki yörüngesi ve çatallanma takvimi.
    Ayrı uçta: tarama birkaç yüz efemeris çağrısı ister, ana analizi yavaşlatmaz.
    """
    from .engine_mass import compute_masses
    from .field_dynamics import yuruyen_berzah
    ch = _chart(inp)
    ms = compute_masses(ch)
    try:
        return {"girdi": {"an": jd_to_iso(ch.jd_ut), "yil": inp.yil},
                "yuruyen_berzah": yuruyen_berzah(ch, ms, yil=inp.yil)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dinamik tarama başarısız: {e}")


@app.post("/api/v1/kisisellestir")
def api_kisisellestir(inp: KisiselInput, request: Request):
    _sinir(request, "ai")
    """Hüküm ve Çatal satırlarını haritaya özgü hâle getirir (arka planda)."""
    try:
        return {"alanlar": ai_mod.kisisellestir(inp.analiz, inp.mod, inp.model)}
    except ai_mod.OranSiniri as e:
        raise HTTPException(status_code=429, detail=str(e))
    except ai_mod.AIHatasi as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.post("/api/v1/ai-context")
def api_ai_context(inp: BirthInput):
    """Mevcut Astro Pro AI sohbet katmanına verilecek kompakt kanıt kartları."""
    ch = _chart(inp)
    v2 = full_v2(ch)
    kb = run_kabzbast(ch, days=inp.days, sr_year=inp.sr_year)
    cards = []

    def add(cid, baslik, satirlar):
        cards.append({"id": f"BERZAH-{cid}", "family": "İcat · BERZAH Modeli",
                      "baslik": baslik, "kanit": satirlar})

    b = v2.get("berzah")
    if b:
        add("V2-CEKIRDEK", "Kütle Motoru — KD/AD/Berzah",
            [f"KD {v2['KD']['konum']} (ev {v2['KD']['ev']}) · AD {v2['AD']['konum']}",
             f"Berzah {b['konum']} ev {b['ev']} · {b['tur']} · asimetri {b['asimetri']}",
             f"İki deniz: {b['iki_deniz']['a']} ↔ {b['iki_deniz']['b']}",
             f"Çatalın cümlesi: {b['catalin_cumlesi']}",
             f"Berzah hamlesi: {b['berzah_hamlesi']}"])
    if v2.get("kurtarici"):
        k = v2["kurtarici"][0]
        add("KURTARICI", "Altın Açı Kapısı (137.508°)",
            [f"{k['gezegen']} KD'ye {k['aci']}° — talimat bu gezegenden yazılır"])
    add("KABZBAST", "Kabz/Bast Ekseni (m66-67)",
        [kb["m66_67_kabz_bast"]["eksen"]["kutup"],
         f"Σκ·m = {kb['m66_67_kabz_bast']['eksen']['net_egrilik']}"])
    if kb["m68_einstein_rosen"]:
        br = kb["m68_einstein_rosen"][0]
        add("KOPRU", "Birincil Einstein–Rosen Köprüsü (m68)", [br["cumle"]])
    add("GECIT", "Tayy-i Mekân Pencereleri (m74)",
        [f"{w['tarih']} S={w['gecit_skoru']} C={w['C']} ρ/ρc={w['rho_orani']}"
         for w in kb["m74_gecit"]["pencereler"][:5]] or ["pencere yok"])
    add("528HZ", "528 Hz Harmonik İmza (m71)",
        [f"Kök ton {kb['m71_528hz']['kok_ton']} = {kb['m71_528hz']['kok_hz']} Hz"])
    return {"kartlar": cards,
            "sistem_notu": ("Model dili semboliktir; 'kara delik/LQC/528Hz' "
                            "fiziksel nedensellik iddiası değildir. Kartları "
                            "danışan diline çevirirken ölçülü konuş.")}
