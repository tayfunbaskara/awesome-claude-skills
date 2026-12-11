# 01 · Modelleme · Geometri basitleştirirken dikkat edilecekler

> Bu belgedeki tüm sonuç sayıları `simaxis/model_01_basitlestirme.py` ile gerçekten çözülmüş modellerden gelir (`out/model_01.json`). Görseller: `out/01_short_karsilastirma.png`, `out/01_short_keskin_kose.png`.

## 1. Çekirdek mesaj

Bir detayı silmek, yalnızca o detay incelediğin sonuç tipini değiştirmiyorsa ve kendisi de kritik bir bölge değilse güvenlidir; "uzak" olması tek başına yetmez.

## 2. Belirleyici fiziksel büyüklükler

**Kararı doğrudan etkileyen:**
- **Yerel gerilme (pik von Mises veya asal gerilme):** Delik, radyüs ve çentik gibi detaylar gerilme akışını yerel olarak bozar. Basitleştirme kararı önce bu büyüklüğü etkiler. Pik değer, detayın kendi ölçüsüne (r, d) ve çevresindeki kesit oranına bağlıdır.
- **Gerilme yığılma katsayısı Kt:** Detayın kendi kenarında oluşan pik gerilmenin nominal gerilmeye oranıdır. Silinen detay, kendi Kt'siyle birlikte modelden çıkar.
- **Gerilme bozulmasının sönümlendiği mesafe:** Saint-Venant ilkesine göre yerel bozulma, detay boyutu mertebesinde bir mesafede söner. "Uzaklık" bu ölçüye göre değerlendirilir, mutlak milimetreye göre değil.

**Kararı zayıf etkileyen (bu örnekte):**
- **Global rijitlik ve yer değiştirme:** Küçük detaylar toplam rijitliği az değiştirir. Örnekte Ø8 delik uç yer değiştirmesini %1 değiştiriyor. Sonuç tipi yer değiştirmeyse basitleştirme toleransı çok daha geniştir.

**Bu konuda ikincil:** Kütle, doğal frekans ve ısıl büyüklükler. Bu videoda ele alınmaz, sadece "sonuç tipi değişirse karar değişir" cümlesiyle anılır.

## 3. Örnek model tanımı

Kademeli lama (iki genişlikli düz çubuk), 2B düzlem gerilme, simetri nedeniyle yarım model.

| Öğe | Değer |
|---|---|
| Geniş bölüm | x = 0-100 mm, yükseklik D = 60 mm |
| Dar bölüm | x = 100-200 mm, yükseklik d = 40 mm |
| Omuz radyüsü | r = 6 mm (Model A, B); r = 0, yani keskin köşe (Model C) |
| Uzak delik | Ø8 mm, geniş bölümün ortasında, x = 40 mm (yalnızca Model A) |
| Delik-omuz mesafesi | 56 mm (delik kenarından omuza) |
| Kalınlık | t = 5 mm |
| Malzeme | Çelik, E = 210 GPa, ν = 0,3, doğrusal elastik |
| Yük | Dar uçta (x = 200) 100 MPa düzgün çekme, yani 20 kN |
| Sınır koşulları | x = 0'da u_x = 0, simetri ekseninde u_y = 0 |
| Eleman | 4 düğümlü quad, tam (2×2) Gauss integrasyonu, düzlem gerilme |
| Ağ | Tamamen quad. Omuz ve delik çevresinde yerel eleman boyu 2 → 1 → 0,5 → 0,25 → 0,125 mm, genel bölgede 4 mm |

**Çözüm sonuçları (en ince ağ, yerel eleman 0,125 mm):**

| Model | Omuz pik σvM | Delik pik σvM | Uç yer değiştirmesi |
|---|---|---|---|
| A · Tam geometri | 202,1 MPa | 204,3 MPa | 0,0816 mm |
| B · Delik silindi | 201,6 MPa | (yok) | 0,0808 mm |
| C · Keskin köşe, delik yok | 176 → 547 MPa (ağa bağlı, yakınsamıyor) | (yok) | 0,0813 → 0,0814 mm |

