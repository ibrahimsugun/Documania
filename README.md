# belgeee — Akıllı Çalışan Belge Yönetim Sistemi

Çalışanlardan gelen belgeleri **içeriğinden** anlayan, kime ait olduğunu bulan, hatalı
gönderimleri kurallar dahilinde fiziksel olarak düzenleyen, emin olamadığında insana soran
ve yaptığı her işi izlenebilir biçimde loglayan bir belge yönetim platformu.

> **Durum:** uygulama yazıldı — PRD'deki 155 gereksinimin hepsi `PLAN.md`'de ✅ ve testlerle
> kanıtlı. Sırada faz kapanış denetimleri var; Faz 3'ün kapanışı gerçek sunucu ve alan adı bekler
> (production dağıtımı bu deponun sınırı dışında). Güncel durum ve kanıt: `PLAN.md` §0 ve §K.

## Belgeler

| Dosya | Ne için |
|---|---|
| [`urun-gereksinim-dokumani-PRD.md`](urun-gereksinim-dokumani-PRD.md) | **Ne yapılacak** — 155 numaralı gereksinim, 14 modül, 4 faz, kabul kriterleri, karar tabloları, veri modeli, kabul senaryoları |
| [`MASTER-PROMPT.md`](MASTER-PROMPT.md) | **Nasıl yapılacak** — K1–K18 kilitli ürün kararları, yığın, contract-first sıra, sınırlar |
| [`CONVENTIONS.md`](CONVENTIONS.md) | **"Bitti" ne demek** — DoD kapısı (exit code'larla), git, handoff, kanıt disiplini, gizlilik |
| [`PLAN.md`](PLAN.md) | **Neredeyiz** — faz/modül/gereksinim durum tabloları, §G iş kırılımı, §K kanıt geçmişi |
| [`HANDOFF.md`](HANDOFF.md) | Pencereler arası köprü — her görev kapanışında blok eklenir |
| [`CLAUDE.md`](CLAUDE.md) | Her pencerenin otomatik okuduğu kısa çıpa |
| [`TASK-RUNNER-PROMPT.md`](TASK-RUNNER-PROMPT.md) | Bir pencerenin görevini nasıl yürüttüğü |
| [`run-loop.sh`](run-loop.sh) | Otonom döngü sürücüsü |
| [`docs/UYGULAMA-PLANI-KAYNAK.md`](docs/UYGULAMA-PLANI-KAYNAK.md) | İlk uygulama planı — tarihsel kaynak, taşınmaz |
| [`docs/YEDEKLEME.md`](docs/YEDEKLEME.md) | Gece yedeği, sunucu dışı kopya ve geri yükleme prosedürü (`scripts/backup.sh`, `scripts/restore.sh`) |

## Nexa Panel ile izleme

Panel `~/Desktop/Claude_Loop_Controller-main` klasöründedir ve bu projeyi **yalnızca okur**.

```bash
node C:/Users/Hobbie/Desktop/Claude_Loop_Controller-main/server.mjs
```

Panel açılınca (`http://127.0.0.1:4545`) üst çubuktaki **📁 proje seç** rozetine tıkla ve
listeden **belgeee**'yi seç. Panel bu klasörü kendisi keşfeder (skor 14). Seçim kalıcıdır.

Kayıtlı seçimi değiştirmeden tek seferlik bağlanmak istersen:

```bash
DASH_PROJECT=C:/Users/Hobbie/Desktop/belgeee node C:/Users/Hobbie/Desktop/Claude_Loop_Controller-main/server.mjs
```

### Kurulumun doğrulandığı noktalar

Tabloda iki ölçüm yan yana durur:

- **Yapım öncesi (2026-09-05):** kurulum bittiğinde, `tm 1` başlamadan panelin kendi
  ayrıştırıcılarıyla alınan ölçüm. Tarihsel kayıttır, değerleri güncellenmez.
- **2026-09-21 (tm 101 kapanışı):** panel çalıştırılmadan, aşağıdaki komutlarla depodan sayıldı.
  Yalnız panelin ölçebildiği iki değer (workspace skoru, teşhis taraması) yeniden ölçülmedi.

Güncel durumun asıl kaynağı `PLAN.md` §0 ve Task Master'dır. Bu tablo yeniden sayılmadıkça
onların gerisinde kalır.

| Kontrol | Yapım öncesi — 2026-09-05 | 2026-09-21 — tm 101 kapanışı |
|---|---|---|
| Workspace işaretleri | 9/11 (taskmaster, planMd, runLoop, claudeMd, masterPrompt, conventions, handoff, runnerPrompt, git) — skor 14 | Dokuz işaretin dosyası yerinde; skor yeniden ölçülmedi (panel ölçüsü) |
| PLAN gereksinim satırı | 155 (PRD kimliksiz 0, damgasız 0) | 155: 155 ✅ · 0 ◐ · 0 ⬜, hepsi `✅ → K…` damgalı |
| Faz özet sayıları | 4 fazın hepsi tablolardan sayılan değerle birebir (`plan-count-drift` yok) | Birebir: Faz 0–3 için 102 · 32 · 13 · 8 ✅. Dört fazın "Kapanış" hücresi `AÇIK`: Faz 0–2 kapanış denetimleri tm 97–99'u bekliyor, Faz 3 gerçek sunucu ister |
| §G düz tablo ↔ görev ağacı | 92 ↔ 92 (`plan-not-imported` yok) | 93 ↔ 93 (09.1-b sonradan eklendi, tm 93) |
| Görev izlenebilirliği | 92/92 görev bir PRD kimliğine bağlı (`orphan-task` yok) | 101/101: 93'ü §G kimliğiyle, 4'ü gereksinim kimliğiyle (tm 94–96, 100), 4'ü PRD §5 bölümüyle (tm 97–99, 101) |
| Bağımlılık grafiği | 0 sorun; sıradaki iş `tm 1` | 0 geçersiz bağımlılık (101 görev, 147 bağımlılık); 98 done, 3 pending; sıradaki iş `tm 97` |
| Teşhis taraması | `errors: []`, critical/high bulgu yok | Yeniden ölçülmedi (panel ölçüsü) |

Güncel sütunun sayım komutları (Git Bash; gereksinim desenleri `CONVENTIONS.md` §1.3'tendir, faz
bazında sayım da orada anlatılır):

```bash
grep -cE '^\| [0-9]{2}\.[0-9]+\.[0-9]+ ' PLAN.md          # gereksinim satırı: 155
grep -cE '^\| [0-9]{2}\.[0-9]+\.[0-9]+ .*✅' PLAN.md       # ✅: 155 (◐ ve ⬜ için aynı desen: 0)
sed -n '/^### Düz tablo/,/^## K\./p' PLAN.md | grep -cE '^\| [0-9]{2}\.[0-9]'   # §G dilimi: 93
grep -cE '"title": "(§5|[0-9]{2}\.[0-9])' .taskmaster/tasks/tasks.json          # PRD kimlikli görev: 101
task-master list                                         # Done: 98, Pending: 3
task-master validate-dependencies                        # geçersiz bağımlılık: 0
task-master next                                         # sıradaki iş: #97
```

## Görev bağlamı ve model seçimi

Her görev **ayrı ve bağlamsız** bir Claude penceresinde çalışır — önceki pencerenin
hafızası yoktur. Bu yüzden görevin `details` alanı bağlamı tek başına taşır:

```
KAPSAM · NE YAPILACAK (gereksinim + kabul kriteri) · GİRDİ (üzerine kurduğu, hâlihazırda
var olan kod ve dosyaları) · ÇIKTI (dokunacağı dosyalar) · BU GÖREVİ BAĞLAYAN KİLİTLİ
KURALLAR (K/R metinleri birebir gömülü) · PRD'DE AYRICA OKU · İLGİLİ KABUL SENARYOLARI ·
KAPSAM SINIRI · TUZAKLAR · KAPANIŞ
```

Ortalama 2.160 karakter. Pencere kuralı okumak için başka dosyaya gitmez; "üzerine ne
kuruyorum" sorusunun cevabı dosya adlarıyla yazılıdır.

Görev başlığındaki etiket hem **modeli** hem **eforu** seçer:

| Etiket | Adet | Ne tür iş |
|---|---|---|
| `[SONNET-XHIGH]` | 40 | Mekanik, kapsamı net, kabul kriteri ölçülebilir |
| `[OPUS-XHIGH]` | 48 | Karar, bütünlük veya kimlik mantığı taşıyan |
| `[OPUS-MAX]` | 4 | Yalnız bütün olarak değerlendirilebilen işler: gruplama üçlüsü (04.1–04.3) ve doğal dil niyeti (12.3) |

Belge bütünlüğü, kişi eşleştirme, Direkt Belge kuralı, kayıpsız PDF işlemleri ve kimlik
doğrulama **hiçbir koşulda** sonnet'e verilmez. Bir sonnet penceresi DoD kapısını geçemezse
döngü aynı görevi **opus ile** bir kez daha dener. Ayrıntı: `MASTER-PROMPT.md` §6.

### Karar tabloları (PRD §20)

MAX görev sayısı 14'ten 4'e indi — bölerek değil, **kararı önceden verip yazarak**. MRZ alan
yerleşimi ve kontrol hanesi algoritması, çalışan eşleştirme karar tablosu, işlem seçimi
tablosu, Direkt Belge izin matrisi ve dosya işlemlerinin kayıpsızlık sözleşmesi artık PRD
§20'de yazılı. İlgili görev bu tabloyu **zorunlu okuma** olarak taşır.

Sonuç: kodlama anında karar verilmiyor, uygulanıyor. Bir görev fazla zor geliyorsa ilk şüphe
efor seviyesi değil, **eksik spesifikasyondur**.

## Otonom döngüyü başlatma

Paneldeki **Başlat** düğmesi (önerilen — kota kapısı, nazik durdurma ve otomatik devam
devreye girer), ya da doğrudan:

```bash
cd C:/Users/Hobbie/Desktop/belgeee && ./run-loop.sh
```

İlk 1–2 görevi izle. Döngü her turda sıradaki görevi seçer, temiz bir pencerede baştan sona
yaptırır, DoD kapısından geçirir ve `PLAN.md` + `HANDOFF.md` + commit ile kapatır.

**Durdurma:** paneldeki *nazik durdurma*. Panel `.loop-logs/STOP-REQUESTED` bayrağını bırakır,
script bunu görev sınırında görüp kendi temiz çıkar — çalışan hiçbir pencere kesilmez.

## Yerel kurulum (geliştirme)

Python 3.12 ve SQLite ile; bağımlılıklar `pyproject.toml`'dadır. `cp .env.example .env` yapıp
yapay zekâ sağlayıcısının anahtarını yazın (`DATABASE_URL` varsayılanı `./data/belgeee.db`), sonra:

```bash
alembic upgrade head                                # şema
python -m app.web create-admin --username <ad>      # ilk yönetici (parola gizli sorulur)
uvicorn app.main:app                                # panel: http://127.0.0.1:8000
```

**Belge türü kataloğu için ayrı adım yoktur.** Panel (ve bot) açılırken
`data/KnownDocuments/catalog.yaml` yoksa başlangıç tohumu oraya yazılır; katalog tablosu boşsa bu
dosya veritabanına yüklenir (8 tür). Tablo doluysa açılış kataloğa dokunmaz: panelde yapılan
düzenleme korunur. `catalog.yaml`'ı elle düzenlediyseniz değişikliği `python -m app.catalog import`
yükler; veritabanındaki hâli `python -m app.catalog export` dosyaya yazar. Dosya geçersizse
hiçbir tür yüklenmez ve açılış logunda hata satırı çıkar. Bu kurulum yolu uçtan uca
`tests/catalog/test_fresh_install.py`'de sınanır.

## Üretim dağıtımı (PRD 13.5.1)

Alan adı ve HTTPS ile **tek komutla** dağıtım: PostgreSQL 16, şema göçü, panel ve HTTPS'i
sonlandıran Caddy (sertifikayı Let's Encrypt'ten kendisi alır ve yeniler) birlikte kalkar.

**Ön koşullar:** Docker Engine + Docker Compose **2.24 veya üstü**; alan adının DNS A/AAAA kaydı
sunucuyu göstermeli; sunucuda 80 ve 443 dışarıya açık olmalı.

**1. Ayar.** Depoyu sunucuya alıp `cp .env.example .env` yapın ve `.env`'de şunları doldurun
(`.env.example` sonundaki "Üretim dağıtımı" bölümünde satır satır açıklanmıştır; `#`'ler kaldırılır):

| Değişken | Ne |
|---|---|
| `APP_ENV=production` | Panel çerezi yalnız HTTPS'te gider; bot webhook kipine geçer |
| `DOMAIN` | Panelin alan adı (`belge.sirket.com`) |
| `ACME_EMAIL` | Sertifika uyarıları için e-posta |
| `POSTGRES_PASSWORD` | `openssl rand -hex 24` çıktısı (yalnız harf/rakam) |
| `APP_DATABASE_URL` | `postgresql+psycopg://belgeee:<POSTGRES_PASSWORD>@db:5432/belgeee` |
| `ANTHROPIC_API_KEY` (ya da `AI_PROVIDER=openai` + `OPENAI_API_KEY`) | Yapay zekâ sağlayıcısı; boşsa panel açılır ama partiler kuyrukta bekler |

**2. Tek komut:**

```bash
docker compose --profile production up -d --build
```

Sırayla `preflight` (ayar denetimi — eksik ya da tutarsız ayarda komut anlaşılır bir hatayla
durur) → `db` → `migrate` (`alembic upgrade head`) → `app` → `caddy` çalışır. Komut bitince
`https://<DOMAIN>` açılır; HTTP istekleri HTTPS'e yönlendirilir. `app` ilk açılışta başlangıç belge
türü kataloğunu veritabanına kendisi yükler; ayrı bir katalog adımı yoktur (yukarıda "Yerel kurulum").

**3. İlk yönetici** (panel girişsiz açılmaz; parola terminalden gizli sorulur):

```bash
docker compose exec app python -m app.web create-admin --username <ad>
```

**4. Doğrulama:**

```bash
curl -fsS https://<DOMAIN>/health          # {"status":"ok"}
curl -sI  http://<DOMAIN>/health           # 308 → https://<DOMAIN>/health
docker compose --profile production ps -a  # app healthy, migrate exited (0)
docker compose exec app python -m app.catalog export --file /tmp/katalog.yaml  # "(8 tür)"
```

Son komut veritabanındaki kataloğu konteynerin `/tmp`'sine yazar ve tür sayısını söyler; 0 tür
çıkarsa `docker compose logs app`'teki katalog hata satırına bakın.

**Güncelleme:** `git pull` sonra aynı komut (`docker compose --profile production up -d --build`);
`migrate` yeni göçleri uygular, veri hacimleri (`data`, `pgdata`, `caddy_data`) korunur.
**Durdurma:** `docker compose --profile production down` — **`-v` vermeyin**: hacimler yüklenen
belgeleri, veritabanını ve sertifikayı taşır (`-v` hepsini siler).

**Telegram botu (isteğe bağlı):** komuta `--profile telegram` eklenir; `TELEGRAM_BOT_TOKEN` ve
`TELEGRAM_WEBHOOK_SECRET` `.env`'e yazılır. Webhook adresi varsayılan olarak
`https://<DOMAIN>/telegram/webhook`'tur; Caddy `/telegram/*` yolunu bota yönlendirir.

**Yedekleme:** gece yedeği ve geri yükleme prosedürü [`docs/YEDEKLEME.md`](docs/YEDEKLEME.md)'de
(Compose kurulumuna özgü ayarlar orada). Zamanlayıcı (cron) sunucuya elle kurulur.

**İzleme ve uyarı (PRD 13.6.1):** hata (son bir saatte üç işlenemeyen parti), disk doluluğu (veri
diski yüzde 85), işçi kuyruğu (20 bekleyen parti) ve karar bekleyen kuyruk (50 öğe) eşiği aşınca
uyarı üretilir: panel ve bot süreçlerinin logunda (`docker compose logs app bot`, satır "Uyarı — …")
ve bot çalışıyorsa beyaz listedeki kullanıcılara Telegram mesajı olarak. Süren uyarı altı saatte bir
hatırlatılır, eşiğin yüzde 90'ının altına inince "Uyarı giderildi" gider. Eşikler ve aralıklar
`.env`'deki `ALERT_*` değişkenleridir (`.env.example`). PostgreSQL'in kendi hacmi (`pgdata`)
uygulama sürecinden görünmez, ölçülmez.

**Ağ yüzeyi:** dışarıya yalnız Caddy'nin 80/443'ü açılır. Panel (`8000`) ve PostgreSQL (`5432`)
yalnız `127.0.0.1`'e yayınlanır (ssh tüneli, sunucudaki yedek betiği için). Bu değişiklikle
geliştirmede de panel yalnız `http://127.0.0.1:8000`'den açılır.

**Bu depoda denenen ve denenmeyen:** yığın yerelde `DOMAIN=localhost` ile (Caddy'nin kendi yerel
sertifika otoritesi) uçtan uca ayağa kaldırılıp HTTPS, HTTP→HTTPS yönlendirmesi, `Secure` çerezli
giriş ve göçlerin gerçek PostgreSQL 16'da çalışması doğrulandı. **Gerçek bir alan adında Let's
Encrypt sertifikası alma bu depoda denenmedi** (production dağıtımı ve DNS bu deponun sınırı
dışındadır); Let's Encrypt'in yinelenen sertifika sınırı nedeniyle `caddy_data` hacmini gereksiz
yere silmeyin.

## Bilinmesi gerekenler

- **Uzak git deposu tanımlı değil.** Kapanışta push adımı atlanır, commit yeterlidir
  (`CONVENTIONS.md` §2). Remote eklemek istersen bu senin kararın; pencereler kendiliğinden
  eklemez.
- **Gerçek kimlik belgesi depoya girmez.** Testler `tests/fixtures/gen.py` ile üretilen
  sentetik belgeleri kullanır (`CONVENTIONS.md` §6). `data/` dizini `.gitignore`'dadır.
- **Satır sonları LF'e sabitlendi** (`.gitattributes`). `run-loop.sh` CRLF ile checkout
  edilirse bash çalıştıramaz.
- **Faz 0'ın ilk dört görevi DoD kapısının kendisini kurar**; o görevlerde kapı, kurulduğu
  kadarıyla koşulur (`CONVENTIONS.md` §1.1).

## Yığın

Python 3.12 · FastAPI · SQLAlchemy + Alembic · SQLite (geliştirme) / PostgreSQL (üretim) ·
PyMuPDF + pypdf + img2pdf + Pillow · Jinja2 + HTMX · python-telegram-bot · Anthropic API
(birincil) + OpenAI (ikincil) · pytest + ruff · Docker Compose. Tam liste ve gerekçeler
`MASTER-PROMPT.md` §4'te.