**Ağ yakınsaması (omuz piki, Model B):** 185,9 · 192,0 · 199,2 · 200,7 · 201,6 MPa. Son iki adım arasındaki fark %0,45.

**Keskin köşe (Model C):** 175,6 · 359,8 · 283,0 · 397,4 · 546,7 MPa. Gerilme monoton değil ve durmuyor.

**El hesabı doğrulaması (delik):** Geniş bölümde nominal gerilme 100·40/60 = 66,7 MPa, d/W = 8/60 = 0,133 ve Kt,net = 2 + (1 − 0,133)³ = 2,651. Net kesitte gerilme 66,7·60/52 = 76,9 MPa, buradan pik 203,9 MPa çıkar. Çözüm 204,3 MPa, fark %0,2.

## 4. Short senaryosu (60 sn)

| Zaman | Ekran yazısı | Görsel |
|---|---|---|
| 0-3 sn · Kanca | **Deliği silersen neyi kaybedersin?** | Tam geometri, gölgeli görünüm. Delik yeşil halkayla belirir |
| 3-12 sn | "Ø8 delik, omuzdan 56 mm uzakta" | Ölçü çizgisi deliğe ve omuza uzanır |
| 12-22 sn | "Sildik. Omuz: 202,1 → 201,6 MPa" | A ve B alt alta, aynı skala, omuzda halka. Fark etiketi: %0,2 |
| 22-34 sn | "Ama delik kenarı: 204,3 MPa" | A'da delik halkası büyür, lejantta "200 +" yanar |
| 34-44 sn | "Modelin en yüksek gerilmesini sildin" | B'de deliğin yerinde kesik çizgili boş halka |
| 44-54 sn | "Keskin köşe: 176 → 547 MPa, durmuyor" | Model C yakın plan ve yakınsama grafiği. Etiket: "ağa bağlı, güvenilmez" |
| 54-60 sn · Kapanış | **Uzak ≠ önemsiz. Önce sonuç tipini sor.** | Kanca karesine solma (döngü) |

## 5. Short seslendirme metni (≈140 kelime)

Bu delik omuzdan elli altı milimetre uzakta. Çoğu kişi onu modelden siler. Silelim ve bakalım.

Omuzdaki pik gerilme iki yüz iki virgül birden iki yüz bir virgül altıya iniyor. Fark binde iki. Yani omuz açısından silmek gerçekten güvenli.

Ama şimdi deliğin kendi kenarına bakın. İki yüz dört megapaskal. Bu, modelin en yüksek gerilmesi. Deliği silince en kritik noktayı da silmiş olduk.

Kural şu: bir detay, incelediğin sonuç tipini değiştirmiyorsa ve kendisi de kritik değilse silinir. Uzak olması tek başına yetmez.

Bir tuzak daha var. Radyüsü silip keskin köşe bırakırsan gerilme ağ inceldikçe büyür. Yüz yetmiş altıdan beş yüz kırk yediye çıkıyor ve durmuyor. Bu sayı ağa bağlıdır, güvenilmez. Yer değiştirme ise neredeyse hiç değişmiyor.

Yani detayı silmeden önce kendine tek bir soru sor: ben bu modelde hangi sonuç tipine bakıyorum? Cevap, neyi silebileceğini söyler.

## 6. Uzun video senaryosu (10 dk, 6 bölüm)

| Bölüm | Süre | İçerik | Görsel |
|---|---|---|---|
| 1 · Fiziksel mantık | 0:00-1:30 | Detay neden gerilmeyi bozar? Akış çizgisi benzetmesi ve Saint-Venant ilkesi | Şematik kuvvet akış çizgileri, delik çevresinde sıklaşma |
| 2 · Matematik | 1:30-3:15 | Kt tanımı, Kirsch'ün 3σ₀ sonucu, sonlu genişlik için Heywood formülü. Delik için el hesabı: 203,9 MPa | Formüller sağda, delik solda; adım adım sayılar |
| 3 · Modelleme kararı | 3:15-5:15 | Dört soru: Sonuç tipi ne? Detay kritik bölgeye ne kadar yakın (detay boyutu cinsinden)? Detayın kendisi kritik mi? Radyüs mü, delik mi, çıkıntı mı? | Karar akışı şeması, quad ağ şeması |
| 4 · Sayısal deney | 5:15-7:15 | A ve B karşılaştırması, aynı skala. Omuz %0,2, delik 204,3 MPa (el hesabıyla %0,2 fark). Uç yer değiştirmesi %1 | A/B alt alta, halkalar, tablo |
| 5 · Hata örneği | 7:15-8:45 | Radyüsü silmek: keskin köşe tekilliği. 176 → 547 MPa. Yer değiştirme sabit. Radyüslü modelin yakınsaması | Model C yakın plan, iki eğrili yakınsama grafiği |
| 6 · Kontrol listesi | 8:45-10:00 | Beş maddelik liste (aşağıda) | Kural ekranı |

**Kontrol listesi (Bölüm 6):**
1. Sonuç tipini yaz: gerilme mi, yer değiştirme mi, frekans mı?
2. Silinecek her detayın kendi pik gerilmesini kabaca tahmin et (Kt × nominal gerilme).
3. Uzaklığı detay boyutuyla ölç, milimetreyle değil.
4. Kritik bölgedeki iç köşe radyüslerini silme.
5. Şüphedeysen iki modeli çöz ve aynı skalada karşılaştır.

## 7. Uzun video seslendirme metni (≈1.400 kelime)

**Bölüm 1: Fiziksel mantık**

Bir parçayı analiz etmeden önce hemen hemen herkes aynı şeyi yapar: geometriyi sadeleştirir. Pahları, küçük delikleri, logoları, yazıları siler. Bu çoğu zaman doğru bir karardır. Ama her silme aynı değildir. Bugün hangi detayın silinebileceğini, hangisinin silinemeyeceğini ve bu kararın aslında hangi fiziksel büyüklüğe bağlı olduğunu konuşacağız.

Önce fiziksel resmi kuralım. Bir çubuğu çektiğinizde, yükün malzeme içinde akış çizgileri boyunca ilerlediğini hayal edin. Düz bir kesitte bu çizgiler paralel ve eşit aralıklıdır. Yolun üzerine bir delik koyduğunuzda çizgiler deliğin etrafından dolanmak zorunda kalır ve delik kenarında sıklaşır. Çizgilerin sıklaştığı yer, gerilmenin yükseldiği yerdir.

Burada bir ayrım yapmak gerekiyor. Detay, iki farklı yoldan sonucu etkileyebilir. Birincisi, kendisinin yarattığı yerel gerilme artışı. İkincisi, çevresindeki başka bir bölgenin gerilmesini değiştirmesi. Basitleştirme kararında çoğu zaman yalnızca ikincisi düşünülür. Bugünkü örnek, birincisinin neden unutulmaması gerektiğini gösterecek.

Bu bozulmanın önemli bir özelliği var: yereldir. Saint-Venant ilkesine göre detayın yarattığı bozulma, kabaca detay boyutu mertebesinde bir mesafede söner. Yani sekiz milimetrelik bir deliğin etkisi, birkaç delik çapı ötede neredeyse kaybolur. "Uzak" kelimesini milimetre olarak değil, detay boyutu cinsinden düşünmemizin sebebi bu.

**Bölüm 2: Matematik**

Bu yerel artışı tek bir sayıyla ifade ederiz: gerilme yığılma katsayısı, Kt. Detay kenarındaki pik gerilmenin nominal gerilmeye oranıdır.

En bilinen sonuç, sonsuz geniş bir levhadaki dairesel delik için Kirsch'ün bin sekiz yüz doksan sekizde bulduğu çözümdür. Delik kenarında gerilme, uzaktaki gerilmenin tam üç katına çıkar. Deliğin boyutu bu oranı değiştirmez.

Gerçek parçalar sonsuz geniş değildir. Sonlu genişlikteki bir şerit için Heywood'un yaklaşımını kullanırız. Net kesite göre Kt, iki artı bir eksi d bölü W'nin küpüdür.

Bizim modelimize uygulayalım. Geniş bölüm altmış milimetre yüksekliğinde ve dar uçta yüz megapaskal çekme var. Kuvvet dengesinden geniş bölümdeki nominal gerilme altmış altı virgül yedi megapaskal çıkar. Delik sekiz milimetre, yani d bölü W sıfır virgül yüz otuz üç. Kt net, iki virgül altı yüz elli bir eder. Net kesit gerilmesi yetmiş altı virgül dokuz megapaskal. Çarpınca delik kenarında yaklaşık iki yüz üç virgül dokuz megapaskal buluruz.

Burada önemli bir ayrıntı var. Doğrusal elastik bölgede Kt yalnızca geometriye bağlıdır. Malzemenin elastisite modülü ve yükün büyüklüğü bu oranı değiştirmez. Yükü iki katına çıkarırsanız pik gerilme de iki katına çıkar, ama Kt aynı kalır. Bu yüzden bir detayın tehlikeli olup olmadığını, daha model kurmadan, yalnızca oranlara bakarak kabaca tahmin edebiliriz.

Bu sayıyı bir kenara yazın. Birazdan sayısal çözümle karşılaştıracağız.

**Bölüm 3: Modelleme kararı**

Şimdi asıl soruya gelelim: bir detayı ne zaman silebiliriz? Evrensel bir reçete yok, ama sorulması gereken dört soru var.

Birinci soru: hangi sonuç tipine bakıyorum? Yer değiştirme veya global rijitlik arıyorsam, küçük detayların etkisi genellikle küçüktür. Yerel gerilme, yorulma veya çatlak başlangıcı arıyorsam, aynı detay kararı tek başına değiştirebilir.

İkinci soru: detay, incelediğim kritik bölgeye ne kadar yakın? Bunu detay boyutu cinsinden ölçün. Delik ile kritik radyüs arasında birkaç detay boyutu varsa birbirlerini pek etkilemezler.

Üçüncü soru, çoğu kişinin atladığı soru: detayın kendisi kritik mi? Uzaktaki bir delik, kendi kenarında, incelediğiniz bölgeden daha yüksek gerilme üretebilir.

Dördüncü soru: detayın türü ne? Küçük delik, çentik ve çıkıntı kritik bölgeden uzaksa genelde silinebilir. Ama kritik bölgeye yakın bir iç köşe radyüsü silinmez. Onu silmek, bir sonraki bölümde göreceğimiz gibi, modele fiziksel olmayan bir tekillik ekler.

**Bölüm 4: Sayısal deney**

Teoriyi bir modelle sınayalım. Kademeli bir çelik lama alıyoruz. Geniş bölüm altmış, dar bölüm kırk milimetre ve kalınlık beş milimetre. Omuzda altı milimetrelik bir radyüs var. Geniş bölümün ortasında, omuzdan elli altı milimetre uzakta, sekiz milimetrelik bir delik duruyor. Dar uca yüz megapaskal çekme uyguluyoruz. Simetri nedeniyle yarım model çözüyoruz ve iki boyutlu düzlem gerilme varsayımı kullanıyoruz.

Ağın tamamı dörtgen elemanlardan oluşuyor. Omuz ve delik çevresinde eleman boyunu iki milimetreden sıfır virgül yüz yirmi beş milimetreye kadar beş adımda küçülttük. Omuzdaki pik gerilme yüz seksen beş virgül dokuz ile başlıyor ve iki yüz bir virgül altıda duruyor. Son iki adım arasındaki fark binde dört buçuk, yani sonuç yakınsamış.

Şimdi iki modeli aynı skalada alt alta koyalım. Üstte tam geometri, altta deliği silinmiş model.

Omuz pik gerilmesi tam modelde iki yüz iki virgül bir, deliksiz modelde iki yüz bir virgül altı megapaskal. Fark binde iki. Omuz açısından deliği silmek gerçekten güvenli. Saint-Venant ilkesi işini yapmış.

Ama üstteki modelde deliğin kenarına bakın: iki yüz dört virgül üç megapaskal. El hesabımız iki yüz üç virgül dokuz demişti, fark binde iki. Bu değer omuzdan bile yüksek. Yani modelin en kritik noktası omuz değil, sildiğimiz delik.

Deliği silen biri raporuna "maksimum gerilme omuzda, iki yüz bir virgül altı megapaskal" yazardı. Bu sayı yanlış değil, ama eksik. Asıl kritik bölge modelden kaybolmuş olurdu.

Bir de uç yer değiştirmesine bakalım: sıfır virgül sıfır sekiz yüz on altıya karşı sıfır virgül sıfır sekiz yüz sekiz milimetre. Fark yüzde bir. Sonuç tipi yer değiştirme olsaydı, deliği silmek tamamen makul olurdu. Gördüğünüz gibi aynı silme kararı, sonuç tipine göre doğru da olabiliyor yanlış da.

Buradan pratik bir alışkanlık çıkıyor. Deliği silmeye karar vermeden önce kendi kenarındaki gerilmeyi kabaca tahmin edin. Bunun için sayısal model bile gerekmez. Bölüm ikide yaptığımız el hesabı birkaç satır sürdü ve iki yüz dört megapaskali binde iki hatayla öngördü. Tahmin, kritik bölgedeki değerin belirgin şekilde altındaysa delik güvenle silinebilir. Değer yakın ya da üstündeyse, delik ya modelde kalmalı ya da ayrı bir yerel modelde incelenmeli.

Bir de ters yönden düşünelim. Deliği modelde bırakmak neye mal oldu? Delik çevresinde birkaç halka eleman ve biraz daha fazla serbestlik derecesi. Bu modelde süre farkı hissedilmedi bile. Gerçek bir parçada yüzlerce küçük detay olduğunda tablo değişir, ama karar yine aynı soruya bağlıdır: bu detay incelediğim sonuç tipini değiştiriyor mu?

**Bölüm 5: Hata örneği**

Şimdi daha yaygın bir hataya geçelim: radyüsü silmek. Ağ oluşturmak kolaylaşsın diye omuzdaki altı milimetrelik radyüsü kaldırıp keskin bir iç köşe bırakıyoruz.

Doğrusal elastik teoride keskin bir iç köşede gerilme sonsuzdur. Sayısal modelde bu, gerilmenin ağa bağlı olması demektir. Kendimiz görelim. Eleman boyu iki milimetreyken köşedeki pik yüz yetmiş altı megapaskal. Bir milimetrede üç yüz altmış, yarım milimetrede iki yüz seksen üç, çeyrek milimetrede üç yüz doksan yedi, sıfır virgül yüz yirmi beşte beş yüz kırk yedi megapaskal. Değer hem durmuyor hem de düzenli bir eğri bile izlemiyor, çünkü köşedeki düğüm yerleşimine bağlı. Bu sayı ağa bağlıdır, güvenilmez.

Aynı grafikte radyüslü modelin eğrisi ise iki yüz bir civarında yatay bir çizgiye oturuyor. İki eğri arasındaki fark tamamen geometriden geliyor. Yük, malzeme ve ağ stratejisi aynı.

Peki gerçek parçada köşe gerçekten keskinse ne yapacağız? Üretimde tamamen keskin bir iç köşe yoktur. Takım ucu, kaynak dikişi ya da döküm, her zaman küçük de olsa bir radyüs bırakır. Bu radyüs biliniyorsa modele eklenmelidir. Bilinmiyorsa iki yol var. Birincisi, gerçekçi bir alt sınır radyüs seçip sonucu bu varsayımla raporlamak. İkincisi, köşeden belirli bir mesafede gerilmeyi değerlendiren, tasarım standardının tanımladığı bir yöntem kullanmak. Hangisinin uygun olduğu, uyduğunuz standarda ve değerlendirdiğiniz hasar türüne bağlıdır. Ama hiçbir durumda tekil düğümdeki sayı tek başına raporlanmaz.

İlginç olan şu: uç yer değiştirmesi keskin köşeli modelde sıfır virgül sıfır sekiz yüz on üçten sıfır virgül sıfır sekiz yüz on dörde çıkıyor, yani neredeyse hiç değişmiyor. Yer değiştirme gerilmeden çok daha hızlı yakınsar. Keskin köşe rijitlik sorusu için sorun değil, yerel gerilme sorusu için ise kullanılamaz.

**Bölüm 6: Kontrol listesi**

Toparlayalım. Bir detayı silmeden önce beş adımı izleyin.

Bir: sonuç tipini yazın. Gerilme mi, yer değiştirme mi, frekans mı?

İki: silmeyi düşündüğünüz her detayın kendi pik gerilmesini kabaca tahmin edin. Kt çarpı nominal gerilme bunun için yeterli.

Üç: uzaklığı detay boyutuyla ölçün, milimetreyle değil.

Dört: kritik bölgedeki iç köşe radyüslerini silmeyin. Radyüs boyunca üç-dört eleman koymak yaygın bir başlangıçtır, ama bizim modelimizde bu yoğunluk pik gerilmeyi yüzde sekiz düşük verdi. Yakınsamayı her zaman kontrol edin.

Beş: şüphedeyseniz iki modeli de çözün ve aynı skalada karşılaştırın.

Son bir not. Pahlar, yazılar, logolar ve küçük kozmetik detaylar çoğu zaman güvenle silinir, çünkü ne kritik bölgeye yakındırlar ne de kendileri kritik gerilme üretirler. Ama bu bir varsayımdır, bir kural değil. Aynı pah, temas yüzeyinin kenarındaysa ya da bir kaynak dikişinin başlangıcındaysa sonucu değiştirebilir.

Basitleştirme bir tasarruf değil, bir mühendislik varsayımıdır. Her varsayım gibi onu da doğrulamak gerekir. Bugünkü modelde bunu üç çözümle yaptık ve her sayıyı ya el hesabıyla ya da ağ yakınsamasıyla kontrol ettik. Bir sonraki videoda ağ yakınsamasının kendisini daha ayrıntılı ele alacağız: ne zaman yeterince ince, ne zaman gereğinden ince?

## 8. Eşikler ve kaynaklar

| Eşik / ifade | Değer | Kaynak / geçerlilik |
|---|---|---|
| Sonsuz levhada delik kenarı | 3σ₀ | Kirsch (1898), doğrusal elastik, izotrop, sonsuz levha |
| Sonlu genişlikte delik | Kt,net = 2 + (1 − d/W)³ | Heywood yaklaşımı (PolyU AAE Virtual Lab özeti). Örnekte el hesabı ile çözüm farkı %0,2 |
| Keskin köşe | Gerilme ağ inceldikçe artar, yer değiştirme hızlı yakınsar | Ağ yakınsaması üzerine genel sonlu eleman dokümantasyonu. Bu modelde de gözlendi |
| Uzak detayın kaldırılması | Kritik bölgeden uzak küçük delik, çentik ve çıkıntı kaldırılabilir; kritik bölgeye yakın iç köşe radyüsü kaldırılmaz | Genel simülasyon dokümantasyonu (kaldırılabilir detaylar) |
| Radyüs boyunca eleman sayısı | 3-4 | Yaygın kural (teknik blog/forum), **pratik ölçüt** |
| "Uzaklık ~ birkaç detay boyutu" | (nitel) | Saint-Venant ilkesi. Sayısal bir eşik verilmez |
| Yakınsama kabulü | Son iki adım farkı < %1 | **Pratik ölçüt** (bu videoda kullanılan) |

Uzun video açıklamasına genel ifadeyle eklenecek kaynak notu: *"Kirsch (1898) delikli levha çözümü; Heywood sonlu genişlik düzeltmesi; sonlu eleman ağ yakınsaması ve detay kaldırma üzerine genel yazılım dokümantasyonları."*

## 9. Doğrulama notları

1. **Radyüs boyunca 3-4 eleman yetmeyebilir.** Bu modelde 2 mm eleman boyu radyüs boyunca yaklaşık 5 elemana denk geliyor ve pik gerilme 185,9 MPa çıkıyor. Bu, yakınsamış değerin %8 altında. Ekranda "başlangıç noktası, yakınsamayı kontrol et" diye verilmeli.
2. **Eleman kalitesi.** Serbest quad ağda köşe Jacobian oranının minimumu 0,22 ile 0,38 arasında. Tipik ölçüt olan ≥ 0,7'nin altında. Kullandığımız tanım (köşe det J min/max) farklı ölçütlerle birebir aynı olmayabilir. Kötü elemanlar kritik bölgelerden uzakta ve delik çözümü el hesabıyla %0,2 uyuşuyor. Yine de ağ ekranda gösterilecekse kritik bölgeler için düzenli (eşlemeli) quad ağ üretilmeli. Bu kareler şimdilik gölgeli görünümle verildi.
3. **Keskin köşe dizisi monoton değil** (360 → 283 → 397 MPa). Serbest ağda köşe düğüm yerleşimi her adımda değişiyor. Mesaj ("durmuyor, ağa bağlı") geçerli, ama ara değerler "yükselir" diye düz bir çizgiyle anlatılmamalı.
4. **Omuz Kt'si için yayınlanmış abak kontrolü yapılmadı.** D/d = 1,5 ve r/d = 0,15 için çözümün verdiği Kt ≈ 2,02 (nominal 100 MPa). Bu, kademeli düz çubuk için yayımlanmış abaklarla ayrıca karşılaştırılmalı. Ekranda Kt değeri yazılmıyor.
5. **Heywood formülü** uzun şerit (uzunluk ≫ genişlik) için yaklaşıktır. Burada delik, geniş bölümün sol ucuna 36 mm (≈ 0,6 W) uzaklıkta. Uyum iyi çıktı, ama bu geometride sınırın etkisi tamamen yok sayılmamalı.
6. **Sonuç tipine göre karar** ilkesi doğrusal statik analiz için gösterildi. Doğal frekans, burkulma ve ısıl analiz için ayrıca gösterilmedi.
7. **Deformasyon ölçeği** bu karelerde kullanılmadı (deformasyon gösterilmiyor). Notta "deformasyon gösterilmiyor" yazıyor.

## 10. Yayın metni

**Short başlığı:** Uzaktaki deliği silmek güvenli mi? #Shorts

**Uzun video başlığı:** Geometri basitleştirme: hangi detay silinir, hangisi silinmez? | Sonlu eleman analizi

**Açıklama (uzun):**
Sonlu eleman modelinde küçük bir deliği ya da radyüsü silmek ne zaman güvenlidir? Bu videoda kademeli bir çelik lamayı üç farklı geometriyle çözüyoruz: tam model, deliği silinmiş model ve radyüsü keskin köşeye dönüştürülmüş model. Göreceğiniz gibi uzaktaki deliği silmek omuzdaki gerilmeyi binde iki değiştiriyor, ama modelin en yüksek gerilmesini de yok ediyor. Keskin köşede ise gerilme ağ inceldikçe büyümeye devam ediyor.

00:00 Fiziksel mantık · 01:30 Kt, Kirsch ve Heywood · 03:15 Dört soru · 05:15 Sayısal deney · 07:15 Keskin köşe tuzağı · 08:45 Kontrol listesi

Kaynaklar: Kirsch (1898) delikli levha çözümü; Heywood sonlu genişlik düzeltmesi; sonlu eleman ağ yakınsaması ve detay kaldırma üzerine genel dokümantasyonlar.
Tüm sayılar bu video için çözülmüş 2B düzlem gerilme modelinden alınmıştır.

**Etiketler:** sonlu elemanlar, FEA, gerilme analizi, gerilme yığılması, Kt, geometri basitleştirme, ağ yakınsaması, keskin köşe, tekillik, Saint-Venant, Kirsch, mühendislik simülasyonu, yapısal analiz, SimAxis
