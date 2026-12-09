#!/usr/bin/env python3
"""
cyberface_shape_convert.py   (generic, v52 = v51 + UV-SPACE NA PAGTUTUGMA NG BALAT (tama ang mukha/mata); v50 = v49 + ORIHINAL (WALANG RED MC) 2K14 TEXTURE LAYOUT FIX (hindi na noise); v49 = v48 + HAIR TEXTURE REPAIR (remodel pa rin kapag sira ang hair texture); v47 = v46 + TRUNCATED-DEFLATE FIX (png2k14.iff); v46 = v45 + AUTOMATIC NA TINT 0.7 0.7 0.7 0.7 (--tint / --no-tint); v45 = v44 + MALAKING-HAIR 2K14 (descriptor/index-locality) + UNCOMPRESSED container; v44 = v43 + BROW RGB fix (diffuse); v43 = v42 + brow alpha STRENGTH fix; v42 = v41 + brow alpha fix; v41 = v40 + hair merge/limit fix; v40 = v39 + HAIR GROW; v38 = v37 + COMPATIBILITY FIXES PARA SA MGA 2K14 .IFF NA HINDI GUMAGANA)
------------------------------------------
v52 (png2k14.iff -> png2k20Base.IFF): "SOBRANG LAYO NG RESULTA: pangit/sira ang mukha (lapad, gusot na ilong, maling mata, hilaw na balikat) - dapat kapareho ng 2K14".
    ROOT CAUSE (nasukat at na-render ang 2K14 vs output): ang v51 ay gumagamit ng NEAREST-POINT projection para sa balat na iba ang topology
    (8,116 vs 1,399 verts). Ang pinakamalapit na punto sa surface ay hindi ang PAREHONG bahagi ng mukha: ang bawat vertex ay dumudulas
    (tangential) kaya (1) lumalapad/tumataas ang ulo at nagugusot ang ilong/labi, (2) ang BUTAS NG MATA ng balat ay nananatili sa lumang taas
    (~1.7% ng laki ng model na mas mataas kaysa sa eyeball ng 2K14, kaya puti lang ang nakikita at nasa ibabang gilid ang iris, at may
    maiitim na tuldok sa ilalim), at (3) hindi na tumutugma ang texture sa hugis (ang UV ng target ay hindi na nasa tamang bahagi ng mukha).
    FIX: uv_surface_map() - UV-SPACE MATCH. Parehong UV layout ang 2K14 at 2K20 (nasukat: UV ng submesh 2-11 ay 100% pareho), kaya ang bawat
    vertex ng balat ng target ay inilalagay sa 3D na punto ng balat ng 2K14 na may PAREHONG UV (barycentric sa triangle na naglalaman ng UV;
    kapag may overlap, ang pinakamalapit sa lumang 3D; kapag walang triangle - butas ng mata/bibig - ang pinakamalapit na punto sa UV space).
    Ang neck-blend (anchor_weights) ay hindi nagbago kaya nananatiling nakakabit sa katawan ang ibabang leeg (pinakamababang 2% ng vertex: < 0.002 ng laki).
    Resulta (render ng front/side/eyes, 2K14 vs v51 vs v52): ang v52 ay kapareho ng 2K14 ang hugis ng ulo, ilong, bibig, tenga at profile; ang posisyon
    ng eyeball (submesh 6/7) ay EKSAKTONG tugma sa 2K14 at nasa loob ng butas ng mata; ang residual ng ibang submesh ay bumaba (mata 0.019 -> 0.007).
    Nasubok: VERIFY, deterministic na output, at ang --skin-proj nearest (= v51) at off ay gumagana pa rin. Hindi nasubok sa game.
    --skin-proj auto (default: UV, at kapag hindi tugma ang UV ay nearest) | uv | nearest | off.  Hindi nagbabago ang gawi kapag TUGMA ang topology.
------------------------------------------
v51 (png2k14.iff -> png2k20Base.IFF; bagong png2k14.iff na 11.7 MB, "EDITED WITH RED MC"): "GUMAGANA SA IBANG 2K14 PERO SA IFF NA ITO AYAW": "Walang katumbas ang balat (submesh 1, 1399 verts) sa 2K14".
    DALAWANG ROOT CAUSE (nasukat sa mismong file):
    (1) HINDI NABABASA ANG MESH. Ang tunay na index buffer ay nasa seg1+0x1546c0 (36,461 verts; descriptor [129, 0, 271741, ptr]), PERO ni-reorder ng tool ang vertex kaya MABABA
        ang index-locality nito (0.87 buong chain / 0.74 head) -> TINANGGIHAN ng _k14_mesh_desc() (kailangan >= 0.9) -> walang descriptor -> hindi na-normalize ->
        ang nabasa ay ang LUMA/sirang buffer sa seg1+0 (65536 'vertex' na basura). FIX: _k14_vrange_consistent() - ang bawat submesh record ay may sariling
        vstart/vcount (+16/+20); ang tunay na index buffer ay NASA LOOB ng range na iyon ang lahat ng index ng LAHAT ng submesh (>= 8) at max < n. Hindi kailanman
        pumapasa ang basura/texture. Idinagdag lang bilang dagdag na kondisyon (OR) - hindi nagbabago ang mga file na tinanggap na dati.
    (2) IBA ANG TOPOLOGY NG BALAT. Ang balat ng 2K14 na ito ay 8,116 verts (15,398 tris) - ang 2K20 base ay 1,399 verts. Ang match_structure() ay nangangailangan
        ng eksaktong parehong bilang/edges (vertex-sa-vertex). FIX (_skin_surface_fallback): kapag walang katugmang topology, ang bawat vertex ng balat ng target
        ay ipino-PROYEKTO sa pinakamalapit na punto ng SURFACE ng balat ng 2K14 (exact point-triangle, closest_point_on_tris). Nasukat: parehong coordinate frame
        (median na layo 0.0072 ng laki ng model) at TUGMA ang UV layout (stream A col 8/9) kaya tama ang texture. Ang vertex na malayo (> --skin-proj-max 0.035,
        hal. tuktok ng ulo na wala sa balat ng 2K14) ay sumusunod na lang sa katabi. Ang hilaw na projection ay may 2.9% baligtad na triangle at gusot na edge, kaya
        pinapakinis ang displacement field (--skin-proj-smooth 8): 0.45% baligtad, edge ratio 0.70-1.44, 0 degenerate. Hindi nagbabago ang gawi kapag may tugmang topology.
    --skin-proj off = dating gawi (error). Hindi nasubok sa game; nasubok: VERIFY, mesh sanity, at pagkakatugma ng UV.
------------------------------------------
v50 (png2k14NoRedMc.iff -> png2k20Base.IFF): "NOISE LANG ANG TEXTURES kapag WALANG RED MC ang 2K14 .iff; ang may Red MC lang ang tama".
    ROOT CAUSE (nasukat; tugma sa mga PNG na ibinigay ng user: hairmask 51c65d83 = 0.0 error, diffuse 6a482dae at material 27a62111 < 1 MAE):
    sa ORIHINAL na 2K14 file (hindi dumaan sa Red MC) ang offset ng texture sa resource table ay VIRTUAL lang. Level-major ang texture pool
    (kapareho ng 2K20): [maliliit na mip ng bawat texture] [MIP1 ng lahat] [TOP mip ng lahat, magkakasunod ayon sa virtual offset] at ang
    TOP group ang nasa pinakadulo ng seg1. Dati ay laging ipinapalagay na ang TOP mip ay nasa mismong offset (tama lang sa Red MC, na isinusulat
    ulit ang file na top-mip-muna), kaya ang orihinal na file ay nagde-decode ng ibang rehiyon = NOISE (diffuse/material/normal/hair, lahat).
    FIX: list_k14_textures(..., seg1=...) ay awtomatikong nagde-detect ng layout PARA SA BAWAT FILE (generic - walang hardcode na offset/format/pangalan):
      * direct (Red MC):  top @ offset,  mip1 kasunod mismo ng top.
      * tail (orihinal):  top(i) = len(seg1) - (top mip ng i-th hanggang huli),  mip1(i) = (simula ng top group) - (mip1 ng i-th hanggang huli).
      * PANGUNAHING TEST (_k14_mip_consistency): sa bawat layout, ang mip1 ay dapat tugma sa downsample ng top. Dalawang hiwalay na rehiyon ng file
        ang pinaghahambing, kaya malinaw ang agwat: tunay 0-4 MAE, mali 60-125 MAE. Fallback = roughness ng top mip; kung hindi pa rin malinaw -> direct (dating gawi).
    Ang 'off' ng bawat texture ay ang TOTOONG offset ng TOP mip na (ang virtual ay nasa 'voff'), kaya ang LAHAT ng gumagamit (diffuse, material, normal,
    hairmask/beard, material median, --k14-*-off na hindi manual) ay otomatikong tama. Ang mga file na may Red MC ay HINDI nagbabago ang gawi.
    May log na lumalabas:  "(v50) layout ng 2K14 texture: ...".
------------------------------------------
v49 (joshgreen.iff -> PNG7707.IFF): "HAIR RESHAPE ang nangyayari, hindi REMODEL". ROOT CAUSE (nasukat): SIRA ang mismong joshgreen.iff - 96,520 bytes ng
    puro ZERO sa compressed data ng seg1 (zlib chunk @83328). Ang hair MESH (geometry) ay BUO at nare-remodel nang eksakto (1126 -> 518 verts /
    606 tris na tunay na nakikita), PERO ang hair/beard TEXTURE (51c65d83, 512x512 BGRA) ay WALA ang rows ~160-309 (zero-filled: RGB 0, alpha 0) at
    ~50% ng rows 320-511 ay umaasa sa nawalang data. 57-77% ng UV ng hair ay tumatama sa nawalang bahagi. Ang v48 ay awtomatikong nag-reshape kapag
    sira ang hair texture (para hindi maging invisible ang hair) - kaya hindi nakukuha ang tamang hair model.
    FIX: (1) HINDI na awtomatikong nagre-reshape: REMODEL pa rin ang hair mesh. (2) _repair_k14_hair(): inaayos ang sirang atlas - ang NAWALA
    (zero-filled) ay pinupuno ng detalye ng TUNAY na buhok (mirrored tiling ng maaasahang bloke; solid kung wala) SA LOOB LANG ng UV footprint ng hair mesh (hindi
    ginagalaw ang brow/lash cards o ibang gumagamit ng atlas); ang HINDI SIGURADO (magkaiba ang decode sa window 0x00/0xFF - per-byte na ngayon,
    _K14_TAINT_ARR) ay kinukuha ang pinakamalapit na maaasahang pixel. Ang maaasahang pixel ay hindi ginagalaw. (3) --no-repair-hairtex = dating
    v48 (reshape); --use-damaged-hairtex = RAW na sirang texture (walang ayos). Hindi nagbabago ang gawi sa mga file na HINDI sira.
    PAALALA: hindi na maibabalik ang eksaktong nawalang pixel - kopya ng ibang bahagi ng buhok ang itsura nito (tama ang HUGIS, hindi ang eksaktong strand pattern).
    Para sa totoong detalye: --export-hair-dds, i-pinta, tapos --hair-dds.
------------------------------------------
v47: AYOS PARA SA png2k14.iff ("EDITED WITH RED MC") NA HINDI GUMAGANA: "Sirang ZLIB chunk sa offset 84410: hindi tugma ang laki (5992381 != 5992372)".
    ROOT CAUSE (nasukat): PUTOL ang deflate stream ng seg1 chunk - naubos ang input bago ang end-of-stream marker (walang final block, walang
    Adler-32; zlib eof=False) at 9 BYTES ang SOBRA ng nailabas na data sa idineklarang raw size. Ang _inflate_chunk() (v38) ay laging
    nangangailangan ng eof, kaya tinanggihan ang buong file. FIX: _inflate_chunk() - kapag walang eof pero <= _INFLATE_TAIL_TOL (4096) bytes
    lang ang pagkakaiba sa idineklarang laki, pinuputol/nilalagyan ng zero sa DULO (walang nagbabagong offset) at may BABALA. Mas malaking
    pagkakaiba = tunay na sira = tinatanggihan pa rin. Ang code path ay dating nagtataas lang ng SystemExit, kaya HINDI nagbabago ang gawi
    sa mga file na gumagana na.
v47 (2k14-6.iff): HINDI MAKUHA ANG HAIR MESH. ROOT CAUSE (nasukat): ang huling submesh (13) ng 2K14 ay ang LUMANG hair na COLLAPSED ng nag-edit - ang
    lahat ng 2304 vertex nito (pati ang 1556 vertex bago nito) ay nasa IISANG punto (6, 7098, 3418), ptp = 0 sa lumang AT bagong position array,
    kaya zero-area/invisible. Ang BAGONG hair (28,562 verts / 34,216 tris / 205K idx) ay nasa submesh 12 at ang vertex range ng 13 ay NASA IBABA
    ng 12. Dahil laging 'huling submesh = hair' ang assumption, ang collapsed na 13 ang napili -> 'hindi buhok / skip' -> reshape lang.
    FIX: merge_k14_trailing_hair() - ang mga trailing submesh na COLLAPSED (ptp <= _COLLAPSED_PTP = 4 na int16 units) ay tinatanggal sa grupo at
    ginagawang 0 ang record (gaya ng mga pinagsama); kapag buo na ang grupo = hair slot lang (12) ang natira. Nakumpirma: ang hair sa output
    (HAIR GROW) ay eksaktong tugma sa source (28562 verts, 34216 tris, max diff 0.0). Hindi nagbago ang png2k14.iff (byte-identical).
------------------------------------------
v48 (2k14-e.iff): "Sirang ZLIB chunk ... invalid stored block lengths". ROOT CAUSE (nasukat): SIRA ang mismong COMPRESSED data ng seg1 -
    96,520 bytes ng puro ZERO sa deflate stream (byte 1281987-1378507). Kapag zero ang bits, iisang symbol ang paulit-ulit na dine-decode ng
    Huffman (puting 0xFF sa texture), kaya nagpapatuloy ang decode hanggang sa tumama sa maling block header at pumalya. BUO ang stream
    pagkatapos ng sirang rehiyon (nakarating sa final block, tama ang Adler-32 trailer).
    FIX: _salvage_deflate() (source na 2K14 lang - read_container(src, salvage=True); ang target at output ay hindi): (1) hinahanap ang
    sirang run at kung saan pumalya; (2) hinahanap ang susunod na TUNAY na deflate block sa bawat bit offset (dynamic blocks; stage 4 KB ->
    64 KB -> buong stream) at tinatanggap LAMANG kung umabot sa final block sa mismong dulo; (3) EKSAKTO ang laki ng nawala (raw_expected - V -
    len(suffix)) kaya walang nagbabagong offset; (4) ang suffix ay dinedecode nang may window na 0x00 at 0xFF - ang magkaibang byte ay
    umaasa sa nawalang data kaya tinatakang SIRA. Ang nawala ay nilalagyan ng zero. list_k14_textures() ay hindi na naglilista ng texture
    na tumatama sa nawala (o >= 5% ang apektado). Kapag sira ang hair/beard texture (51c65d83), awtomatikong --hair-mode reshape (gamit ang
    sariling hair texture + UV ng target); --use-damaged-hairtex para pilitin ang remodel. Kapag sira ang seg0 ay hindi isinasalba.
    Nasubok: (a) sintetikong pinsala sa maayos na file (zero 96KB/20KB, 0xFF 50KB, random 60KB/8KB) - 0 byte ang magkaiba sa LABAS ng tinatakang
    sira; (b) png2k14.iff at 2k14-6.iff - byte-for-byte identical sa dating output. Hindi nasubok sa game.
------------------------------------------
v46: AUTOMATIC NA TINT (dating hiwalay na remove_tint.py). Ang FX TINT ng diffuse at material ng 2K20 (vec4 sa texture descriptor +0x40,
    kasama ang INVERSE = 1/tint sa +0x50) ay awtomatikong itinatakda sa 0.7 0.7 0.7 0.7 sa LAHAT ng isinusulat na IFF, kaya ang parehong
    command ay gumagana pa rin:  python PORTED_final4.py --src Vassel --dst png7707.IFF 512
    * --tint R G B A (1, 3, o 4 na numero) para palitan; --no-tint para patayin (gawing dati ang output: byte-identical sa v45).
    * Ginagawa sa _write_out(): ang in-memory na output (VERIFY/upres/hair GROW) ay hindi nagagalaw; HD, SD, 256-base, --keep-256 at
      obj mode ay pare-parehong may tint. Ang 32 bytes lang ng diffuse/material descriptor ang nagbabago (seg1 at lahat ng iba pa
      ay pareho); may sariling VERIFY; hindi kailanman nagiging dahilan ng pagpalpak ng convert (BABALA lang at isusulat ang output
      na walang binago). Sinusuportahan ang template na may dagdag na FX block sa resource table (variable-size na entry).
    * Ilagay ang 512 (HD_RES) BAGO ang --tint (ang --tint ay kumakain ng lahat ng numero kasunod nito).
------------------------------------------
v45: png2k14-4.iff (4.7 MB, "EDITED WITH RED MC", NAPAKALAKING hair na dreads: 20,635 verts / 14 submesh): "Hindi makita ang position array".
    ROOT CAUSE (nasukat): MikelBrown-type ito (inilipat ng tool ang position array / stream A / index buffer; ang descriptor ay nasa
    seg0+0xfcac: n=20635, pos_size=8n, A_size=28n, index ptr na kasunod mismo ng stream A) - ang normalize_k14_mesh() ay DAPAT tumama
    pero ang _k14_mesh_desc() ay nagbalik ng None dahil ang index-locality check ay 0.791 < 0.90: kasama sa sinusukat ang BUONG chain
    na may 50,457-idx na hair ng dreads (hindi magkakalapit ang index), kaya TINANGGIHAN ang TAMANG index buffer. Dahil walang
    descriptor, ang max index (65535 - garbage dahil nasa ibang lugar ang hair index) ang naging bilang ng vertex -> crash.
    FIX: (1) _k14_mesh_desc(): ang HEAD (unang 6000 idx) ang sinusukat nang hiwalay; tinatanggap kung (a) buong chain >= 0.9 (dating
    kondisyon - superset), O (b) head >= 0.9 at (buong chain >= 0.7 O ang index buffer ay kasunod mismo ng stream A). Laging max
    index < n. (2) _index_buffer_score(): kapag pumalya ang buong chain, sinusukat din ang head - para hindi lumabas ang maling
    "BABALA: hindi makumpirma ang lokasyon ng mesh buffer" (tama ang seg1+0). (3) read_container(): UNCOMPRESSED na container
    (walang ZLIB wrapper, png2k14-4 na luma) ay nababasa na (_read_raw_chunks; para sa source/2K14 lang). Na-regress sa lahat ng
    2K14 na file na mayroon: PAREHO ang base/descriptor/normalize maliban sa png2k14-4 (bago) na ngayon ay nai-normalize.
------------------------------------------
v44: AYOS ANG NAWAWALANG KILAY SA DIFFUSE (RGB + ALPHA magkatugma na).
    ROOT CAUSE (nasukat sa png2k14 -> png2k20, tiningnan ang diffuse RGB at alpha ng 2K14, ng default na 2K20 at ng output):
      (1) thin_brows() (--brow-thin 12, default) ay nag-e-erode ng mask ng kilay nang 12 px kada gilid. Ang mask ng kilay ng png2k14 ay
          ~40-60 px lang ang kapal at ang mismong guhit ay ~8-10 px, kaya sa KANANG kilay ay 11% lang ng mask ang natira at ang
          natitira ay pinalitan ng kulay ng balat -> NABURA ANG KILAY SA RGB. Ang alpha naman ay hindi dumadaan dito (galing sa
          orihinal), kaya ang v43 ay gumagawa ng makapal na alpha-0 na guhit PERO ang RGB doon ay kulay-balat na.
      (2) Sa 2K20, ang alpha ng diffuse ay MASK ng tint ng game: alpha 0 = HINDI nata-tint, ipinapakita ang RGB ng diffuse mismo
          (kaya ang default na 2K20 ay may maitim na kulay-abong banda sa RGB sa eksaktong lugar ng alpha-0 ng kilay). Kapag alpha 0
          pero kulay-balat/maputla ang RGB, ang lumalabas ay maputlang kilay (o wala). Dapat magkatugma ang RGB at alpha.
    FIX (generic - walang file/offset na naka-hardcode; ang RGB at alpha lang sa banda ng kilay ang ginagalaw):
      * thin_brows(): ADAPTIVE na. Binabawasan ang erosion (12 -> 11 -> ... -> 0) hanggang MANATILI ang hindi bababa sa 60% ng mask
        ng kilay (keep_frac). Ang makakapal na kilay ay pinapanipis pa rin gaya ng dati; ang manipis ay hindi na nabubura.
      * brow_color_from_src(): kinukuha ang TUNAY na kulay ng guhit ng kilay mula sa ORIHINAL na 2K14 diffuse (full-res, sa mga pixel na
        may mataas na coverage ng kilay sa alpha).
      * brow_rgb_boost(): sa BAWAT output size (256/128/64, at 512/1024 ng HD pass), ang RGB ay idinidiin papunta sa kulay ng kilay
        gamit ang PAREHONG coverage (c2) na ginamit sa alpha (brow_alpha_boost ay nagbabalik na rin ng c2). Nagdidilim lang, hindi
        nagpapaputi. Kasama ang portrait (bench/menu) dahil galing ito sa na-encode na diffuse.
    --brow-rgb S (default 0.9; 0 = patayin ang v44 RGB at bumalik sa v43; 0..1 = lakas ng pagdidiin sa RGB ng kilay).
------------------------------------------
v43: AYOS ANG NAWAWALANG KILAY SA ALPHA (png2k14.iff: may hugis na ng kilay ang alpha pero NAWAWALA PA RIN ang kilay).
    ROOT CAUSE (nasukat sa png2k14 -> png2k20): ang kilay sa alpha ng 2K14 ay MANIPIS (~8 px @2048 = ~1 px @256). Ang v42 ay eksaktong
    kinokopya ang alpha na iyon at BOX-downsample ito 2048 -> 256 (8x), kaya ang guhit ay nagiging malabong kulay-abo (alpha ~150-220 imbes
    na ~0): 35 lang na pixel (alpha<100) ang natira sa banda ng kilay vs 204 ng template ng 2K20 (kapal 1.5 px vs 2.9 px), at sa lo_diffuse
    (128) halos ZERO (2 pixel vs 52 ng template). Ang template ng 2K20 ay may makapal (~3 px) na alpha-0 na guhit, kaya ang kilay ay
    NAWAWALA sa game kahit "may hugis" ang alpha. (Hindi ito problema ng v42 heuristic - hindi talaga ito ginagalaw doon - kundi ng downsample.)
    FIX (generic - walang file/offset na naka-hardcode; ang alpha lang ng kilay ang ginagalaw, hindi ang RGB, hairline, o mata):
      * brow_coverage_map(): hinahanap ang TUNAY na rows ng bawat kilay mula sa row-profile ng alpha (lambak sa pagitan ng hairline at kilay,
        at sa pagitan ng kilay at ng guhit ng mata) at kinukuha ang coverage map ng kilay sa FULL resolution (2048) na alpha.
      * brow_alpha_boost(): sa BAWAT output size (256/128/64, at 512/1024 ng HD pass) kinukuwenta ang area-coverage, pinalalakas
        (gain * 256/size, kaya mas malakas sa mas maliit na mapa) at nilalagyan ng 50% na halo (~1 px) para umabot sa ~3 px na kapal; ang alpha
        ay min(alpha, 255*(1-coverage)) - nagdidilim lang, hindi nagpapaputi. Kasama ang portrait (bench/menu) dahil galing ito sa na-encode na diffuse.
      * Resulta sa png2k14 -> png2k20 (256): 35 -> 120 px, 24 -> 48 column; (128): 2 -> 53 px (template: 204/70 at 256, 52 at 128).
    --brow-alpha-gain G (default 3.2; 0 = patayin ang v43 at bumalik sa v42; --brow-alpha off = patayin pati ang v42).
------------------------------------------
v42: AYOS NG ALPHA NG KILAY (generic). Sa 2K20, ang ALPHA ng diffuse ang may hugis ng kilay (alpha 0 sa guhit ng kilay, 255 sa balat).
    Maraming 2K14 diffuse (png2k14, png2k14-2) ang PINTA lang ang kilay sa RGB at FLAT 255 ang alpha doon (ang alpha ay para lang sa
    hairline/balbas), kaya ang eksaktong kopya ng alpha ay BINUBURA ang hugis ng kilay sa alpha ng 2K20 -> nawawala/putol ang kilay.
    Ngayon: para sa bawat kilay (BROW_BOXES ng face UV), kung may pintang madilim na kilay (>= 2% ng zone) at walang hugis ng kilay ang alpha
    ng 2K14 (< 1% ng zone ang alpha < 128), gagawa ng alpha mula sa DILIM ng pinta (malambot ang gilid; ang alpha lang sa loob ng zone ang
    ginagalaw). Kung may hugis na ng kilay ang alpha (hal. png2k14-1), HINDI ginagalaw. Kapag walang silbi ang alpha ng 2K14 at alpha ng target
    ang iniwan, pinapalitan din ang kilay sa alpha ng target ng hugis mula sa pinta ng 2K14. Ang RGB ay hindi ginagalaw, at ang beard-detail ay
    gumagamit pa rin ng ORIHINAL na alpha (hindi ma-sha-sharpen ang kilay). --brow-alpha off = eksaktong dating gawi.
------------------------------------------
v41: DALAWANG BAGONG AYOS SA MGA 2K14 NA KALBO ANG LUMALABAS (generic - walang pangalan/bilang ng file na naka-hardcode).
    (1) png2k14-1.iff: HATI-HATI ang hair ng 2K14 sa ilang submesh (14 submesh vs 13 ng target: 12 = pangunahing hair, 13 = dagdag na
        piraso). Dati ang HULING submesh lang ang hair kaya maliit na piraso (384 tris) ang nalilipat -> KALBO. Ngayon: lahat ng
        submesh ng 2K14 mula sa hair slot ng target hanggang sa dulo ay PINAGSASAMA sa isang hair (merge_k14_trailing_hair; --hair-merge off).
    (2) png2k14-2.iff: triangle-list na hair (37,086 tris -> 222,513 idx kapag strip) ay lampas sa lumang 200,000 na limit ng
        find_hi_chain/find_hi_table kaya HINDI NAKIKITA ang hair record -> inakalang kalbo ang 2K14 at itinago ang hair ng target.
        Ngayon 4,000,000 na ang limit (_MAX_SUBMESH_IDX).
    (3) Napakalaking hair (> 5000 unit): ang eksaktong greedy na budget-fit ay O(n^2) sa Python (oras-oras sa 37K tris); gumagamit na ng
        batch-greedy (vectorized) kapag naka-on ang HAIR GROW. --hair-grow off = eksaktong dating algorithm.
------------------------------------------
v40: HAIR GROW - HINDI NA NAWAWALA ANG BRAIDS KAPAG MALAKI ANG HAIR NG 2K14 (png2k14.iff: 20,432 verts / 17,252 tris).
    Dati: ang hair slot ng default na 2K20 ay 954 verts / 2,232 idx lang, kaya tinatanggal ng budget-fit ang ~98% ng triangles at
    ang lumalabas ay halos kalbo (cornrows na lang sa anit, wala ang nakalawit na braids).
    Ngayon: kapag >= 3% ng nakikitang buhok ang mawawala sa pag-fit, ang BUONG hair ng 2K14 ay isinusulat sa bagong, mas malaking
    pos/stream C (dulo ng seg0) at index/stream A (bago ang texture pool sa seg1; inilipat ang pool + header/tier table) at
    in-update ang descriptor (n, sizes, pointers, index total, hair record, tri-count). Kasama ang self-verify; kapag pumalya,
    ang lumang compact na output ang gagamitin. --hair-grow off = eksaktong dating gawi (byte-identical), force = palaging mag-grow.
    Hindi ginagalaw ang lo-mesh (bench/malayuang view) - nananatili ang fit-version nito.
------------------------------------------
v39: AYOS ANG MALING HAIRMASK - ANG MATERIAL ANG NAGIGING HAIRMASK (png2k14-1.iff at mga katulad nito).
    Sa ilang 2K14 .iff, ang 27a62111 (MATERIAL) ay BGRA 256x256 at ang tunay na hair/beard texture na 51c65d83 ay DXT5 512x512.
    Ang locate_k14_hair_bgra() ay BGRA lang ang tinitingnan kaya ang material ang napili (at ang DXT5 fallback ay hindi na
    naaabot). FIX: ang 51c65d83 ang unang hinahanap sa ANUMANG format (BGRA o DXT5); ang fallback na ibang BGRA ay hindi
    na kasama ang material/diffuse/normal/detail (27a62111, 6a482dae, 7ec1fc55, e53c961f).
    (v39b) MikelBrown.iff (2K14 na may TRIANGLE-LIST hair): ang hair record (prim 4, 51,756 idx / 17,252 tris / 20,432 verts) ay hindi
    pumapasa sa find_hi_chain() (strip, count-2) kaya 12 submesh lang ang nakikita at KALBO ang basa; bukod dito, inilipat ng
    tool na nag-edit ang bagong position array / stream A / index buffer sa ibang lugar ng seg0/seg1 (pointer sa descriptor).
    FIX: normalize_k14_mesh() - binabasa ang descriptor, gumagawa ng normalized na (seg0, seg1) view (list -> strip, tamang
    position array at stream A) para sa buong mesh logic. Ang mga legacy na file ay hindi dumadaan dito (returns None).
------------------------------------------
v38: MGA AYOS PARA SA 2K14 .IFF NA DATING HINDI GUMAGANA (png2k14-1.iff, png2k14-2.iff, png2k14-3.iff at mga katulad nito).
    Limang magkakahiwalay na ugat ang natukoy sa tatlong file; lahat ay naayos nang hindi ginagalaw ang gawi sa mga file
    na gumagana na (base 0 / tamang checksum / may buhok = pareho pa rin ang code path):
    (1) "Error -3 ... incorrect data check" (png2k14-2): MALING ADLER-32 CHECKSUM ang zlib chunk ng seg1 (karaniwan sa .iff na
        na-edit/na-repack ng ibang tool, hal. 'EDITED WITH RED MC'), pero BUO at tama ang laki ng deflate data. Tinanggihan
        ng read_container() ang buong file. FIX: _inflate_chunk() - normal na zlib muna; kung checksum lang ang pumalya,
        binabasa ang raw deflate (lalaktawan ang checksum) at tinatanggap LAMANG kapag eksakto ang inaasahang laki. May babala.
    (1b) png2k14-3: kumpleto ang deflate stream pero 15 BYTES ANG KULANG sa idineklarang raw size (na-trim ng tool ang dulo ng
        mip chain - ang 1x1 mip - ng huling texture, 2048x2048 BGRA, nang hindi inupdate ang header). Dati: "Sirang ZLIB chunk".
        FIX: tinatanggap ang pagkakaiba sa DULO na <= _INFLATE_TAIL_TOL (4096 bytes): nilalagyan ng zero (o pinuputol) para
        tumugma sa idineklarang laki, kaya walang nagbabagong offset. Mas malaking pagkakaiba = tunay na sira = tinatanggihan pa rin.
    (2) "Hindi makita ang position array" (png2k14-1): iba ang ORDER ng resource sa seg1 - texture ang nasa simula (27a62111
        @0x0) at ang mesh buffer (type 5d9b6ce2) ay nasa seg1+0x35580, hindi sa 0 gaya ng ipinapalagay ng script. Basura ang
        nabasang index (max 65535 -> 65536 'vertex'). FIX: find_k14_mesh_base() - hinahanap ang tunay na simula ng HiHead index
        buffer (0 muna; tapos mga offset sa resource table; tapos coarse scan) gamit ang index-locality check, at ang mesh logic
        (transfer_shape, remodel_hair, verify_hair_remodel, face_skin_robust) ay binibigyan ng seg1[base:]. Ang texture code ay
        gumagamit pa rin ng buong seg1 (absolute offset mula sa resource table).
    (3) KALBONG 2K14 (png2k14-2: 12 submesh vs 13 ng target): ang 'hair' ay dating laging HULING submesh, kaya ang kilay/pilikmata
        (31 verts, 36 tris) ang napagkamalang buhok at pinalitan nito ang BUONG hair mesh ng target (+ maling UV). FIX:
        _src_has_no_hair() - kapag mas kaunti ang submesh ng 2K14 at ang huling submesh nito ay kapareho ng slot ng target,
        itinuturing na kalbo: itinatago ang hair ng target sa anit, at ang kilay/pilikmata ay normal na lumilipat.
    (4) Mga tahimik/maling fallback: (a) kapag walang hair texture (51c65d83) ang 2K14 pero na-remodel ang hair, dati ay hindi
        ginalaw ang hairmask ng target - ngayon ay nire-retone sa kulay ng buhok ng 2K14 (tulad ng --hair-tex tone);
        (b) face_skin_robust() (ginagamit ng --balance/--detint) ay nagko-CRASH sa mga file na iba ang order (SystemExit ay hindi
        nahuhuli ng 'except Exception') - ngayon ay gumagamit ng mesh view at nahuhuli ang SystemExit (bumabalik sa lumang sukat).
------------------------------------------
v37: SIMPLENG COMMAND -> HD AT SD NA OUTPUT.
        python ConvertX19.py --src png2k14 --dst png2k20.IFF 512
    -> RESULTS/HD/png2k14HD.iff   (diffuse/material/normal/hairmask = 512, detail 256)
    -> RESULTS/SD/png2k14SD.iff   (lahat 256, kasama ang hairmask)
    - Ang huling numero ay ang HD resolution: 512 o 1024. (256 = SD lang.) Default 512 kung walang ibinigay.
    - Ang pangalan ng output ay pangalan ng --src + HD / SD. Hindi kailangan ng .iff sa --src/--dst, at hindi mahalaga
      ang laki ng letra (png2k14 = Png2k14.iff).
    - Isang convert lang ang tumatakbo; ang HD at SD ay parehong hango sa iisang na-verify na 256-base na resulta.
    - Ang lumang paraan (--out FILE.iff) ay gumagana pa rin gaya ng dati (isang file lang, v36 ang gawi).
------------------------------------------
v36: AUTOMATIC UPRES - HIGH-RES NA ANG OUTPUT (DIRECT SA 512, TOTOONG DETALYE).
    Pagkatapos mag-convert (at pumasa ang VERIFY ng 256-base na output), awtomatikong ginagawang high-res ang file:
        diffuse / material / normal = 512,  detail = 256,  hairmask = 512     (--upres-dim MAP=PX para baguhin; --no-upres para patayin)
    HINDI ito simpleng pagpapalaki ng 256: tumatakbo ulit ang parehong mga writer ng texture (diffuse, material, normal, hair) sa
    mas malalaking mapa gamit ang PAREHONG opsyon (--Retone, --detint, --beard-*, --hair-*, atbp.) at ang MISMONG source ng 2K14
    (2048 diffuse, 1024 hair, 512 material, normal na ginawa sa 512), kaya may totoong hibla ng balbas/buhok at pores.
    Ang layout ng texture pool at ang header (tier table, resource table offsets, raw-size field) ay hinango sa TUNAY na high-res
    2K20 iff at na-verify (19/19 entry ng tier table) - hindi simpleng dagdag sa dulo (nag-noise iyon sa laro).
    Ang mga tail mip (32px pababa) ay binubuo ulit mula sa bagong 64px, kaya tugma ang buong mip chain sa bagong mukha.
    Kailangang 256-base na 2K20 template ang --dst; kung hindi, babala lang at 256-base ang output (hindi nasisira ang convert).
    --keep-256 = i-save din ang bersyong hindi upres bilang <out>_256.iff.  Mas matagal ng ~1.5 minuto ang convert dahil sa hd pass.
------------------------------------------
v25: LO-MESH (bench / malayuang view) - AYOS ANG MUKHA AT BUHOK NA KAPAREHO NG HIMESH.
    Dalawang bug ang nahanap sa lo-mesh (ang 3D head+hair na ginagamit sa bench at kapag malayo ang camera):
    (1) MALI ANG PAG-ALIGN ng lo-mesh sa HiHead. Ang dating gawi ay std-matching (anisotropic scale) na may
        ~0.027 na error (halos 5% ng laki ng ulo), kaya mali ang mga kapitbahay na pinagkukunan ng displacement
        at nagmumukhang iba ang mukha. Ang totoo: ang mga vertex ng lo head ay TUNAY NA SUBSET ng mga vertex ng
        HiHead (parehong posisyon) na may iisang isotropic scale + translation lang (nakuha sa ICP, error ~0).
        Ngayon: ICP ang nag-a-align, at ang bawat lo vertex ay kinakabit sa EKSAKTONG katumbas na hi vertex, kaya
        ang mukha ng lo-mesh ay EKSAKTONG KAPAREHO ng bagong himesh (walang smoothing na nagpapalabo).
        Ang mga hindi tugma (bihira) ay gumagamit pa rin ng displacement (k-NN) na tama na ang alignment.
    (2) HINDI NA-REMODEL ANG BUHOK NG LO-MESH. Sa v24 ay HiHead lang ang na-remodel; ang lo-mesh hair ay luma pa ring
        UV at bushy na hugis, pero 2K14 na ang hairmask/lo_hairmask alpha -> putol-putol/transparent ang braids
        kapag malayo o naka-bench. Ngayon ang lo-mesh hair ay PINAPALITAN din ng eksaktong hair ng 2K14, in-place
        (position sa lo space, UV/bones/normal/tangent sa lo record layout, index strip + tri-count sa lo table).
    (3) BUG SA v24 (naayos): ang tunay na record sa seg1 ay [normal, tangent, UV, bones, weights] (28 bytes), hindi
        [UV, bones, weights, normal, tangent]. Dahil sa 12-byte na pagkakaiba ng simula, ang UV/bones ng huling hair
        vertex ay mali at nasulatan ang UV/bones ng huling vertex ng naunang submesh. Tama na ngayon.
    Naka-verify sa sarili: tinitingnan kung tugma ang lo record layout (UV) sa HiHead bago isulat ang lo hair;
    kung hindi tugma, hindi ginagalaw at may babala.
------------------------------------------
v24: HAIR REMODEL (default) - HINDI NA RESHAPE ANG BUHOK.
    Ang dating --hair auto ay nire-RESHAPE lang: hinihila ang mga vertex ng hair ng 2K20 papunta sa surface ng
    hair ng 2K14, pero ang TOPOLOGY (bilang ng vertex/triangle, hair-card layout) ng 2K20 ang nananatili, kaya
    hindi kailanman lalabas ang tunay na estilo ng 2K14 (hal. mahahabang locs/strips laban sa maikling bushy).
    Ang bagong --hair-mode remodel (DEFAULT) ay PINapalitan ang mismong hair mesh ng target ng hair mesh ng
    2K14, IN-PLACE (walang lilipat na layout, walang header surgery):
      - position (SNORM16x4) ng bawat hair vertex ng 2K14 -> hair slot ng 2K20 (w = sign ng tangent.w ng 2K14)
      - stream A (28 bytes/vertex sa seg1: UV, bone idx, weights, normal, tangent) ng 2K14 -> 2K20
        (pareho ang format; ang tangent.w ay isinusulat bilang 0 tulad ng 2K20)
      - index strip ng hair ng 2K14 (nire-rebase ang vertex id) -> hair index range ng target; ang sobrang
        index ay pinupunan ng degenerate (paulit-ulit na huling index), kaya HINDI nagbabago ang idx_count,
        ang laki ng vertex buffer, o ang offset ng kahit anong stream
      - tri-count fields ng hair (record +52 at ang descriptor sa seg0) ay ina-update sa tunay na bilang
      - ang hairmask alpha ay 'bgra' na ang DEFAULT kapag nag-remodel (2K14 UV na ang gamit ng hair, kaya
        dapat 2K14 din ang hair texture); --hair-mask-alpha keep para bumalik sa dati
    Kailangan: kasya ang hair ng 2K14 sa vertex/index budget ng hair submesh ng target. Kung hindi kasya (o
    hindi mahanap ang stream A), NAG-FA-FALLBACK sa dating reshape at may babala.
    --hair-mode reshape = dating gawi. Ang lo-mesh (bench/menu 3D) na hair ay HINDI pa naaayos ng remodel; ang
    gamit nito ay ang reshape-fit (tulad ng dati) para hindi magulo.
------------------------------------------
v23: --Retone NA MAY HIWALAY NA --head AT --material, AT HINDI KASAMA ANG BUHOK SA RETONE.
    Halimbawa:   --Retone --head 5 --material -5      (diffuse mas maputi ng 5, material mas maitim ng 5)
                 --Retone --head -5 --material 5      (kabaligtaran)
    - --head N (-10..10): tono ng bagong DIFFUSE (mukha/balat). --material N (-10..10): tono ng material maps
      (material/lo_material/lod2_material). Negatibo = mas maitim, positibo = mas maputi, 0 = walang retone
      sa bahaging iyon. Kapag ibinigay, ang --head/--material ang nangingibabaw sa --Retone para sa sarili nito;
      ang hindi ibinigay ay sumusunod sa --Retone (AUTO kung walang value, N kung may N, walang retone kung wala).
      Ang --head/--material ay puwede ring gamitin nang walang --Retone.
    - HINDI KASAMA ANG BUHOK: (1) ang kulay ng hairmask/lo_hairmask ay kinukuha na sa ORIHINAL (hindi na-retone)
      na 2K14 diffuse - dati, kasama ito sa nag-iiba kapag ni-retone ang diffuse; (2) sa loob mismo ng diffuse,
      ang mga pixel ng buhok/braids/kilay/balbas (mask mula sa alpha ng 2K14 diffuse; kung walang gamit na
      alpha, ang HAIR_REGIONS) ay iniiwang ORIHINAL ang kulay - balat lang ang nire-retone, malambot ang gilid.
    - Ang tono ng material (--material-tex tone) ay kinukuha na rin sa ORIHINAL na diffuse, kaya hindi ito
      naaapektuhan ng --head; hiwalay talaga ang dalawa.
------------------------------------------
v22: FORMAT-AWARE NA PAGBASA NG 2K14 TEXTURE (ayos sa "noise" at "ayaw gumana" na mga 2K14 iff).
    Dalawang magkaibang ugat ng problema ang natukoy sa mga file na hindi gumagana:
    (1) NOISE SA GAME - ang diffuse (at material) ng ilang 2K14 file ay UNCOMPRESSED A8R8G8B8 (BGRA, descriptor
        format 0x15), hindi DXT5. Ang v21 ay nahahanap nang tama ang resource pero LAGING dine-decode bilang DXT5,
        kaya ang lumalabas na diffuse ay puro kulay-kulay na ingay (asul/berde/pula) at iyon ang naii-encode sa
        2K20 (diffuse, lo, lod2, portrait, normal - lahat galing sa maling diffuse). FIX: ang locate_k14_diffuse()
        ay nagbabalik na ng FORMAT, at decode_k14_rgb()/decode_k14_alpha() ang ginagamit ayon dito (DXT1/DXT5/BGRA).
    (2) "AYAW GUMANA" - ang mga texture ng file na ito ay HINDI power-of-2 (diffuse 600x600, material 1200x600,
        normal 600x600, hair 800x800). Tinatanggihan sila ng lumang pow2 check sa list_k14_textures(), kaya
        hindi nahahanap ang diffuse, bumabagsak sa maling 'dulo ng seg1' na hula (negatibong offset) at
        pumapalya ("Kulang ang DXT5 data"). FIX: tinatanggap na ang anumang laki (4..16384), ang mga DXT decoder
        ay gumagana na sa w/h na hindi multiple ng 4, at ang beard_coverage() ay hindi na umaasa sa divisible
        na laki (dati ay mag-e-error sa 600 -> 256).
    - Kapag talagang hindi mahanap ang diffuse, malinaw na error na (na may listahan ng mga nakitang texture at
      ang mga itinapon at bakit) sa halip na tahimik na maling fallback.
    - Kapag flat/walang silbi ang alpha ng BGRA diffuse, iniiwan ang alpha ng target (hindi nabubura ang kilay/buhok).
    - Walang binago sa shape/hair/normal/portrait logic; ang mga file na gumagana na (hal. png2k14-1.iff, DXT5
      1024x1024) ay pareho pa rin ang resulta.
------------------------------------------
v21: REALISTIC NA BALBAS (hindi clay) + DEFAULT NA ULIT ANG HAIRMASK ALPHA NG 2K20.
    - --hair-mask-alpha ay 'keep' na ulit ang DEFAULT (alpha ng hairmask/lo_hairmask = default ng 2K20). Ang
      8.8.8.8 ARGB na paraan (v20) ay opt-in na lang: --hair-mask-alpha bgra.
    - Ang balbas ay nasa DIFFUSE (RGB + alpha, face UV), hindi sa hairmask. Ang BOX resize 2048 -> 256/128/64
      ang nagpapaklay dito: inaaverage ang bawat 8x8 kaya nawawala ang contrast ng mga kulot/abuhing hibla.
      --beard-detail G (default 1.0): sa loob LAMANG ng balbas (mask mula sa alpha ng 2K14 diffuse), unsharp
      mask para ibalik ang lokal na contrast ng mga hibla (hi/lo/lod2). Balat sa labas: hindi ginagalaw.
    - --beard-normal S (default 1.0): ang normal na galing sa diffuse ay halos flat sa balbas (random ang sign
      ng gradient ng mga hibla kapag na-average). Dinadagdagan ng Sobel relief mula sa beard-enhanced na
      luminance ng 256px diffuse, sa loob lang ng balbas. 0 = off para sa alinman.
------------------------------------------
v20: HAIR/FACIAL-HAIR ALPHA MULA SA 8.8.8.8 ARGB 32bpp (unsigned) NG 2K14 - mas TUMPAK na alpha ng
    hairmask. Dati, ang alpha ng hairmask (128) at lo_hairmask (64) ng 2K20 ay HINDI ginagalaw (retone
    lang ng RGB ang ginagawa), at ang hair alpha ng 2K14 ay kinukuha lang mula sa DXT5 alpha ng diffuse
    (lossy at 2048 -> 256 lang). Ang 2K14 ay may hiwalay na A8R8G8B8 na texture (resource 51c65d83,
    1024x1024, "8.8.8.8 ARGB 32 bpp | unsigned", descriptor format 0x15) - dito nakalagay ang tunay,
    walang-compression na alpha ng buhok/braids/curls/balbas.
    - Binabasa na ngayon ang texture na iyon nang LOSSLESS (byte order B,G,R,A = A8R8G8B8 little-endian),
      at ang ALPHA nito ang isinusulat sa alpha ng hairmask/lo_hairmask ng 2K20 (rgba8raw, 8.8.8.8 din,
      kaya walang compression loss sa pagsusulat). Ang 128 at 64 ay parehong kinukuha DIREKTA mula sa 1024
      (area/BOX average, hindi 1024->128->64) para hindi madoble ang pagkalabo ng manipis na hibla.
    - RGB ng hairmask: pareho pa rin ng dati (retone sa kulay ng buhok, --hair-tex). Alpha lang ang
      dinagdag na pinagmulan.
    - --hair-mask-alpha bgra (default) | keep (iwan ang alpha ng hairmask ng target, dating gawi)
    - May printed na IoU/correlation ng bagong alpha laban sa lumang alpha ng target. PAALALA: kung ibang
      UV layout ang hair ng target kaysa sa hair ng 2K14, MABABA ang IoU at maaaring hindi tumugma ang
      hibla sa hair mesh ng target - i-verify sa laro; --hair-mask-alpha keep para bumalik sa dati.
    - Hindi nagbago: ang diffuse alpha (DXT5 -> EAC, --hair-alpha copy|keep) para sa balbas/kilay.
------------------------------------------
v19: --RETONE FLAG - bagong opsyon para kontrolin ang tono ng KULAY (hindi hugis/detalye) ng bagong
    diffuse at material na mula sa 2K14, hiwalay sa dati nang --material-tex/--hair-tex na logic.
    - --Retone (walang value, "AUTO"): kunin ang EKSAKTONG kulay ng ORIHINAL/default na diffuse AT
      material ng target (2K20) BAGO pa ito mapalitan (relative-gain sample: skin_color_from_diffuse
      para sa diffuse - SKIN_REGIONS/noo-pisngi; overall median para sa material), at i-apply ito
      (parehong relative-gain na paraan tulad ng retone_material/retone_hairmask, kaya nananatili ang
      anino/liwanag/detalye ng bagong mukha) sa bagong diffuse (buong-res na 'src' bago pa gawin ang
      mips/normal/portrait, kaya sumasabay rin dito ang lahat ng derived na texture) at sa material na
      kinuha mula sa 2K14 (kung --material-tex extract ang ginagamit - hugis/detalye pa rin mula sa
      2K14, TONO lang ang papunta sa default; kung --material-tex tone, ang eksistng material ng
      target ay hindi na ginagalaw dahil pareho na ang target sa sarili nitong default na kulay).
    - --Retone 0: kapareho ng walang laman/default - walang retone, normal na pag-convert.
    - --Retone -1..-10: huwag i-match sa default; direktang PAITIMIN ang tono (hindi umaasa sa kulay
      ng default target), mas malaki ang bilang = mas matindi.
    - --Retone 1..10: direktang PAPUTIIN, mas malaki ang bilang = mas matindi.
    - PAALALA: ang "AUTO" mode ay ipinapalagay na magkatulad ang pangkalahatang front-face na layout
      ng diffuse ng target sa 2K14 (forehead/pisngi sa parehong pangkalahatang posisyon, SKIN_REGIONS)
      - i-verify sa laro/preview kung ibang-iba ang template ng target.
------------------------------------------
v18: SD-SOURCE BUGFIX - dating hardcoded 2048x2048 lang ang inaasahang laki ng 2K14 diffuse
    (resource 6a482dae), kaya gumagana lang ang script sa mga 2K14 file na may HD (2048x2048)
    na diffuse. Sa mga 2K14 file na SD (mas mababa ang resolution ng diffuse, hal. 512x512),
    NAHAHANAP pa rin ng locate_k14_diffuse() ang tamang resource sa resource table (offset tama),
    pero itinatapon ito ng lumang sanity-check (`off1 + 2048*2048 <= seg1_len`) dahil hindi na
    ito kasya sa hardcoded 2048x2048 na palagay - bumabagsak papunta sa lumang "dulo ng seg1"
    fallback (na kinalkula/calibrated lang para sa laki ng HD file), na nagreresulta sa MALING
    (kadalasan negatibong) offset at "Kulang ang DXT5 data" na error.
    FIX: locate_k14_diffuse() ay gumagamit na ngayon ng list_k14_textures() (parehong resource-
    table na paraan gaya ng material/normal extraction) para AWTOMATIKONG makuha ang TUNAY na
    lapad/taas ng diffuse mula sa descriptor nito, anuman ang aktwal na resolution (HD o SD) -
    ang decode_dxt5_rgb/alpha ay gumagamit na rin ng tunay na w/h na ito (hindi na hardcoded
    2048x2048). Dagdag: ang --brow-thin (dating fixed na pixel count "@2048") ay awtomatikong
    ni-scale na ngayon batay sa tunay na lapad ng diffuse (hal. 12px sa 2048 -> ~3px sa 512),
    para pareho ang PROPORSYON ng epekto anuman ang resolution ng source - walang epekto sa
    lumang HD na resulta (12*2048/2048 = 12, eksaktong kapareho ng dati).
------------------------------------------
MERGE NOTE: idinagdag mula sa ibang branch (V3, na huling nasa v14e) ang buong LO-MESH na feature
    (locate_lomesh, read_lomesh_xyz, laplacian_smooth_disp, transfer_lomesh_shape, --lomesh flag, at
    ang invocation nito sa main() pagkatapos ng texture conversion) - hindi ito organic na umunlad sa
    branch na ito (v15-v17 dito ay NORMAL MAP feature, hiwalay na landas). Walang ibang nabago sa
    normal-map/v17 code; tingnan ang v14b/v14c/v14d/v14e sa ibaba para sa kasaysayan ng lo-mesh mismo.
------------------------------------------
v17: NORMAL MAP FROM DIFFUSE - mas MATINDING DETAIL (feedback: masyadong makinis/kulang sa detalye
    ang v16 kumpara sa hinahangad na resulta - dapat kasing-detalyado ng totoong baked normal map,
    may malinaw na hair-strand ridges at pore/wrinkle texture, hindi lang malabong undulation).
    - BUGFIX sa multi-LEVEL na pagsasama (v16): ang bawat antas ng image pyramid dati ay hinahati
      sa BILANG ng antas (/=10 kapag level=9) - kaya sa halip na DUMAGDAG ang detalye habang
      tumataas ang --normal-level, LUMALAMBOT/NAGIGING-MAS-SMOOTH ang resulta (10x humihina ang
      pinong per-pixel na detalye mula sa level 0, na-average lang ng malawak na antas). Naitama:
      WEIGHTED SUM na ngayon (hindi average/walang paghahati sa bilang) - ang pinong/full-res na
      antas (level 0) ang may PINAKAMALAKING timbang (1.0) kaya DOMINANTE pa rin ito (pores/
      hairline/wrinkle), bawat mas magaspang na antas ay dagdag lang (kalahati ng timbang ng
      nauna) na malawak/macro na undulation SA IBABAW ng pinong detalye - hindi na ito nadidiluto.
    - BAGONG DEFAULT na --normal-strength: 8 (dating 1.55). Kahit tama na ang weighting sa itaas,
      masyadong mahina pa rin ang 1.55 para sa antas ng detalye na hinahangad - sa pagsubok
      (side-by-side laban sa reference na binigay), 8 ang pinakamalapit. Puwede pa ring itaas (mas
      matalas/dramatic) o babain (mas subtle, mas malapit sa v16) - --normal-strength 4..14 ang
      makatwirang range depende sa gusto.
    - Walang pagbabago sa ibang parameter/default (--normal-level 9, --normal-blur-sharp 0,
      --normal-filter sobel) at sa _write_normal_maps tail (BOX resize/lod2 layout/encode).
------------------------------------------
v16: NORMAL MAP FROM DIFFUSE - default na ngayon ang pag-GENERATE ng normal map mula sa diffuse
    (hindi na literal na extraction mula sa 2K14 resource 7ec1fc55, tingnan ang v15 sa ibaba para
    doon - naka-opt-in pa rin ito bilang --normal-tex extract kung gusto pa ring gamitin).
    Dahilan: hindi laging maaasahan/pareho ang kalidad ng 2K14 normal resource sa iba't ibang file,
    kaya sa halip, ang parehong "hi" diffuse (2048x2048, pagkatapos ng brow-thin kung meron) na
    ginagamit din sa pag-encode ng diffuse texture ang ginagawang HEIGHT MAP (luminance) at doon
    kinukuha ang normal gamit ang SOBEL operator - multi-LEVEL/multi-scale (image pyramid, 0..Level
    na antas, bawat antas ay kalahati ng resolution ng nauna) para may kasamang parehong pino
    (pore/wrinkle-scale) at malawak (buong hugis ng noo/pisngi/ilong) na detalye, hindi lang single-
    pixel na ingay. Mga parameter (BAGONG default value sa v17, tingnan sa itaas):
    - Strength (default 8, dating 1.55 sa v16) = multiplier ng gradient (dx,dy) bago i-normalize sa
      unit vector - mas mataas = mas matarik/mas malalim ang bump.
    - Level (default 9) = bilang ng ADDITIONAL na antas ng image pyramid na isasama sa gradient
      (0 = isang antas/full-res lang; 9 = full-res hanggang ~1/512 resolution, WEIGHTED SUM ng
      gradient sa lahat ng antas - tingnan ang v17 sa itaas para sa bugfix ng pagsasamang ito).
    - Blur/Sharp (default 0) = pre-filter sa height bago kunin ang gradient: negatibo = box blur
      (radius = |value| px), positibo = unsharp-mask sharpen, 0 = walang ginagawa.
    - Filter (default/tanging suportado: sobel) = 3x3 Sobel operator para sa dx/dy.
    - Zrange -1..+1 = pagkatapos i-normalize ang (dx*strength, dy*strength, 1) sa unit vector,
      lahat ng component (kasama ang Z) ay nasa -1..+1; X/Y lang ang isinusulat (R/G, kapareho ng
      convention ng v15 - Z ay kinakalkula pa rin ng laro/shader), 0-255 unsigned-normalized.
    - --normal-tex diffuse (BAGONG DEFAULT) | extract (dating default, literal mula 2K14) | off
    - --normal-strength, --normal-level, --normal-blur-sharp, --normal-filter = mga parameter sa itaas
    - PAALALA: tulad ng v15, hindi 100% garantisado ang eksaktong SIGN/polarity ng X/Y (depende sa
      tangent-space convention ng laro) - suriin sa laro (tingnan kung tama ang pagliko ng ilaw sa
      gilid ng ilong/pisngi); kung baligtad, i-flip lang ang channel (255-value) bago i-encode.
      Gayundin, hindi ito totoong "baked" normal (walang tunay na 3D detail/pores na sculpted sa
      mesh) - hinuhugot lang ang detalye mula sa CONTRAST ng diffuse texture, kaya kasing-flat ng
      diffuse ang magiging normal kung flat/walang contrast ang diffuse sa lugar na iyon.
------------------------------------------
v15: NORMAL MAP - dinadagdag na ang pagconvert ng normal map (dating "Hindi pa rin nito ginagawa").
    Ang normal map ng 2K14 (resource 7ec1fc55, DXT5, karaniwa'y 512x512 pero puwedeng iba depende
    sa file) ay naka-encode sa "DXT5nm"-style: HINDI ginagamit ang R/B channel ng RGB block (halos
    itim/constant - artifact lang ng DXT1-style RGB compression sa loob ng DXT5), at ang tunay na
    direksyon ng normal ay nasa G channel at sa ALPHA channel (mas mataas ang precision ng alpha
    block kaysa sa RGB block). NA-VERIFY (hindi hula) kung alin ang X at alin ang Y sa pamamagitan
    ng "mirror-symmetry test": hinati ang parehong 2K14 normal at 2K20 target normal sa kaliwa/
    kanang kalahati, ini-flip ang kanan, at tiningnan kung aling channel ang BUMABALIKTAD
    (anti-symmetric - ito ang X, dahil sa tunay na mukha kapag na-mirror ang posisyon ay dapat
    babaligtad din ang direksyon ng X component) at alin ang HINDI nagbabago (symmetric - ito ang
    Y, dahil hindi naaapektuhan ng left-right mirror ang patayong direksyon). Resulta: sa 2K14,
    G = X at Alpha = Y; sa 2K20 target (rg88raw), R = X at G = Y - kaya 2K14 G -> 2K20 R, 2K14
    Alpha -> 2K20 G. Direktang kopya ang byte value (parehong unsigned-normalized 0-255 na
    representasyon ng -1..1 sa X/Y, Z ay kinakalkula pa rin ng laro/shader), walang retone/rescale
    - kapareho ng ginagawa sa MATERIAL (extract, hindi tone), kasama ang parehong auto-square-crop
    kung hindi parisukat ang nahanap na resource.
    - --normal-tex extract (default) | off (huwag galawin ang normal ng target)
    - --k14-normal-off (opsyonal) = manual na offset ng normal ng 2K14 sa seg1
    - --k14-normal-tile (opsyonal) = kung atlas/hindi parisukat, aling tile (0-based)
    - PAALALA: ang G=X/Alpha=Y na pagmamapa ay batay sa PATTERN ng mirror-symmetry test (parehong
      direksyon ng anti-/symmetric na signal sa 2K14 at sa target) - hindi ito 100% garantisadong
      tama ang eksaktong SIGN/polarity (halimbawa kung baligtad ang X sign sa pagitan ng dalawang
      laro), dahil dalawang magkaibang pigura/mukha ang sample. Suriin pa rin sa laro (tingnan kung
      tama ang pagliko ng ilaw sa gilid ng ilong/pisngi) - kung baligtad, i-flip lang ang channel
      (255 - value) bago i-encode.
------------------------------------------
v14: BENCH/MENU PORTRAIT - natukoy at inaayos na ang tunay na dahilan ng "bumabalik sa dating mukha kapag
    naka-bench" (2K20 MOBILE). Hindi ito separate na 'LoHead mesh' (ang docstring dati ay mali/hula lang) -
    isa palang HIWALAY NA RESOURCE sa resource table ng target (type 5d9b6ce2, hindi kasama sa 7 na
    named resource na dating nakikita, may sariling 240-byte descriptor) na naglalaman ng BUONG MIP CHAIN
    (ETC2_RGBA8, 512x256 hanggang 8x4, 2 magkatabing kopya ng parehong 256x256 mukha bawat antas) - ito ang
    GINAGAMIT ng laro kapag zoomed-out/malayo ang camera (bench, menu). Na-verify sa pamamagitan ng
    eksperimento (zero-out test): kapag na-zero ito, NAWAWALA ang buong ulo kapag naka-bench - kumpirmadong
    critical/load-bearing ito, hindi lang cosmetic.
    FIX: hinahanap na ngayon ang resource na ito sa resource table (type 5d9b6ce2, may laman) at binubuo ang
    bagong mip chain mula sa BAGONG na-convert na 'hi' diffuse (256x256 mula 2K14) + kaakibat na alpha
    (parehong pinagmumulan ng normal na diffuse conversion) - hindi na basta LUMANG mukha ng target ang
    naiiwan. Hindi 100% eksaktong tugma sa orihinal na baking algorithm ng 2K (grayscale/desaturated na
    "clay render" ang itsura ng orihinal), pero laging may bagong nilalaman (hindi na blangko/default).
    - --portrait extract (default) | off (huwag galawin, dating gawi)
    - --portrait-off (opsyonal) = manual na offset sa seg1 ng portrait resource
    - PAALALA: batay ito sa ISANG (1) target file lang na nasuri; kung ibang layout/offset ang gamit ng
      ibang 2K20 mobile target, gagamitin ang fallback offset na may babala - i-verify pa rin sa laro.
------------------------------------------
v13: MATERIAL TEXTURE - AUTO-RESIZE FIX (literal extract pa rin ang DEFAULT, hindi tone).
    BUGFIX: sa v12, ang resource 27a62111 ng 2K14 ay ine-extract nang literal at basta bino-box-resize papunta
    sa 256/128/64 anuman ang aktwal na laki/hugis nito. Sa ilang 2K14 file, ang resource na iyon pala ay hindi
    512x512 kundi isang mas malaking ATLAS (hal. 4096x2048 = 2 magkatabing 2048x2048 na tile) - ang basta
    pag-squish ng buong atlas papunta sa parisukat (walang pag-alala sa aspect ratio) ang gumagawa ng
    guhit-guhit/warped na material, lalo na sa lod2_material (64x64) na siyang ginagamit kapag malayo ang
    view - kaya nasisira ang mukha kapag malayuan kahit maayos kapag malapit.
    FIX: kapag hindi parisukat ang nahanap, AUTO-CROP muna sa isang parisukat na TILE (hindi na basta
    i-squish/i-warp) bago i-resize pababa - tingnan ang _auto_square_crop(). Kung magkatabi/magkapatong ang
    mga parisukat na tile (eksaktong multiple ang mas mahabang gilid), kukunin ang tile #0 by default -
    --k14-material-tile para pumili ng ibang tile. Kung hindi eksaktong multiple, center-crop na lang.
    - --material-tex extract (default, HINDI tone) | tone | off
    - PAALALA: ang auto-crop ay inaayos lang ang HUGIS (aspect ratio) nang walang warp - hindi nito
      ginagarantiya na ang laman ng na-crop na tile ay talagang "material"/specular na content ng mukha;
      i-preview at tingnan pa rin kung tama ang tile bago i-finalize (--k14-material-tile).
------------------------------------------
v12: MATERIAL TEXTURE - TINANGGAL ang auto tone (retone) at LITERAL nang kinokopya ang material texture ng 2K14.
    (Ang v11 ay kumuha ng maling texture - 256x256 na flat gray. Naayos na.)
    - Ang tunay na material texture ng 2K14 ay ang 512x512 DXT1 na body/skin texture (resource 27a62111 sa
      resource table ng 2K14; dibdib/tiyan/balikat, magkatabing kaliwa-kanan) - pareho ng UV layout at papel ng
      'material' ng 2K20. Hinahanap ito ng script mismo (resource table sa header + 240-byte descriptor sa seg0),
      hindi na kailangan ng manual offset.
    - Eksaktong kopya: walang retone, walang gain, walang pagbabago sa kulay/tono. BOX resize lang 512 -> 256
      (material), 128 (lo_material), 64 (lod2_material). Ang lod2_material ay sinusunod ang sariling layout
      (vertical shift) ng orihinal na lod2 material ng target, tulad ng ginagawa sa lod2 diffuse.
    - --material-tex extract (default) | off (huwag galawin ang material ng target)
    - Inalis: ang 'tone' mode at ang --material-color.
    - --k14-material-off (opsyonal) = manual na offset ng 512x512 DXT1 sa seg1 ng 2K14.
------------------------------------------
v10: HAIR ALPHA - kinokopya na ngayon ang ALPHA CHANNEL ng diffuse ng 2K14 (ang DXT5 alpha; dito nakalagay
    kung saan ang buhok/kilay/bigote/balbas: 0 = buhok, 255 = balat) papunta sa alpha ng diffuse ng 2K20
    (hi 256, lo 128, lod2 64). Dati, ang alpha ay laging ang orihinal ng target (`preserve_alpha_from`)
    kaya ang hugis ng buhok/kilay/balbas sa alpha ay galing pa rin sa template at hindi sa 2K14.
    - Dine-decode ang DXT5 alpha ng 2K14 (2048x2048), nire-resize (BOX) sa 256/128/64, at ang lod2 ay dumadaan
      din sa parehong layout (roll + shift ng kalahati) tulad ng RGB.
    - Eksaktong kopya ang alpha (walang pagbabago sa hugis): ang --brow-thin/--brow-lighten ay RGB lang ang
      naaapektuhan, hindi ang alpha.
    - Bagong EAC alpha encoder (ETC2_RGBA8): brute-force na hanap ng pinakamahusay na base/multiplier/table
      bawat 4x4 block (exact ang mga flat na block: 0 o 255).
    - --hair-alpha copy (default) | keep (ibalik ang dating gawi: iingatan ang alpha ng target)
------------------------------------------
v9: dalawang bug fix sa HAIR RESHAPE:
    - "walang buhok ang 2K14 pero hindi nawawala ang hair sa target" - dati, kapag halos walang
      buhok ang 2K14 (o hindi pasa ang size/location guard), pinag-print lang ang babala pero
      HINDI talaga ginagalaw ang hair ng target (ang docstring/print noon ay nagsasabing dapat
      itago ito sa loob ng anit, pero wala talagang code para dito - naiwan lang ang orihinal na
      hair mode ng target, kaya nakikita pa rin ito). Na-implement na ngayon ang tunay na
      pag-collapse (idinidikit ang bawat hair vertex sa pinakamalapit na punto sa balat), at
      ginaan ang size/location guard na dating madaling nagkakamali sa totoong buhok na malayo
      lang ang laki (hal. maikli vs. mataas/malaki).
    - "may facial hair ang 2K14 AT ang target pero hindi ito nireresize/nirereshape" - dati'y ISA
      lang ang submesh na itinuturing na 'hair' (ang huling submesh bilang default), kaya kung
      hiwalay na submesh ang balbas/bigote (facial hair) sa target, dumaan lang ito sa generic
      na TOPOLOGY matcher: kapag magkaiba ang bilang ng vertex ng facial-hair mesh ng 2K14 at ng
      target (madalas ito, iba't ibang estilo/resolution), walang nahahanap na katumbas, kaya
      "SUMUSUNOD sa katabing vertex" lang ito (bahagyang sumusunod sa balat) at nanatili itong
      halos default ang hugis. Ang --hair-sub / --src-hair-sub ay tumatanggap na ngayon ng
      LISTAHAN na pinaghihiwalay ng kuwit (hal. --hair-sub 12,9 --src-hair-sub 12,9), kaya puwede
      mo nang ituro ang facial-hair submesh bilang PANGALAWANG 'hair-like' na rehiyon at ma-fit
      din ito gamit ang parehong ICP approach - tingnan ang tala sa dulo ng chat kung paano
      hanapin ang index nito.
------------------------------------------
v7: pinagsama ang pinakamagandang bahagi ng v4 at v6:
    - HEAD/SUBMESH MATCHING: mula sa v6 - batay sa TOPOLOGY (bilang ng vertex + koneksyon
      ng edge, sa lokal na index) + residual-check laban sa galaw ng balat, HINDI sa
      vertex-id at HINDI sa layo ng hugis. Mas matatag ito kaysa sa payak na vertex-id-set
      na pagtutugma ng v4, lalo na kapag magkaiba ang layout ng target.
    - HAIR RESHAPE: mula sa v4 - payak na smoothed closest-point (ICP) na pag-fit, per-vertex,
      walang strand-rigid na paghahati at walang push-out-of-skin na margin. Ibinalik ito dahil
      ito ang gumagana nang mas maganda kaysa sa v6's strand-rigid na pag-fit para sa maraming
      hairstyle. (Kung braids/locs/dreadlocks ang hairstyle at gusto pa rin ang strand-rigid na
      paraan ng v6, gamitin na lang ang cyberface_shape_convert-6.py.)
    - MATERIAL TEXTURE: bago sa v7 - ang material map (specular/complexion detail) ng target ay
      nire-retone gamit ang bagong kulay ng balat (kinukuha sa noo/pisngi ng 2K14 diffuse), kapareho
      ng paraan na ginagawa na sa HAIR TEXTURE (retone, hindi literal na extraction) - tingnan ang
      paliwanag sa ibaba kung bakit retone at hindi direktang pagkuha mula sa 2K14.
------------------------------------------
I-convert ang KAHIT ANONG 2K14 cyberface .iff papunta sa KAHIT ANONG 2K20 .iff (template/target):

  1. HEAD SHAPE  - inililipat ang eksaktong vertex positions ng HiHead mula sa 2K14 (walang offset/scale).
                   Ang pagtutugma ng mga submesh ay batay sa TOPOLOGY (bilang ng vertex + koneksyon ng
                   mga edge, sa lokal na index), HINDI sa vertex-id at HINDI sa layo ng hugis. Kaya gumagana
                   kahit iba ang layout ng target (hal. 2k20-2: iba ang bilang ng vertex ng teeth/lashes kaya
                   lumilipat ang mga id) at kahit malayo ang mukha ng 2K14 sa mukha ng target.
                   Ang mga bahaging walang katumbas (o iba ang kahulugan sa 2K14) ay SUMUSUNOD sa galaw ng
                   mga katabing tugmang vertex, kaya walang butas/bitak.
  2. HAIR SHAPE  - ang hair submesh ng target ay ifi-fit (payak na smoothed closest-point, tulad ng v4) sa
                   hair ng 2K14, kahit anong hairstyle/bilang ng vertex; kung walang buhok ang 2K14, itinatago
                   ang hair ng target sa loob ng anit (mula sa v6).
  3. TEXTURE     - diffuse: kinukuha MULA SA 2K14 file (2048x2048 DXT5), nire-resize, ine-encode sa 2K20 ETC2
                   at isinusulat sa hi (256), lo (128), lod2 (64). Iniingatan ang alpha ng target.
                   HAIR TEXTURE: ang hairmask (128) at lo_hairmask (64) ng target ay nire-retone sa kulay ng
                   buhok ng 2K14 (kinukuha sa mga rehiyon ng buhok ng 2K14 diffuse).
                   MATERIAL TEXTURE: ang material (256), lo_material (128) at lod2_material (64) ng target ay
                   LITERAL na pinapalitan ng material texture ng 2K14 (ang 512x512 DXT1 body/skin texture, resource
                   27a62111, nire-resize sa 256/128/64). Walang auto tone / retone.

Hindi pa rin nito ginagawa: detail map. (Ang "LoHead mesh" na dating nakalista dito ay naging
BENCH/MENU PORTRAIT pala - tingnan ang v14 sa itaas; ginagawa na ito ngayon. Ang NORMAL MAP ay
ginagawa na rin ngayon - DEFAULT na ngayon GENERATE mula sa diffuse (Sobel, tingnan ang v16 sa
itaas); ang literal na extraction mula sa 2K14 resource (v15) ay opt-in pa rin.)
Numpy at Pillow lang ang kailangan.

Gamit:
  python cyberface_shape_convert.py --src "2k14.iff" --dst "2k20.IFF" --out out.iff
  ... --no-texture | --no-shape | --brow-thin 20 | --brow-lighten 0.3 | --lod2-layout auto|game|aligned
  ... --hair auto|off|force | --hair-sub 12,9 --src-hair-sub 12,9 (facial hair bilang 2nd hair-like submesh)
  ... --hair-tex tone|off | --hair-color 38,28,24
  ... --hair-mask-alpha bgra|keep   (bgra = default v20: alpha ng hairmask mula sa 8.8.8.8 ARGB ng 2K14)
  ... --hair-alpha copy|keep   (copy = kopyahin ang alpha ng 2K14 diffuse -> 2K20 diffuse; default)
  ... --material-tex extract|tone|off | --k14-material-tile 0 | --material-color 200,162,136   (extract = default)
  ... --normal-tex diffuse|extract|off   (diffuse = BAGONG DEFAULT, generate mula sa diffuse via Sobel;
      extract = dating default, literal mula 2K14 resource 7ec1fc55 | --k14-normal-off 0x... | --k14-normal-tile 0)
  ... --normal-strength 8 | --normal-level 9 | --normal-blur-sharp 0 | --normal-filter sobel
      (mga parameter ng --normal-tex diffuse lang; walang epekto sa extract/off; strength default
      ay 8 mula v17 - dating 1.55 sa v16, tingnan ang v17 sa itaas kung bakit)
  ... --lomesh extract|off   (extract = default, mula V3/v14b: i-deform ang Lo-mesh 3D head+hair
      na ginagamit sa bench/menu gamit ang parehong displacement field ng HiHead; tingnan ang
      MERGE NOTE sa itaas)
"""
import os
import re
import sys
import struct
import zlib
import argparse
try:
    from scipy.spatial import cKDTree as _cKDTree
except Exception:      # (v51) scipy ay kailangan lang sa surface-projection ng balat
    _cKDTree = None
import collections
import numpy as np

MAGIC = bytes.fromhex('94ef3bff')
SNORM = 32767.0

# ============================================================================
# ETC2 codec at texture map locator (galing sa cyberface_tool.py)
# ============================================================================
MOD_TABLE = [(2, 8, -2, -8), (5, 17, -5, -17), (9, 29, -9, -29), (13, 42, -13, -42),
             (18, 60, -18, -60), (24, 80, -24, -80), (33, 106, -33, -106), (47, 183, -47, -183)]

T_H_TABLE = [3, 6, 11, 16, 23, 32, 41, 64]


def _clamp(v):
    return 0 if v < 0 else (255 if v > 255 else v)


def _ext4(v): return (v << 4) | v
def _ext6(v): return (v << 2) | (v >> 4)
def _ext7(v): return (v << 1) | (v >> 6)


def _bits(byte_val, hi, lo):
    return (byte_val >> lo) & ((1 << (hi - lo + 1)) - 1)


def _set_bits(hi, lo, field_val):
    width = hi - lo + 1
    return (field_val & ((1 << width) - 1)) << lo


# ============================================================
# ETC2 codec (individual / differential / T / H / Planar)
# ============================================================

def _pixel_indices(b4, b5, b6, b7):
    idxbits = (b4 << 24) | (b5 << 16) | (b6 << 8) | b7
    idx = [[0, 0, 0, 0] for _ in range(4)]
    for x in range(4):
        for y in range(4):
            bp = x * 4 + y
            msb = (idxbits >> (bp + 16)) & 1
            lsb = (idxbits >> bp) & 1
            idx[y][x] = (msb << 1) | lsb
    return idx


def _pack_pixel_indices(idx1, idx2):
    pix_idx = {}
    k = 0
    for x in range(2):
        for y in range(4):
            pix_idx[(x, y)] = idx1[k]; k += 1
    k = 0
    for x in range(2, 4):
        for y in range(4):
            pix_idx[(x, y)] = idx2[k]; k += 1
    idxbits = 0
    for x in range(4):
        for y in range(4):
            bp = x * 4 + y
            pi = pix_idx[(x, y)]
            msb = (pi >> 1) & 1; lsb = pi & 1
            idxbits |= msb << (bp + 16)
            idxbits |= lsb << bp
    return (idxbits >> 24) & 0xFF, (idxbits >> 16) & 0xFF, (idxbits >> 8) & 0xFF, idxbits & 0xFF


def decode_t_mode(b):
    b0, b1, b2, b3, b4, b5, b6, b7 = b
    r0_4 = (_bits(b0, 4, 3) << 2) | _bits(b0, 1, 0)
    g0_4 = _bits(b1, 7, 4)
    bl0_4 = _bits(b1, 3, 0)
    r1_4 = _bits(b2, 7, 4)
    g1_4 = _bits(b2, 3, 0)
    bl1_4 = _bits(b3, 7, 4)
    cw = (_bits(b3, 3, 2) << 1) | _bits(b3, 0, 0)
    c0 = (_ext4(r0_4), _ext4(g0_4), _ext4(bl0_4))
    c1 = (_ext4(r1_4), _ext4(g1_4), _ext4(bl1_4))
    d = T_H_TABLE[cw]
    palette = [
        c0,
        tuple(_clamp(c1[k] + d) for k in range(3)),
        c1,
        tuple(_clamp(c1[k] - d) for k in range(3)),
    ]
    out = np.zeros((4, 4, 3), dtype=np.uint8)
    idx = _pixel_indices(b4, b5, b6, b7)
    for y in range(4):
        for x in range(4):
            out[y, x] = palette[idx[y][x]]
    return out


def decode_h_mode(b):
    b0, b1, b2, b3, b4, b5, b6, b7 = b
    c0_12 = (_bits(b0, 6, 0) << 5) | (_bits(b1, 4, 3) << 3) | (_bits(b1, 1, 0) << 1) | _bits(b2, 7, 7)
    c1_12 = (_bits(b2, 6, 0) << 5) | _bits(b3, 7, 3)
    cw = (_bits(b3, 2, 2) << 2) | (_bits(b3, 0, 0) << 1) | (1 if c0_12 > c1_12 else 0)
    def split12(v):
        return _bits(v, 11, 8), _bits(v, 7, 4), _bits(v, 3, 0)
    r0, g0, bl0 = split12(c0_12)
    r1, g1, bl1 = split12(c1_12)
    c0 = (_ext4(r0), _ext4(g0), _ext4(bl0))
    c1 = (_ext4(r1), _ext4(g1), _ext4(bl1))
    d = T_H_TABLE[cw]
    palette = [
        tuple(_clamp(c0[k] + d) for k in range(3)),
        tuple(_clamp(c0[k] - d) for k in range(3)),
        tuple(_clamp(c1[k] + d) for k in range(3)),
        tuple(_clamp(c1[k] - d) for k in range(3)),
    ]
    out = np.zeros((4, 4, 3), dtype=np.uint8)
    idx = _pixel_indices(b4, b5, b6, b7)
    for y in range(4):
        for x in range(4):
            out[y, x] = palette[idx[y][x]]
    return out


def decode_planar_mode(b):
    b0, b1, b2, b3, b4, b5, b6, b7 = b
    c0r6 = _bits(b0, 6, 1)
    c0g7 = (_bits(b0, 0, 0) << 6) | _bits(b1, 6, 1)
    c0b6 = (_bits(b1, 0, 0) << 5) | (_bits(b2, 4, 3) << 3) | (_bits(b2, 1, 0) << 1) | _bits(b3, 7, 7)
    cHr6 = (_bits(b3, 6, 2) << 1) | _bits(b3, 0, 0)
    cHg7 = _bits(b4, 7, 1)
    cHb6 = (_bits(b4, 0, 0) << 5) | _bits(b5, 7, 3)
    cVr6 = (_bits(b5, 2, 0) << 3) | _bits(b6, 7, 5)
    cVg7 = (_bits(b6, 4, 0) << 2) | _bits(b7, 7, 6)
    cVb6 = _bits(b7, 5, 0)
    c0 = (_ext6(c0r6), _ext7(c0g7), _ext6(c0b6))
    cH = (_ext6(cHr6), _ext7(cHg7), _ext6(cHb6))
    cV = (_ext6(cVr6), _ext7(cVg7), _ext6(cVb6))
    out = np.zeros((4, 4, 3), dtype=np.uint8)
    for y in range(4):
        for x in range(4):
            for k in range(3):
                val = (x * (cH[k] - c0[k]) + y * (cV[k] - c0[k]) + 4 * c0[k] + 2) >> 2
                out[y, x, k] = _clamp(val)
    return out


def _planar_mode_check(b0, b1, b2, b3):
    diffbit = (b3 >> 1) & 1
    if diffbit == 0:
        return 'individual'
    r1_5 = _bits(b0, 7, 3); rd = _bits(b0, 2, 0)
    if rd >= 4: rd -= 8
    r2_5 = r1_5 + rd
    g1_5 = _bits(b1, 7, 3); gd = _bits(b1, 2, 0)
    if gd >= 4: gd -= 8
    g2_5 = g1_5 + gd
    bl1_5 = _bits(b2, 7, 3); bd = _bits(b2, 2, 0)
    if bd >= 4: bd -= 8
    bl2_5 = bl1_5 + bd
    if r2_5 < 0 or r2_5 > 31: return 'T'
    if g2_5 < 0 or g2_5 > 31: return 'H'
    if bl2_5 < 0 or bl2_5 > 31: return 'planar'
    return 'differential'


def decode_etc2_block(b):
    b0, b1, b2, b3, b4, b5, b6, b7 = b
    diffbit = (b3 >> 1) & 1
    flipbit = b3 & 1
    tidx1 = (b3 >> 5) & 0x7
    tidx2 = (b3 >> 2) & 0x7
    out = np.zeros((4, 4, 3), dtype=np.uint8)
    mode = 'individual'
    base1 = base2 = None

    if diffbit == 0:
        r1 = (b0 >> 4) & 0xF; r1v = _ext4(r1); r2 = b0 & 0xF; r2v = _ext4(r2)
        g1 = (b1 >> 4) & 0xF; g1v = _ext4(g1); g2 = b1 & 0xF; g2v = _ext4(g2)
        bl1 = (b2 >> 4) & 0xF; bl1v = _ext4(bl1); bl2 = b2 & 0xF; bl2v = _ext4(bl2)
        base1 = (r1v, g1v, bl1v); base2 = (r2v, g2v, bl2v)
    else:
        r1_5 = (b0 >> 3) & 0x1F; rd = b0 & 0x7
        if rd >= 4: rd -= 8
        r2_5 = r1_5 + rd
        g1_5 = (b1 >> 3) & 0x1F; gd = b1 & 0x7
        if gd >= 4: gd -= 8
        g2_5 = g1_5 + gd
        b1_5 = (b2 >> 3) & 0x1F; bd = b2 & 0x7
        if bd >= 4: bd -= 8
        b2_5 = b1_5 + bd
        if r2_5 < 0 or r2_5 > 31:
            mode = 'T'
        elif g2_5 < 0 or g2_5 > 31:
            mode = 'H'
        elif b2_5 < 0 or b2_5 > 31:
            mode = 'planar'
        else:
            mode = 'differential'
            def e5(v): return (v << 3) | (v >> 2)
            base1 = (e5(r1_5), e5(g1_5), e5(b1_5)); base2 = (e5(r2_5), e5(g2_5), e5(b2_5))

    if mode == 'T':
        return decode_t_mode(b), mode, False
    if mode == 'H':
        return decode_h_mode(b), mode, False
    if mode == 'planar':
        return decode_planar_mode(b), mode, False

    idx = _pixel_indices(b4, b5, b6, b7)
    for x in range(4):
        for y in range(4):
            pidx = idx[y][x]
            sub = (0 if x < 2 else 1) if flipbit == 0 else (0 if y < 2 else 1)
            base = base1 if sub == 0 else base2
            tidx = tidx1 if sub == 0 else tidx2
            m = MOD_TABLE[tidx][pidx]
            out[y, x] = (_clamp(base[0] + m), _clamp(base[1] + m), _clamp(base[2] + m))
    return out, mode, False


def _relax(img_f32, mask_bool, iterations):
    if not mask_bool.any():
        return img_f32
    result = img_f32.copy()
    for _ in range(iterations):
        padded = np.pad(result, ((1, 1), (1, 1), (0, 0)), mode='reflect')
        neighbor_avg = (
            padded[:-2, 1:-1] + padded[2:, 1:-1] +
            padded[1:-1, :-2] + padded[1:-1, 2:]
        ) / 4.0
        result[mask_bool] = neighbor_avg[mask_bool]
    return result


def simple_fill(img, mask, iterations=30):
    mask_bool = mask if mask.dtype == bool else mask > 0
    if not mask_bool.any():
        return img
    img_pyr = [img.astype(np.float32)]
    mask_pyr = [mask_bool]
    cur_img, cur_mask = img_pyr[0], mask_pyr[0]
    while min(cur_img.shape[0], cur_img.shape[1]) > 8:
        h, w = cur_img.shape[0] // 2, cur_img.shape[1] // 2
        if h < 1 or w < 1:
            break
        nxt_img = np.zeros((h, w, 3), dtype=np.float32)
        nxt_mask = np.zeros((h, w), dtype=bool)
        for by in range(h):
            for bx in range(w):
                blk = cur_img[by * 2:by * 2 + 2, bx * 2:bx * 2 + 2]
                bmk = cur_mask[by * 2:by * 2 + 2, bx * 2:bx * 2 + 2]
                known = ~bmk
                if known.any():
                    nxt_img[by, bx] = blk[known].mean(axis=0)
                else:
                    nxt_mask[by, bx] = True
        img_pyr.append(nxt_img)
        mask_pyr.append(nxt_mask)
        cur_img, cur_mask = nxt_img, nxt_mask
    top_img, top_mask = img_pyr[-1], mask_pyr[-1]
    if top_mask.any():
        if (~top_mask).any():
            top_img[top_mask] = top_img[~top_mask].mean(axis=0)
        elif (~mask_bool).any():
            top_img[top_mask] = img[~mask_bool].astype(np.float32).mean(axis=0)
        else:
            top_img[top_mask] = 128.0
    img_pyr[-1] = _relax(top_img, top_mask, iterations)
    for lvl in range(len(img_pyr) - 2, -1, -1):
        fine_img, fine_mask = img_pyr[lvl], mask_pyr[lvl]
        coarse = img_pyr[lvl + 1]
        up = np.repeat(np.repeat(coarse, 2, axis=0), 2, axis=1)
        up = up[:fine_img.shape[0], :fine_img.shape[1]]
        fine_img = fine_img.copy()
        fine_img[fine_mask] = up[fine_mask]
        img_pyr[lvl] = _relax(fine_img, fine_mask, iterations)
    return np.clip(img_pyr[0], 0, 255).astype(np.uint8)


def decode_etc2_image(data, width, height):
    bw = width // 4
    bh = height // 4
    block_size = 16
    needed = bw * bh * block_size
    if len(data) < needed:
        raise ValueError(f"Need {needed} bytes for {width}x{height}, only have {len(data)}")
    img = np.zeros((height, width, 3), dtype=np.uint8)
    mask = np.zeros((height, width), dtype=np.uint8)
    for by in range(bh):
        for bx in range(bw):
            off = (by * bw + bx) * block_size
            rgb_block = data[off + 8:off + 16]
            pix, mode, needs_fill = decode_etc2_block(rgb_block)
            img[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4] = pix
            if needs_fill:
                mask[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4] = 255
    return simple_fill(img, mask)


def decode_etcrgb8_image(data, width, height):
    bw = width // 4
    bh = height // 4
    block_size = 8
    needed = bw * bh * block_size
    if len(data) < needed:
        raise ValueError(f"Need {needed} bytes for {width}x{height}, only have {len(data)}")
    img = np.zeros((height, width, 3), dtype=np.uint8)
    mask = np.zeros((height, width), dtype=np.uint8)
    for by in range(bh):
        for bx in range(bw):
            off = (by * bw + bx) * block_size
            pix, mode, needs_fill = decode_etc2_block(data[off:off + block_size])
            img[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4] = pix
            if needs_fill:
                mask[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4] = 255
    return simple_fill(img, mask)


def decode_rg88raw_image(data, width, height):
    needed = width * height * 2
    if len(data) < needed:
        raise ValueError(f"Need {needed} bytes for {width}x{height}, only have {len(data)}")
    raw = np.frombuffer(data[:needed], dtype=np.uint8).reshape(height, width, 2)
    x = raw[:, :, 0].astype(np.float32) / 255.0 * 2 - 1
    y = raw[:, :, 1].astype(np.float32) / 255.0 * 2 - 1
    z2 = 1.0 - x * x - y * y
    z = np.sqrt(np.clip(z2, 0.0, 1.0))
    b_channel = np.clip(z * 255.0, 0, 255).astype(np.uint8)
    return np.stack([raw[:, :, 0], raw[:, :, 1], b_channel], axis=-1)


def decode_rgba8raw_image(data, width, height):
    """Hair/Beard Mask: straight raw R,G,B,A bytes, no compression."""
    needed = width * height * 4
    if len(data) < needed:
        raise ValueError(f"Need {needed} bytes for {width}x{height}, only have {len(data)}")
    return np.frombuffer(data[:needed], dtype=np.uint8).reshape(height, width, 4).copy()


# ============================================================
# Encoders
# ============================================================

_PLANAR_PTS = [(x, y) for y in range(4) for x in range(4)]
_PLANAR_X_PINV = np.linalg.pinv(np.array([[1.0, x, y] for (x, y) in _PLANAR_PTS]))


def _pack_planar_fields(c0r6, c0g7, c0b6, cHr6, cHg7, cHb6, cVr6, cVg7, cVb6, free_bits):
    b0 = _set_bits(6, 1, c0r6) | _set_bits(0, 0, (c0g7 >> 6) & 0x1)
    b1 = _set_bits(6, 1, c0g7 & 0x3F) | _set_bits(0, 0, (c0b6 >> 5) & 0x1)
    b2 = _set_bits(4, 3, (c0b6 >> 3) & 0x3) | _set_bits(1, 0, (c0b6 >> 1) & 0x3)
    b3 = (_set_bits(7, 7, c0b6 & 0x1) | _set_bits(6, 2, (cHr6 >> 1) & 0x1F)
          | _set_bits(1, 1, 1) | _set_bits(0, 0, cHr6 & 0x1))
    b4 = _set_bits(7, 1, cHg7) | _set_bits(0, 0, (cHb6 >> 5) & 0x1)
    b5 = _set_bits(7, 3, cHb6 & 0x1F) | _set_bits(2, 0, (cVr6 >> 3) & 0x7)
    b6 = _set_bits(7, 5, cVr6 & 0x7) | _set_bits(4, 0, (cVg7 >> 2) & 0x1F)
    b7 = _set_bits(7, 6, cVg7 & 0x3) | _set_bits(5, 0, cVb6)
    b0 |= _set_bits(7, 7, free_bits[0])
    b1 |= _set_bits(7, 7, free_bits[1])
    b2 |= (_set_bits(7, 7, free_bits[2]) | _set_bits(6, 6, free_bits[3])
           | _set_bits(5, 5, free_bits[4]) | _set_bits(2, 2, free_bits[5]))
    return b0, b1, b2, b3, b4, b5, b6, b7


def _find_planar_free_bits(c0r6, c0g7, c0b6, cHr6):
    for free in range(64):
        bits6 = [(free >> i) & 1 for i in range(6)]
        b0, b1, b2, b3 = _pack_planar_fields(c0r6, c0g7, c0b6, cHr6, 0, 0, 0, 0, 0, bits6)[:4]
        if _planar_mode_check(b0, b1, b2, b3) == 'planar':
            return bits6
    return None


def encode_planar_mode(block4x4):
    targets = np.array([block4x4[y, x] for (x, y) in _PLANAR_PTS], dtype=np.float64)
    params = _PLANAR_X_PINV @ targets
    a, b, c = params[0], params[1], params[2]
    c0f, cHf, cVf = a, a + 4 * b, a + 4 * c
    def to6(v): return max(0, min(63, round(v / 255 * 63)))
    def to7(v): return max(0, min(127, round(v / 255 * 127)))
    def q(vec): return [to6(_clamp(round(vec[0]))), to7(_clamp(round(vec[1]))), to6(_clamp(round(vec[2])))]
    c0, cH, cV = q(c0f), q(cHf), q(cVf)
    free_bits = _find_planar_free_bits(c0[0], c0[1], c0[2], cH[0])
    if free_bits is None:
        return None
    return bytes(_pack_planar_fields(c0[0], c0[1], c0[2], cH[0], cH[1], cH[2], cV[0], cV[1], cV[2], free_bits))


def _try_encode_subblock(pixels_8, base_channels):
    best_tidx, best_err, best_idx = 0, None, [0] * 8
    for tidx in range(8):
        table = MOD_TABLE[tidx]
        total_err = 0
        idxs = []
        for px in pixels_8:
            best_pi, best_pe = 0, None
            for pi in range(4):
                m = table[pi]
                cand = (_clamp(base_channels[0] + m), _clamp(base_channels[1] + m), _clamp(base_channels[2] + m))
                e = sum((cand[k] - px[k]) ** 2 for k in range(3))
                if best_pe is None or e < best_pe:
                    best_pe = e; best_pi = pi
            idxs.append(best_pi); total_err += best_pe
        if best_err is None or total_err < best_err:
            best_err = total_err; best_tidx = tidx; best_idx = idxs
    return best_tidx, best_idx, best_err


def _encode_block(block4x4):
    left = [tuple(block4x4[y, x]) for x in range(2) for y in range(4)]
    right = [tuple(block4x4[y, x]) for x in range(2, 4) for y in range(4)]
    avgL = np.mean(left, axis=0); avgR = np.mean(right, axis=0)

    def to5(v): return max(0, min(31, round(v / 255 * 31)))
    def ext5(v): return (v << 3) | (v >> 2)
    L5 = [to5(c) for c in avgL]; R5 = [to5(c) for c in avgR]
    deltas = [R5[i] - L5[i] for i in range(3)]
    diff_ok = all(-4 <= d <= 3 for d in deltas)

    candidates = []

    if diff_ok:
        baseL = tuple(ext5(v) for v in L5)
        baseR = tuple(ext5(v) for v in R5)
        t1, idx1, _ = _try_encode_subblock(left, baseL)
        t2, idx2, _ = _try_encode_subblock(right, baseR)
        r1, g1, b1 = L5; rd, gd, bd = deltas
        b0 = (r1 << 3) | (rd & 0x7); b1_ = (g1 << 3) | (gd & 0x7); b2_ = (b1 << 3) | (bd & 0x7)
        b3 = (t1 << 5) | (t2 << 2) | (1 << 1) | 0
        b4, b5, b6, b7 = _pack_pixel_indices(idx1, idx2)
        candidates.append(bytes([b0, b1_, b2_, b3, b4, b5, b6, b7]))

    def to4(v): return max(0, min(15, round(v / 255 * 15)))
    def ext4(v): return (v << 4) | v
    L4 = [to4(c) for c in avgL]; R4 = [to4(c) for c in avgR]
    baseL4 = tuple(ext4(v) for v in L4); baseR4 = tuple(ext4(v) for v in R4)
    t1i, idx1i, _ = _try_encode_subblock(left, baseL4)
    t2i, idx2i, _ = _try_encode_subblock(right, baseR4)
    r1, g1, b1 = L4; r2, g2, b2 = R4
    b0 = (r1 << 4) | r2; b1_ = (g1 << 4) | g2; b2_ = (b1 << 4) | b2
    b3 = (t1i << 5) | (t2i << 2) | (0 << 1) | 0
    b4, b5, b6, b7 = _pack_pixel_indices(idx1i, idx2i)
    candidates.append(bytes([b0, b1_, b2_, b3, b4, b5, b6, b7]))

    planar_bytes = encode_planar_mode(block4x4)
    if planar_bytes is not None:
        candidates.append(planar_bytes)

    target = block4x4.astype(np.int32)
    best_bytes, best_err = None, None
    for cand in candidates:
        recon = decode_etc2_block(cand)[0].astype(np.int32)
        err = int(np.sum((recon - target) ** 2))
        if best_err is None or err < best_err:
            best_err, best_bytes = err, cand
    return best_bytes


EAC_TABLE = np.array([
    [-3, -6, -9, -10, 2, 5, 8, 9], [-3, -7, -10, -13, 2, 6, 9, 12],
    [-2, -5, -8, -13, 1, 4, 7, 12], [-2, -4, -6, -13, 1, 3, 5, 12],
    [-3, -6, -8, -12, 2, 5, 7, 11], [-3, -7, -9, -11, 2, 6, 8, 10],
    [-4, -7, -8, -11, 3, 6, 7, 10], [-3, -5, -8, -11, 2, 4, 7, 10],
    [-2, -6, -8, -10, 1, 5, 7, 9], [-2, -5, -8, -10, 1, 4, 7, 9],
    [-2, -4, -8, -10, 1, 3, 7, 9], [-2, -5, -7, -10, 1, 4, 6, 9],
    [-3, -4, -7, -10, 2, 3, 6, 9], [-1, -2, -3, -10, 0, 1, 2, 9],
    [-4, -6, -8, -9, 3, 5, 7, 8], [-3, -5, -7, -9, 2, 4, 6, 8]], dtype=np.int32)


def decode_eac_alpha_image(data, width, height):
    """ETC2_RGBA8: ang unang 8 bytes ng bawat 16-byte na block ay EAC alpha (base, multiplier|table,
    16 x 3-bit index, column-major x*4+y, MSB muna). Returns HxW uint8."""
    bw, bh = width // 4, height // 4
    need = bw * bh * 16
    if len(data) < need:
        raise ValueError(f"Need {need} bytes for {width}x{height}, only have {len(data)}")
    arr = np.frombuffer(bytes(data[:need]), np.uint8).reshape(bh, bw, 16)[..., :8]
    base = arr[..., 0].astype(np.int32)
    mult = (arr[..., 1] >> 4).astype(np.int32)
    tbl = (arr[..., 1] & 15).astype(np.int64)
    bits = np.zeros((bh, bw), np.uint64)
    for i in range(6):
        bits = (bits << np.uint64(8)) | arr[..., 2 + i].astype(np.uint64)
    out = np.zeros((height, width), np.uint8)
    for x in range(4):
        for y in range(4):
            idx = ((bits >> np.uint64(45 - 3 * (x * 4 + y))) & np.uint64(7)).astype(np.int64)
            out[y::4, x::4] = np.clip(base + EAC_TABLE[tbl, idx] * mult, 0, 255).astype(np.uint8)
    return out


def encode_eac_alpha_image(alpha):
    """HxW uint8 -> EAC alpha blocks (8 bytes bawat 4x4, row-major ang pagkakasunod ng block).
    Ang mga flat na block (lahat pareho ang halaga) ay exact (multiplier 0). Ang iba ay brute-force:
    lahat ng table (16) x multiplier (1..15) x base (0..255), pinakamababang squared error."""
    a = np.asarray(alpha, dtype=np.int32)
    h, w = a.shape
    assert h % 4 == 0 and w % 4 == 0, "width/height must be multiples of 4"
    bh, bw = h // 4, w // 4
    blk = a.reshape(bh, 4, bw, 4).transpose(0, 2, 3, 1).reshape(-1, 16)      # (nb, 16) sa pagkakasunod x*4+y
    nb = blk.shape[0]
    base = blk.min(1).astype(np.int64)
    mult = np.zeros(nb, np.int64)
    tbl = np.zeros(nb, np.int64)
    idx_all = np.zeros((nb, 16), np.int64)
    var = np.flatnonzero(blk.max(1) != blk.min(1))
    if len(var):
        v = blk[var]
        n = len(var)
        best_err = np.full(n, np.iinfo(np.int64).max, np.int64)
        best_b = np.zeros(n, np.int64)
        best_m = np.ones(n, np.int64)
        best_t = np.zeros(n, np.int64)
        bases = np.arange(256, dtype=np.int32)
        vals = np.arange(256, dtype=np.int32)
        rows = np.arange(n)
        for t in range(16):
            for m in range(1, 16):
                lv = np.clip(bases[:, None] + EAC_TABLE[t][None, :] * m, 0, 255)        # (256 base, 8)
                E = ((vals[:, None, None] - lv[None, :, :]) ** 2).min(2)               # (256 val, 256 base)
                tot = E[v].sum(1)                                                       # (n, 256)
                b = tot.argmin(1)
                e = tot[rows, b].astype(np.int64)
                upd = e < best_err
                best_err[upd], best_b[upd], best_m[upd], best_t[upd] = e[upd], b[upd], m, t
        lv = np.clip(best_b[:, None] + EAC_TABLE[best_t] * best_m[:, None], 0, 255)      # (n, 8)
        idx_all[var] = ((v[:, :, None] - lv[:, None, :]) ** 2).argmin(2)
        base[var], mult[var], tbl[var] = best_b, best_m, best_t
    bits = np.zeros(nb, np.uint64)
    for i in range(16):
        bits |= idx_all[:, i].astype(np.uint64) << np.uint64(45 - 3 * i)
    out = np.zeros((nb, 8), np.uint8)
    out[:, 0] = base
    out[:, 1] = (mult << 4) | tbl
    for j in range(6):
        out[:, 2 + j] = ((bits >> np.uint64(40 - 8 * j)) & np.uint64(0xFF)).astype(np.uint8)
    return out.tobytes()


def encode_etc2_image(img_rgb, preserve_alpha_from=None, alpha=None):
    """alpha (HxW uint8) = i-encode bilang bagong EAC alpha; kung wala, preserve_alpha_from = kopyahin ang
    alpha bytes ng lumang data; kung wala rin, solidong 255."""
    arr = np.array(img_rgb, dtype=np.int32)
    h, w, _ = arr.shape
    assert h % 4 == 0 and w % 4 == 0, "width/height must be multiples of 4"
    alpha_blocks = None
    if alpha is not None:
        alpha = np.asarray(alpha)
        assert alpha.shape == (h, w), f"alpha {alpha.shape} != rgb {(h, w)}"
        alpha_blocks = encode_eac_alpha_image(alpha)

    if preserve_alpha_from is not None:
        preserve_alpha_from = bytes(preserve_alpha_from)
        expected = (w // 4) * (h // 4) * 16
        if len(preserve_alpha_from) < expected:
            raise ValueError(
                f"Original ETC2 chunk is too short: need {expected}, "
                f"only have {len(preserve_alpha_from)}"
            )

    out = bytearray()
    const_alpha_block = bytes([255, 0, 0, 0, 0, 0, 0, 0])

    block_no = 0
    for by in range(h // 4):
        for bx in range(w // 4):
            block = arr[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4]
            rgb_bytes = _encode_block(block)
            if alpha_blocks is not None:
                alpha_bytes = alpha_blocks[block_no * 8:block_no * 8 + 8]
            elif preserve_alpha_from is not None:
                a0 = block_no * 16
                alpha_bytes = preserve_alpha_from[a0:a0 + 8]
            else:
                alpha_bytes = const_alpha_block
            out += alpha_bytes
            out += rgb_bytes
            block_no += 1
    return bytes(out)


def encode_etcrgb8_image(img_rgb):
    arr = np.array(img_rgb, dtype=np.int32)
    h, w, _ = arr.shape
    assert h % 4 == 0 and w % 4 == 0, "width/height must be multiples of 4"
    out = bytearray()
    for by in range(h // 4):
        for bx in range(w // 4):
            block = arr[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4]
            out += _encode_block(block)
    return bytes(out)


def encode_rg88raw_image(img_rgb):
    arr = np.array(img_rgb, dtype=np.uint8)
    h, w, _ = arr.shape
    return arr[:, :, :2].tobytes()


def encode_rgba8raw_image(img_rgba):
    arr = np.array(img_rgba, dtype=np.uint8)
    h, w = arr.shape[0], arr.shape[1]
    if arr.shape[2] == 3:
        arr = np.concatenate([arr, np.full((h, w, 1), 255, dtype=np.uint8)], axis=2)
    return arr.tobytes()


# ============================================================
# Map layout / auto-location
# ============================================================

KNOWN_MAPS = {
    'diffuse':  (373322, 256, 256, 'etc2'),
    'material': (438858, 256, 256, 'etcrgb8'),
    'normal':   (471626, 256, 256, 'rg88raw'),
    'detail':   (602698, 128, 128, 'etcrgb8'),
}

_DIFFUSE_SIZE, _MATERIAL_SIZE, _NORMAL_SIZE, _DETAIL_SIZE = 65536, 32768, 131072, 8192
_LO_DIFFUSE_SIZE, _LO_MATERIAL_SIZE, _LO_NORMAL_SIZE, _LO_DETAIL_SIZE = 16384, 8192, 32768, 2048
_HAIRMASK_SIZE, _LO_HAIRMASK_SIZE = 65536, 16384
_LOD2_DIFFUSE_SIZE, _LOD2_MATERIAL_SIZE, _LOD2_NORMAL_SIZE = 4096, 2048, 8192
_LOD2_GAP = 128

SYNC_TARGETS = {
    'diffuse': ['lo_diffuse', 'lod2_diffuse'],
    'material': ['lo_material', 'lod2_material'],
    'normal': ['lo_normal', 'lod2_normal'],
    'detail': ['lo_detail'],
    'hairmask': ['lo_hairmask'],
    'lo_diffuse': ['lod2_diffuse'],
    'lo_material': ['lod2_material'],
    'lo_normal': ['lod2_normal'],
}

KNOWN_MAPS.update({
    'lo_diffuse':  (313930, 128, 128, 'etc2'),
    'lo_material': (330314, 128, 128, 'etcrgb8'),
    'lo_normal':   (338506, 128, 128, 'rg88raw'),
    'lo_detail':   (371274, 64, 64, 'etcrgb8'),
    'lod2_diffuse':  (599466, 64, 64, 'etc2'),
    'lod2_material': (303562, 64, 64, 'etcrgb8'),
    'lod2_normal':   (305610, 64, 64, 'rg88raw'),
})

_NO_FALLBACK_MAPS = ('hairmask', 'lo_hairmask')


def _locate_normal_anchor(stream_bytes, window=_NORMAL_SIZE, step=2):
    arr = np.frombuffer(stream_bytes, dtype=np.uint8).astype(np.float64)
    n = len(arr)
    if n < window:
        return None
    cs = np.concatenate(([0.0], np.cumsum(arr)))
    cs2 = np.concatenate(([0.0], np.cumsum(arr ** 2)))
    starts = np.arange(0, n - window + 1, step)
    wsum = cs[starts + window] - cs[starts]
    wsum2 = cs2[starts + window] - cs2[starts]
    mean = wsum / window
    var = np.clip(wsum2 / window - mean ** 2, 0.0, None)
    std = np.sqrt(var)
    best = int(np.argmin(std))
    return int(starts[best]), float(mean[best]), float(std[best])


def _locate_lo_normal_anchor(stream_bytes, hi_diffuse_off, window=_LO_NORMAL_SIZE, step=2):
    if hi_diffuse_off is None or hi_diffuse_off < window:
        return None
    return _locate_normal_anchor(stream_bytes[:hi_diffuse_off], window=window, step=step)


def _locate_lod2_normal_anchor(stream_bytes, lo_diffuse_off, window=_LOD2_NORMAL_SIZE, step=2):
    if lo_diffuse_off is None:
        return None
    expected = lo_diffuse_off - _LOD2_GAP - window
    if expected >= 0 and expected + window <= len(stream_bytes):
        arr = np.frombuffer(stream_bytes[expected:expected + window], dtype=np.uint8).astype(np.float64)
        mean = float(arr.mean())
        std = float(arr.std())
        if std < 30.0 and 85.0 <= mean <= 170.0:
            return expected, mean, std
    if lo_diffuse_off < window:
        return None
    return _locate_normal_anchor(stream_bytes[:lo_diffuse_off], window=window, step=step)


def locate_maps(stream_bytes):
    result = _locate_normal_anchor(stream_bytes)
    if result is None:
        return None, False, None, None, False
    normal_off, mean, std = result
    diffuse_off = normal_off - _MATERIAL_SIZE - _DIFFUSE_SIZE
    material_off = normal_off - _MATERIAL_SIZE
    detail_off = normal_off + _NORMAL_SIZE
    hairmask_off = detail_off + _DETAIL_SIZE

    lo_detail_off = diffuse_off - _LO_DETAIL_SIZE
    lo_normal_off = lo_detail_off - _LO_NORMAL_SIZE
    lo_material_off = lo_normal_off - _LO_MATERIAL_SIZE
    lo_diffuse_off = lo_material_off - _LO_DIFFUSE_SIZE

    lo_mean = lo_std = None
    lo_stats_ok = False
    if diffuse_off >= 0:
        lo_result = _locate_lo_normal_anchor(stream_bytes, diffuse_off)
        if lo_result is not None:
            found_off, lo_mean, lo_std = lo_result
            lo_stats_ok = (lo_std < 30.0) and (85.0 <= lo_mean <= 170.0)
            if lo_stats_ok and found_off != lo_normal_off:
                delta = found_off - lo_normal_off
                if delta != -_LO_HAIRMASK_SIZE:
                    print(f"NOTE: Lohead block sits {delta:+d} byte(s) from fixed back-to-back prediction; using independently-detected position.", file=sys.stderr)
                lo_normal_off += delta
                lo_detail_off += delta
                lo_material_off += delta
                lo_diffuse_off += delta

    lod2_stats_ok = False
    lod2_normal_off = lod2_material_off = lod2_diffuse_off = None
    lod2_result = _locate_lod2_normal_anchor(stream_bytes, lo_diffuse_off)
    if lod2_result is not None:
        found_off, lod2_mean, lod2_std = lod2_result
        lod2_stats_ok = (lod2_std < 30.0) and (85.0 <= lod2_mean <= 170.0)
        if lod2_stats_ok:
            lod2_normal_off = found_off
            lod2_material_off = lod2_normal_off - _LOD2_MATERIAL_SIZE
            lod2_diffuse_off = lod2_material_off - _LOD2_DIFFUSE_SIZE
            if lod2_diffuse_off < 0 or lod2_normal_off + _LOD2_NORMAL_SIZE > lo_diffuse_off:
                lod2_stats_ok = False
                lod2_normal_off = lod2_material_off = lod2_diffuse_off = None

    maps = {
        'diffuse': (diffuse_off, 256, 256, 'etc2'),
        'material': (material_off, 256, 256, 'etcrgb8'),
        'normal': (normal_off, 256, 256, 'rg88raw'),
        'detail': (detail_off, 128, 128, 'etcrgb8'),
        'lo_diffuse': (lo_diffuse_off, 128, 128, 'etc2'),
        'lo_material': (lo_material_off, 128, 128, 'etcrgb8'),
        'lo_normal': (lo_normal_off, 128, 128, 'rg88raw'),
        'lo_detail': (lo_detail_off, 64, 64, 'etcrgb8'),
    }

    if hairmask_off + _HAIRMASK_SIZE <= len(stream_bytes):
        maps['hairmask'] = (hairmask_off, 128, 128, 'rgba8raw')

    lo_hairmask_gap = diffuse_off - (lo_detail_off + _LO_DETAIL_SIZE)
    if lo_hairmask_gap == _LO_HAIRMASK_SIZE:
        maps['lo_hairmask'] = (lo_detail_off + _LO_DETAIL_SIZE, 64, 64, 'rgba8raw')
    elif lo_hairmask_gap not in (0, _LO_HAIRMASK_SIZE):
        print(f"NOTE: {lo_hairmask_gap} unexplained byte(s) between end of Lohead and start of Hihead Diffuse.", file=sys.stderr)

    if lod2_stats_ok:
        maps.update({
            'lod2_diffuse': (lod2_diffuse_off, 64, 64, 'etc2'),
            'lod2_material': (lod2_material_off, 64, 64, 'etcrgb8'),
            'lod2_normal': (lod2_normal_off, 64, 64, 'rg88raw'),
        })

    hi_ok = (std < 25.0) and (90.0 <= mean <= 165.0) and (diffuse_off >= 0)
    confident = hi_ok and lo_stats_ok and (lo_diffuse_off >= 0)
    return maps, confident, mean, std, lod2_stats_ok


def _resolve_map(stream_bytes, map_name):
    maps, confident, mean, std, lod2_confident = locate_maps(stream_bytes)
    if maps is not None and (confident or (map_name.startswith('lod2_') and lod2_confident)) and map_name in maps:
        return maps[map_name]
    if maps is None:
        print("WARNING: stream too short to auto-locate maps; falling back to reference offsets.", file=sys.stderr)
    else:
        print(f"WARNING: low-confidence auto-location (anchor mean={mean:.1f} std={std:.1f}) - falling back to reference offsets.", file=sys.stderr)
    if map_name in _NO_FALLBACK_MAPS:
        sys.exit(f"No fallback offset available for '{map_name}'. Use `info` or hunt manually with --offset.")
    return KNOWN_MAPS[map_name]


# ============================================================
# Decode / encode dispatch
# ============================================================

def _decode(chunk, width, height, fmt):
    if fmt == 'etc2':
        return decode_etc2_image(chunk, width, height)
    elif fmt == 'etcrgb8':
        return decode_etcrgb8_image(chunk, width, height)
    elif fmt == 'rg88raw':
        return decode_rg88raw_image(chunk, width, height)
    elif fmt == 'rgba8raw':
        return decode_rgba8raw_image(chunk, width, height)
    sys.exit(f"Unknown format {fmt}")


def _encode(img_arr, fmt):
    if fmt == 'etc2':
        return encode_etc2_image(img_arr)
    elif fmt == 'etcrgb8':
        return encode_etcrgb8_image(img_arr)
    elif fmt == 'rg88raw':
        return encode_rg88raw_image(img_arr)
    elif fmt == 'rgba8raw':
        return encode_rgba8raw_image(img_arr)
    sys.exit(f"Unknown format {fmt}")


# ============================================================================
# Container (2K IFF: header + ZLIB chunks)
# ============================================================================
_INFLATE_TAIL_TOL = 4096        # (v38) pinakamalaking pagkakaiba sa laki sa dulo ng chunk na papayagan (bytes)


_SALVAGE_RUN = 1024        # (v48) pinakamaikling run ng parehong byte (0x00 / 0xFF) sa COMPRESSED data na ituturing na sirang rehiyon
_K14_DAMAGED = []          # (v48) [(start, end), ...] sa seg1 ng 2K14 na nawala/apektado dahil sa sirang deflate stream
_K14_DAMAGED_TEX = set()   # (v48) mga pangalan ng texture ng 2K14 na nasa loob ng _K14_DAMAGED (hindi gagamitin)
_K14_DAMAGE_FILTER = [True]
_K14_TAINT_ARR = [None]     # (v49) absolute seg1 byte offsets na MAGKAIBA ang decode (umaasa sa nawalang data) - per-byte, hindi lang range
_K14_REPAIR_HAIR = [True]   # (v49) AYUSIN ang sirang hair texture (at i-remodel pa rin) imbes na awtomatikong mag-reshape
_K14_REPAIR_CTX = {}        # (v49) {'s0m','s1m','sk'}: ang 2K14 mesh na gagamitin para sa UV footprint ng hair
_K14_REPAIRED_TEX = set()   # (v49) mga texture na inayos


def _salvage_deflate(blob, raw_expected, off=0):
    """(v48) 2k14-e.iff: SIRA ANG MISMONG COMPRESSED DATA sa gitna ng seg1 (may ~96 KB na puro ZERO bytes sa deflate stream - overwritten /
    zero-filled), kaya tumitigil ang zlib ('invalid stored block lengths') at hindi mabuksan ang buong file, kahit BUO ang stream
    pagkatapos ng sirang rehiyon. Paraan ng pagsagip:
      (1) hanapin kung saan pumalya ang decode (fb) at ang SIRANG RUN (>= _SALVAGE_RUN magkakaparehong byte 0x00/0xFF) bago ito;
          ang valid na output ay hanggang sa simula ng run (V) - kapag walang run: ~8 KB bago ang pagpalya;
      (2) hanapin ang SUSUNOD NA TUNAY NA DEFLATE BLOCK pagkatapos ng sirang rehiyon: bawat bit offset na may dynamic-block header ay
          sinusubukan (stage 1: 4 KB, stage 2: 64 KB, stage 3: BUONG natitirang stream) - tatanggapin LAMANG kung umabot sa final block
          (eof) sa mismong dulo ng chunk (kasama ang Adler-32 trailer), kaya halos imposible ang maling resync;
      (3) ang laki ng nawalang bahagi ay EKSAKTONG nakukuwenta: raw_expected - V - len(suffix) (kaya walang nagbabagong offset ng
          alinmang resource pagkatapos ng sira);
      (4) ang suffix ay dinedecode nang dalawang beses (window na 0x00 at 0xFF) - ang mga byte na magkaiba ay umaasa sa nawalang data
          (back-reference), kaya ang saklaw na iyon ay ituturing ding SIRA.
    Returns (data, [(start, end, uri), ...]) o None kung hindi maisalba. Ang nawalang bahagi ay nilalagyan ng zero."""
    if len(blob) < 64 or (blob[0] & 0x0F) != 8:
        return None
    raw = np.frombuffer(bytes(blob), np.uint8)[2:]
    N = len(raw)
    # (1) saan pumalya
    o, pos, step = zlib.decompressobj(-15), 0, 8192
    failed = False
    try:
        while pos < N:
            o.decompress(raw[pos:pos + step].tobytes())
            pos += step
    except zlib.error:
        failed = True
    if not failed:
        return None                 # walang error sa gitna ng stream - ibang problema ito, hindi ito ang kaso
    o = zlib.decompressobj(-15)
    o.decompress(raw[:pos].tobytes())
    fb = min(N - 1, pos + step)
    for i in range(pos, min(N, pos + step)):
        try:
            o.decompress(raw[i:i + 1].tobytes())
        except zlib.error:
            fb = i
            break
    best = None
    lo = max(0, fb - 600000)
    seg = raw[lo:min(N, fb + 1)]
    for v in (0, 255):
        m = np.concatenate(([0], (seg == v).astype(np.int8), [0]))
        df = np.diff(m)
        for a, b in zip(np.flatnonzero(df == 1), np.flatnonzero(df == -1)):
            if b - a >= _SALVAGE_RUN and (best is None or int(a) + lo > best[0]):
                best = (int(a) + lo, int(b) + lo)
    if best is not None:
        cut, scan_from = best[0], max(best[0], best[1] - 16)
    else:
        cut = max(0, fb - 8192)
        scan_from = cut
    o = zlib.decompressobj(-15)
    prefix = o.decompress(raw[:cut].tobytes())
    prefix = prefix[:max(0, len(prefix) - 258)]          # konserbatibo: isang pinakamahabang match
    V = len(prefix)
    # (2) susunod na tunay na block
    reg = raw[scan_from:]
    nreg = len(reg)
    if nreg < 64:
        return None
    sh = [reg]
    for sft in range(1, 8):
        a = (reg[:-1] >> sft) | ((reg[1:] << (8 - sft)) & 0xFF)
        sh.append(np.concatenate([a, reg[-1:] >> sft]).astype(np.uint8))
    qs = np.sort(np.concatenate([np.flatnonzero(((sh[sft][:nreg - 16] >> 1) & 3) == 2).astype(np.int64) * 8 + sft
                                 for sft in range(8)]))
    zd = (bytes(32768) + prefix)[-32768:]
    for q in qs:
        b, sft = divmod(int(q), 8)
        try:
            out1 = zlib.decompressobj(-15, zd).decompress(sh[sft][b:b + 4000].tobytes())
            if len(out1) < 1500:
                continue
            ob = zlib.decompressobj(-15, zd)
            out2 = ob.decompress(sh[sft][b:b + 65536].tobytes())
            if not (ob.eof or len(out2) >= 60000):
                continue
            tail = sh[sft][b:].tobytes()
            ob0 = zlib.decompressobj(-15, bytes(32768))
            suf = ob0.decompress(tail)
        except zlib.error:
            continue
        if not ob0.eof or len(ob0.unused_data) > 8:
            continue
        H = raw_expected - len(suf)
        if H < V:
            continue
        # (4) taint
        suf2 = zlib.decompressobj(-15, b'\xff' * 32768).decompress(tail)
        t_end, taint, _taint_abs = H, [], None
        if len(suf2) == len(suf):
            dif = np.flatnonzero(np.frombuffer(suf, np.uint8) != np.frombuffer(suf2, np.uint8))
            if len(dif):
                _taint_abs = (H + dif).astype(np.int64)
                t_end = H + int(dif[-1]) + 1
                brk = np.flatnonzero(np.diff(dif) > 2048)             # hiwalay na runs kapag > 2 KB ang pagitan
                st_i = np.concatenate(([0], brk + 1)); en_i = np.concatenate((brk, [len(dif) - 1]))
                taint = [(H + int(dif[a_]), H + int(dif[b_]) + 1, 'apektado') for a_, b_ in zip(st_i, en_i)]
        data = bytes(prefix) + bytes(H - V) + bytes(suf)
        if len(data) != raw_expected:
            continue
        _K14_TAINT_ARR[0] = _taint_abs
        a0 = scan_from + b
        print(f"  BABALA (v48): SIRA ang compressed data ng ZLIB chunk sa offset {off}"
              + (f" ({best[1] - best[0]} bytes ng puro {'ZERO' if raw[best[0]] == 0 else '0xFF'} sa byte {best[0]}-{best[1]})" if best else "")
              + f". Naibalik ang stream sa byte {a0} (nakarating sa dulo, buo ang trailer).")
        print(f"     NAWALA: {H - V} bytes ng data (offset {V:#x}-{H:#x}); {sum(e_ - s_ for s_, e_, _k in taint)} byte pa (hanggang {t_end:#x}) ang "
              f"umaasa sa nawalang data. Nilagyan ng zero ang nawala; ang texture na tumatama sa nawala (o >= 5% ang apektado) ay ituturing na SIRA.")
        return data, [(V, H, 'nawala')] + taint
    return None


def _inflate_chunk(blob, raw_expected, off=0, salvage=None):
    """(v38) TOLERANT na zlib inflate ng isang ZLIB chunk.
    Ang ilang 2K14 .iff (hal. na-edit/na-repack ng ibang tool tulad ng 'RED MC') ay may maling Adler-32
    checksum sa dulo ng zlib stream, kaya nagtataas ng 'incorrect data check' ang normal na zlib.decompress -
    pero ang deflate data mismo ay buo at tama ang laki. Una ang normal na paraan; kung pumalya sa checksum,
    babasahin ang raw deflate (lalaktawan ang 2-byte zlib header at hindi isasaalang-alang ang checksum) at
    tatanggapin LAMANG kung eksakto ang inaasahang laki (raw_expected) - para hindi tumanggap ng sirang data."""
    err = None
    try:
        o = zlib.decompressobj()
        data = o.decompress(blob)
        if o.eof and len(data) == raw_expected:
            return data
        err = f"hindi tugma ang laki ({len(data)} != {raw_expected})"
    except zlib.error as e:
        err = str(e)
    if len(blob) > 2 and (blob[0] & 0x0F) == 8:             # may zlib header (CM=8)
        try:
            o2 = zlib.decompressobj(-15)
            data = o2.decompress(blob[2:])
            if o2.eof and len(data) == raw_expected:
                print(f"  BABALA: maling checksum (Adler-32) ang ZLIB chunk sa offset {off} ({err}), "
                      f"pero buo ang data ({len(data)} bytes) - ipinagpatuloy.")
                return data
            # (v38) png2k14-3: kumpleto ang deflate stream pero 15 bytes ang kulang sa idineklarang laki (na-trim ng tool ang
            # dulo ng mip chain ng huling texture nang hindi inupdate ang header). Tatanggapin LAMANG ang maliit na pagkakaiba
            # sa DULO (<= _INFLATE_TAIL_TOL bytes): lalagyan ng zero (o puputulin) para tumugma sa idineklarang laki, kaya
            # hindi nagbabago ang offset ng alinmang resource. Ang malaking pagkakaiba = tunay na sira -> hindi tatanggapin.
            if o2.eof and 0 < abs(len(data) - raw_expected) <= _INFLATE_TAIL_TOL:
                diff = raw_expected - len(data)
                data = bytes(data) + bytes(diff) if diff > 0 else bytes(data[:raw_expected])
                print(f"  BABALA: ang ZLIB chunk sa offset {off} ay {abs(diff)} byte(s) {'kulang' if diff > 0 else 'sobra'} sa idineklarang "
                      f"laki ({err}). Maliit na pagkakaiba sa DULO lang (karaniwang dulo ng mip chain ng huling texture, hindi "
                      f"ginagamit) - {'nilagyan ng zero' if diff > 0 else 'pinutol'} at ipinagpatuloy.")
                return data
            # (v47) png2k14.iff ("EDITED WITH RED MC"): PUTOL ang deflate stream ng seg1 - walang final block / checksum (eof=False),
            # at 9 bytes ang SOBRA ng nailabas na data sa idineklarang raw size. Dahil naubos ang input bago ang end-of-stream marker,
            # hindi pumapasa sa 'o2.eof' sa itaas. Tatanggapin LAMANG kung maliit ang pagkakaiba sa DULO (<= _INFLATE_TAIL_TOL):
            # puputulin/lalagyan ng zero para tumugma sa idineklarang laki (walang nagbabagong offset). Ang malaking pagkakaiba
            # (hal. sirang data / basura) ay tinatanggihan pa rin.
            if not o2.eof and abs(len(data) - raw_expected) <= _INFLATE_TAIL_TOL:
                diff = raw_expected - len(data)
                data = bytes(data) + bytes(diff) if diff > 0 else bytes(data[:raw_expected])
                print(f"  BABALA: putol ang deflate stream (walang final block/checksum) ng ZLIB chunk sa offset {off}; "
                      f"{abs(diff)} byte(s) {'kulang' if diff > 0 else 'sobra'} sa idineklarang laki ({err}). "
                      f"Maliit na pagkakaiba sa DULO lang - {'nilagyan ng zero' if diff > 0 else 'pinutol'} at ipinagpatuloy.")
                return data
        except zlib.error:
            pass
    if salvage is not None:                      # (v48) sirang compressed data sa gitna - subukang isalba (source na 2K14 lang)
        r = _salvage_deflate(blob, raw_expected, off)
        if r is not None:
            salvage.extend(r[1])
            return r[0]
    raise SystemExit(f"Sirang ZLIB chunk sa offset {off}: {err}")


def read_container(d, salvage=False):
    if d[:4] != MAGIC:
        raise SystemExit("Hindi ito 2K IFF (mali ang magic).")
    hdr_size = struct.unpack('<I', d[4:8])[0]
    off, chunks = hdr_size, []
    while d[off:off + 4] == b'ZLIB':
        raw, comp, flag = struct.unpack('>III', d[off + 4:off + 16])
        dmg = [] if (salvage and len(chunks) >= 1) else None        # (v48) seg1 lang ang sinasagip; ang seg0 (resource table, positions) ay hindi
        data = _inflate_chunk(d[off + 16:off + comp], raw, off, salvage=dmg)
        chunks.append({'off': off, 'comp': comp, 'flag': flag, 'data': bytearray(data), 'modified': False})
        if dmg:
            chunks[-1]['damaged'] = list(dmg)
        off += comp
    if len(chunks) < 2:
        chunks = _read_raw_chunks(d, hdr_size)           # (v45) baka UNCOMPRESSED ang file (walang ZLIB wrapper) - png2k14-4 (luma)
        if len(chunks) < 2:
            raise SystemExit("Kulang ang chunks (kailangan ng seg0 at seg1).")
        off = chunks[-1]['off'] + chunks[-1]['comp']
    return hdr_size, chunks, off


def _read_raw_chunks(d, hdr_size):
    """(v38) png2k14-4: UNCOMPRESSED (raw) ang container - walang 'ZLIB' wrapper; ang seg0 at seg1 ay nakaimbak nang diretso
    pagkatapos ng header (comp == raw). Nasa chunk table ng header ang (raw size, uri, offset) ng bawat chunk, kaya hinahanap
    ito: ang unang chunk ay nasa offset = hdr_size, ang susunod ay nasa dulo ng nauna (magkakadikit), at ang (raw size) ay
    dalawang u32 bago ang offset. Tatanggapin LAMANG kung magkakadikit ang mga chunk at hindi lalampas sa laki ng file;
    kung hindi, walang ibabalik (parang walang nakitang chunk)."""
    n = hdr_size // 4
    if n < 4 or hdr_size > len(d):
        return []
    hu = np.frombuffer(bytes(d[:n * 4]), '<u4')
    chunks, off, start = [], hdr_size, 2
    while len(chunks) < 8 and off < len(d):
        hit = [i for i in range(start, n) if int(hu[i]) == off]
        pick = None
        for i in hit:
            raw = int(hu[i - 2])
            if 0 < raw and off + raw <= len(d):
                pick = (i, raw)
                break
        if pick is None:
            break
        i, raw = pick
        chunks.append({'off': off, 'comp': raw, 'flag': 0, 'data': bytearray(d[off:off + raw]),
                       'modified': False, 'raw_stored': True})
        off += raw
        start = i + 1
    if len(chunks) >= 2:
        print(f"  (v38) UNCOMPRESSED na container (walang ZLIB wrapper): {len(chunks)} chunk, "
              f"{', '.join(str(len(c['data'])) for c in chunks)} bytes; kabuuan hanggang offset {off} ng {len(d)}")
    return chunks if len(chunks) >= 2 else []


def rebuild_container(orig, hdr_size, chunks):
    """I-recompress ang binagong chunks at i-update ang chunk table + 'end' field sa header."""
    hdr = bytearray(orig[:hdr_size])
    old_end = chunks[-1]['off'] + chunks[-1]['comp']
    hd = np.frombuffer(bytes(hdr[:hdr_size // 8 * 8]), '<u8')
    slots = []
    for c in chunks:                      # hanapin ang (offset, comp) pair ng bawat chunk sa header
        hit = [i for i in range(len(hd) - 1) if int(hd[i]) == c['off'] and int(hd[i + 1]) == c['comp']]
        if len(hit) != 1:
            raise SystemExit("Hindi ko makita ang chunk table sa header ng target - ibang layout ito.")
        slots.append(hit[0] * 8)
    blobs, off = [], hdr_size
    for c in chunks:
        if c['modified']:
            z = zlib.compress(bytes(c['data']), 9)
            blob = b'ZLIB' + struct.pack('>III', len(c['data']), 16 + len(z), c['flag']) + z
        else:
            blob = orig[c['off']:c['off'] + c['comp']]
        blobs.append((off, blob))
        off += len(blob)
    for slot, (boff, blob) in zip(slots, blobs):
        struct.pack_into('<QQ', hdr, slot, boff, len(blob))
    if struct.unpack_from('>I', hdr, 8)[0] != old_end:
        raise SystemExit("Hindi tugma ang 'end' field sa header ng target - ibang layout ito.")
    struct.pack_into('>I', hdr, 8, off)
    body = bytes(hdr) + b''.join(b for _, b in blobs)
    size = max(len(orig), (len(body) + 2047) // 2048 * 2048)
    return body + b'\x00' * (size - len(body))


# ============================================================================
# Mesh parsing
# ============================================================================
_MAX_SUBMESH_IDX = 4000000      # (v41) dati 200000: ang hair na triangle-list (37K tris -> 222K idx na strip) ay hindi nakikita -> kalbo


def find_hi_chain(seg0):
    """HiHead submesh table: chain ng records (start, count, count-2); start ng una = 0."""
    w = np.frombuffer(bytes(seg0[:len(seg0) // 4 * 4]), '<u4')
    m = (w[1:-1] >= 3) & (w[1:-1] < _MAX_SUBMESH_IDX) & (w[2:] == w[1:-1] - 2) & (w[:-2] < _MAX_SUBMESH_IDX)
    cand = {int(i) * 4: (int(w[i]), int(w[i + 1])) for i in np.flatnonzero(m)}
    best = None
    for off in sorted(cand):
        if cand[off][0] != 0:
            continue
        for stride in range(0x20, 0x84, 4):
            chain, o = [(off,) + cand[off]], off
            while (o + stride) in cand and cand[o + stride][0] == chain[-1][1] + chain[-1][2]:
                o += stride
                chain.append((o,) + cand[o])
            if len(chain) >= 8 and (best is None or len(chain) > len(best)):
                best = chain
    if best is None:
        raise SystemExit("Hindi makita ang HiHead submesh table.")
    return [(s, c) for _, s, c in best]


def strip_to_tris(a):
    tris = []
    for i in range(len(a) - 2):
        x, y, z = int(a[i]), int(a[i + 1]), int(a[i + 2])
        if x == y or y == z or x == z:
            continue
        tris.append((x, y, z) if i % 2 == 0 else (y, x, z))
    return tris


def submesh_indices(seg1, rec):
    s, c = rec
    return np.frombuffer(bytes(seg1[s * 2:(s + c) * 2]), '<u2')


def _index_buffer_score(seg1, base, recs):
    """(v38) Gaano ka-'totoo' ang index buffer ng HiHead kung nasa seg1+base. Ang tunay na triangle strip ay
    magkakalapit ang magkakasunod na index (locality ~0.98-0.99) at maliit ang max (bilang ng vertex ng ulo,
    ilang libo); ang basura/texture data ay ~0.1-0.5 na may 0xFFFF. Returns locality (0..1) o -1 kung hindi kasya."""
    total = recs[-1][0] + recs[-1][1]
    if base < 0 or base + total * 2 > len(seg1) or total < 8:
        return -1.0
    def _score(n_idx):
        idx = np.frombuffer(bytes(seg1[base:base + n_idx * 2]), '<u2').astype(np.int64)
        if int((idx == 0xFFFF).sum()) > 0 or int(idx.max()) > 40000:
            return 0.0
        # (v38) huwag tanggapin ang rehiyon na halos puro zero/constant (hal. itim na bahagi ng texture: perfect ang 'locality'
        # pero hindi index buffer). Ang tunay na ulo ay may daan-daan hanggang libo-libong vertex at halos lahat ay ginagamit.
        mx = int(idx.max())
        if mx < 200 or len(np.unique(idx)) < 0.5 * (mx + 1):
            return 0.0
        return float((np.abs(np.diff(idx)) <= 600).mean())
    full = _score(total)
    if full >= _MESH_BASE_MIN_SCORE or total <= 6000:
        return full
    # (v45) Kapag may NAPAKALAKING hair (dreads, png2k14-4: 50K+ idx) na inilipat ng tool sa ibang lugar, basura/mababa ang
    # locality ng BUONG chain sa seg1+base kahit TAMA ang base (ang hair ay wala sa lugar na itinuturo ng record). Kaya sinusukat
    # din ang HEAD lang (unang 6000 idx); ang ibinabalik ay ang mas mataas (superset ng dating gawi - hindi kailanman bababa).
    return max(full, _score(6000))


_MESH_BASE_MIN_SCORE = 0.90


def find_k14_mesh_base(src_raw, hdr_size, seg0, seg1, recs=None, verbose=True):
    """(v38) Hanapin kung saang offset ng seg1 nagsisimula ang HiHead index buffer ng 2K14.
    DATI: ipinapalagay ng script na LAGING nasa seg1+0 (tama sa 2K14 na ang mesh buffer ang unang resource).
    PERO ang ibang 2K14 .iff (hal. na-repack/na-edit ng ibang tool - 'EDITED WITH RED MC') ay iba ang ORDER ng
    resource sa seg1: texture ang nasa simula (hal. 27a62111 @0) at ang mesh buffer (type 5d9b6ce2) ay nasa
    gitna. Dahil dito ay basura ang nababasang index (max 65535) -> maling bilang ng vertex -> 'Hindi makita
    ang position array'. Ang mga offset ng vertex data/stream A ay hindi nagbabago NANG RELATIBO sa index buffer,
    kaya sapat na ang tamang base: ang mesh logic ay binibigyan ng seg1[base:].
    Paraan: (1) 0 muna (walang pagbabago sa mga file na gumagana na); (2) ang mga offset sa resource table ng
    header; (3) coarse scan ng buong seg1. Ang tinatanggap lang ay ang pumasa sa index-locality check.
    Returns base (int)."""
    if recs is None:
        recs = find_hi_chain(seg0)
    cands = [0]
    try:                                                   # resource table: lahat ng entry (texture man o buffer)
        hdr = bytes(src_raw[:hdr_size])
        seen = set()
        for tag in (bytes.fromhex('5d9b6ce2'), K14_TEX_TYPE):
            p = hdr.find(tag)
            while p >= 4:
                ent = hdr[p - 4:p + 16]
                if len(ent) == 20:
                    b = struct.unpack_from('<I', ent, 16)[0]
                    if b not in seen and b % 2 == 0:
                        seen.add(b)
                        cands.append(b)
                p = hdr.find(tag, p + 1)
    except Exception:
        pass
    best = (-1.0, 0)
    for b in cands:
        sc = _index_buffer_score(seg1, b, recs)
        if sc >= _MESH_BASE_MIN_SCORE:
            if verbose and b != 0:
                print(f"  2K14 mesh buffer: nasa seg1+{b:#x} (hindi sa 0 - iba ang order ng resource ng file na ito), "
                      f"index locality {sc:.3f}")
            return b
        best = max(best, (sc, b))
    # (3) coarse scan: hanapin ang lugar sa seg1 kung saan ang mahabang takbo ng u16 ay magkakalapit
    total = recs[-1][0] + recs[-1][1]
    n16 = len(seg1) // 2
    if n16 > total + 8:
        a = np.frombuffer(bytes(seg1[:n16 * 2]), '<u2').astype(np.int64)
        close = (np.abs(np.diff(a)) <= 600).astype(np.int32)
        cs = np.concatenate([[0], np.cumsum(close)])
        win = min(total - 1, 1500)
        frac = (cs[win:] - cs[:-win]) / float(win)           # frac[i] = locality ng window na nagsisimula sa i
        for i in np.argsort(-frac)[:200]:
            if frac[i] < 0.95:
                break
            b = int(i) * 2
            sc = _index_buffer_score(seg1, b, recs)
            if sc >= _MESH_BASE_MIN_SCORE:
                if verbose:
                    print(f"  2K14 mesh buffer: nahanap sa seg1+{b:#x} sa pamamagitan ng scan (wala sa resource table), "
                          f"index locality {sc:.3f}")
                return b
            best = max(best, (sc, b))
    if verbose:
        print(f"  BABALA: hindi makumpirma ang lokasyon ng mesh buffer ng 2K14 (pinakamahusay: seg1+{best[1]:#x}, "
              f"locality {best[0]:.3f}) - ginamit ang seg1+0 (dating gawi).")
    return 0


def _k14_vrange_consistent(seg0, idx, n):
    """(v51) Totoo kung ang index ng BAWAT submesh (ayon sa HiHead table: rec+16 = vstart, rec+20 = vcount) ay nasa loob ng
    [vstart, vstart+vcount) at hindi lumalampas sa n. Kailangan ang >= 8 submesh na may laman at WALANG lumabag. Ang tunay na
    index buffer lang ang pumapasa dito (kahit mababa ang locality dahil ni-reorder ng tool ang vertex); basura ay hindi."""
    try:
        tab = find_hi_table(seg0)
    except SystemExit:
        return False
    checked = 0
    for rec_off, st, cnt in tab:
        if cnt <= 0:
            continue
        vs, vc = _u32(seg0, rec_off + 16), _u32(seg0, rec_off + 20)
        if vc <= 0 or st + cnt > len(idx):
            return False
        sg = idx[st:st + cnt]
        if int(sg.min()) < vs or int(sg.max()) >= vs + vc or vs + vc > n:
            return False
        checked += 1
    return checked >= 8


def _k14_mesh_desc(seg0, seg1, chain_total):
    """(v39) Basahin ang mesh descriptor ng 2K14 sa seg0 (mga pointer ng vertex count, positions, stream A, index buffer).
    Layout (na-verify sa png2k14-1 at MikelBrown): [n, 3, 13, 13, 229, 1, 1, 8, pos_size, pos_ptr, ... A_size(+0x68 mula sa n),
    A_ptr, ... B_size, B_ptr]; pos_ptr ay SELF-RELATIVE (address ng field + (v-1)) sa seg0, ang A_ptr at ang index ptr ay
    ABSOLUTE (v-1) sa seg1. Ang index ptr ay nasa [129, 0, total_idx, ptr] sa unang 4KB ng seg0.
    Returns dict(nv, pos_abs, a_abs, idx_abs, idx_total) o None kung hindi makumpirma."""
    w = np.frombuffer(bytes(seg0[:len(seg0) // 4 * 4]), '<u4')
    cands = []
    for i in np.flatnonzero((w[:-60] > 100) & (w[:-60] < 400000)):
        i = int(i)
        n = int(w[i])
        if i + 46 >= len(w):
            continue
        if w[i + 5] == 1 and w[i + 6] == 1 and w[i + 7] == 8 and int(w[i + 8]) == 8 * n and int(w[i + 26]) == 28 * n \
                and (int(w[i + 9]) & 1) and (int(w[i + 27]) & 1):
            cands.append(i)
    if len(cands) != 1:
        return None
    i = cands[0]
    n = int(w[i])
    pos_abs = i * 4 + 9 * 4 + int(w[i + 9]) - 1
    a_abs = int(w[i + 27]) - 1
    best = None
    for j in range(0, min(len(w) - 4, 0x1000 // 4)):
        tot, ptr = int(w[j + 2]), int(w[j + 3])
        if int(w[j + 1]) == 0 and (ptr & 1) and chain_total <= tot < 500000:
            ia = ptr - 1
            if ia >= 0 and ia + tot * 2 <= len(seg1):
                idx = np.frombuffer(bytes(seg1[ia:ia + chain_total * 2]), '<u2').astype(np.int64)
                # (v45) Dati: locality ng BUONG chain >= 0.9 lang ang tinatanggap. Kapag may NAPAKALAKING hair (dreads: 50K+ idx, hindi
                # magkakalapit ang index) ay bumababa ang locality ng buong chain (0.79 sa png2k14-4) kaya TINANGGIHAN ang TAMANG index
                # buffer -> None -> hindi na-normalize -> "Hindi makita ang position array". Ngayon: ang HEAD (unang ~6000 idx) ang
                # sinusukat nang hiwalay; tinatanggap kung (a) buong chain >= 0.9 (dating kondisyon - walang nagbago sa mga file na
                # tinanggap na dati), O (b) head >= 0.9 at (buong chain >= 0.7 O ang index buffer ay KASUNOD MISMO ng stream A
                # [a_abs + 28n + 12] - ang layout ng tool na nag-edit). Laging kailangan: max index < n.
                loc_all = float((np.abs(np.diff(idx)) <= 600).mean())
                hd = idx[:min(len(idx), 6000)]
                loc_head = float((np.abs(np.diff(hd)) <= 600).mean()) if len(hd) > 1 else 0.0
                exact = (ia == a_abs + 28 * n + 12)
                # (v51) png2k14.iff (Red MC, 36,461 verts): MUTING-IBA ANG ORDER NG VERTEX (ni-reorder ng tool) kaya mababa ang locality
                # (0.87 buong chain / 0.74 head) kahit TAMA ang index buffer - TINANGGIHAN ito dati -> None -> hindi na-normalize ->
                # 65536 'vertex' (basura sa seg1+0) -> "Walang katumbas ang balat (submesh 1, 1399 verts)". Mas matibay na patunay kaysa
                # locality: ang bawat submesh record ay may sariling vstart/vcount (+16/+20) - ang tunay na index buffer ay NASA LOOB ng
                # [vstart, vstart+vcount) ang lahat ng index ng bawat submesh (at max < n). Ang basura/texture ay hindi kailanman pumapasa.
                vr_ok = _k14_vrange_consistent(seg0, idx, n)
                if idx.max() < n and (loc_all >= 0.9 or (loc_head >= 0.9 and (loc_all >= 0.7 or exact)) or vr_ok):
                    best = (tot, ia)
                    break
    if best is None or pos_abs < 0 or pos_abs + n * 8 > len(seg0) or a_abs < 0 or a_abs + n * 28 > len(seg1):
        return None
    return {'nv': n, 'pos_abs': pos_abs, 'a_abs': a_abs, 'idx_abs': best[1], 'idx_total': best[0]}


_COLLAPSED_PTP = 4.0      # (v47) int16 units (+-32767): ang submesh na ang lahat ng vertex ay nasa loob ng ganitong laki = collapsed/invisible


def merge_k14_trailing_hair(s0, s1, n_target, verbose=True):
    """(v41) Ang 2K14 ay maaaring may HIGIT NA submesh kaysa sa target (hal. png2k14-1.iff: 14 vs 13) dahil HATI-HATI ang hair sa
    ilang submesh (hal. 12 = pangunahing hair cap/braids, 13 = dagdag na piraso). Dati, ang HULING submesh lang ang itinuturing na
    hair (654 verts / 384 tris na maliit na piraso) kaya ang pangunahing hair ay hindi nalilipat -> KALBO. Ngayon: ang lahat ng
    submesh mula sa slot ng hair ng target (n_target-1) hanggang sa dulo ng 2K14 ay pinagsasama sa ISANG hair record (stitch ng
    degenerate, panatilihin ang winding) sa isang NORMALIZED na view (seg0 copy, idx buffer + 12 + stream A), gaya ng v39.
    Kailangang magkakasunod ang vertex range ng mga pinagsasama. Returns (s0v, s1v, info) o None (walang kailangang pagsamahin)."""
    try:
        tab = find_hi_table(s0)
    except SystemExit:
        return None
    nS = len(tab)
    if n_target < 9 or nS <= n_target:
        return None
    first = n_target - 1
    grp = list(range(first, nS))
    vr = [(_u32(s0, tab[k][0] + 16), _u32(s0, tab[k][0] + 20)) for k in grp]
    idxall = np.frombuffer(bytes(s1), '<u2')
    # ang vstart/vcount sa record ay hindi ginagamit ng ibang logic ng source - kinukuha mula sa tunay na index
    segs = [idxall[tab[k][1]:tab[k][1] + tab[k][2]].astype(np.int64) for k in grp]
    ids = [np.unique(sg) for sg in segs]
    # (v47) 2k14-6.iff: ang huling submesh (13) ay ang LUMANG hair na COLLAPSED ng nag-edit - ang lahat ng vertex nito ay nasa IISANG
    # punto (ptp = 0), kaya zero-area ang lahat ng triangle (invisible). Ang BAGONG hair (28,562 verts / 205K idx) ay nasa submesh 12 at
    # ang vertex range ng 13 ay NASA IBABA (3815-6118) ng 12 (6119+), kaya (a) pumapalya ang 'magkakasunod' na check sa ibaba, at (b) ang
    # collapsed na 13 ang napipiling 'hair' (huling submesh) -> 'hindi buhok / skip' -> hindi makuha ang hair mesh. Ngayon: ang mga COLLAPSED
    # na submesh (maliban sa unang slot ng hair) ay tinatanggal sa grupo at ginagawang 0 ang record nila (gaya ng mga pinagsama).
    grp_all = list(grp)
    try:
        nv_all = max(int(x.max()) for x in ids if len(x)) + 1
        _po = find_pos_array(s0, nv_all)
        _P = read_pos(s0, _po, nv_all)[:, :3]
        keep = [0] + [i for i in range(1, len(grp))
                      if len(ids[i]) and float(np.ptp(_P[ids[i]], axis=0).max()) > _COLLAPSED_PTP]
        if len(keep) < len(grp) and len(ids[0]) and float(np.ptp(_P[ids[0]], axis=0).max()) > _COLLAPSED_PTP:
            if verbose:
                print(f"  2K14 hair (v47): ang submesh {[grp[i] for i in range(len(grp)) if i not in keep]} ay COLLAPSED "
                      f"(lahat ng vertex ay nasa iisang punto = invisible na lumang hair) - hindi na isasama; "
                      f"ang tunay na hair ay ang submesh {[grp[i] for i in keep]}.")
            grp = [grp[i] for i in keep]
            segs = [segs[i] for i in keep]
            ids = [ids[i] for i in keep]
            vr = [vr[i] for i in keep]
    except (Exception, SystemExit):
        grp, grp_all = list(grp_all), list(grp_all)
    for a, b in zip(ids[:-1], ids[1:]):
        if int(a.max()) + 1 != int(b.min()):
            if verbose:
                print(f"  BABALA (v41): ang mga hair submesh ng 2K14 ({grp}) ay hindi magkakasunod ang vertex range - hindi pinagsama.")
            return None
    sa = find_stream_a_geo(s0, s1, verbose=False)
    if sa is None:
        if verbose:
            print("  BABALA (v41): hindi mahanap ang stream A ng 2K14 - hindi pinagsama ang mga hair submesh.")
        return None
    nv = max(int(x.max()) for x in ids) + 1
    if sa + 12 + 28 * nv > len(s1):
        return None
    start_first = tab[first][1]
    merged = list(int(v) for v in segs[0])
    for sg in segs[1:]:
        sg = [int(v) for v in sg]
        merged.append(merged[-1])
        merged.append(sg[0])
        if len(merged) % 2 == 1:
            merged.append(sg[0])
        merged.extend(sg)
    canon = idxall[:start_first].astype(np.int64).tolist() + merged
    idx_bytes = np.asarray(canon, '<u2').tobytes()
    a_bytes = bytes(s1[sa + 12:sa + 12 + 28 * nv])
    s1v = bytearray(idx_bytes + b'\x00' * 12 + a_bytes)
    s0v = bytearray(s0)
    ro = tab[first][0]
    n_tris = len(strip_to_tris(np.asarray(merged, np.int64)))
    struct.pack_into('<I', s0v, ro + 4, len(merged))
    struct.pack_into('<I', s0v, ro + 8, len(merged) - 2)
    if _u32(s0v, ro + 20) == vr[0][1]:
        struct.pack_into('<I', s0v, ro + 20, sum(v[1] for v in vr))
    if _u32(s0v, ro + 52) == (len(strip_to_tris(segs[0])) << 16):
        struct.pack_into('<I', s0v, ro + 52, n_tris << 16)
    for k in grp_all[1:]:                                     # (v47) pati ang mga COLLAPSED na tinanggal sa grupo
        for q in (0, 4, 8):                                   # start/count/count-2 = 0 -> hindi na bahagi ng chain
            struct.pack_into('<I', s0v, tab[k][0] + q, 0)
    if verbose:
        print(f"  2K14 hair MERGE (v41): ang submesh {grp} ng 2K14 (higit sa {n_target} ng target) ay pinagsama sa ISANG hair record: "
              f"{sum(len(i) for i in ids)} verts, {n_tris} tris, {len(merged)} idx.")
    return s0v, s1v, {'grp': grp, 'nv': nv, 'tris': n_tris}


def _list_to_strip(tris):
    """(v39) triangle LIST -> triangle STRIP na may degenerate stitch. Pinapanatili ang winding: ang strip_to_tris() ay
    nagpapalit ng (x,y,z) -> (y,x,z) sa mga ODD na posisyon, kaya ang bawat tunay na triangle ay inilalagay sa EVEN na posisyon."""
    out = []
    for a, b, c in tris:
        if out:
            out.append(out[-1])
            out.append(a)
            if len(out) % 2 == 1:
                out.append(a)
        out += [a, b, c]
    return out


def normalize_k14_mesh(src_raw, hdr_size, seg0, seg1, mesh_base=0, verbose=True):
    """(v39) MikelBrown-type 2K14: ang hair ay HINDI nasa chain ng submesh (strip, count-2) at hindi nasa dating lugar:
      - ang hair record ay TRIANGLE LIST (prim 4, count/3 = tris), hal. 51,756 idx / 17,252 tris / 20,432 verts
        -> hindi pumapasa sa find_hi_chain() kaya 12 submesh lang ang nakikita at napagkakamalang KALBO ang 2K14;
      - inilipat ng tool na nag-edit ang buong vertex data: ang BAGONG position array (head + lumang hair + bagong hair) ay nasa
        ibang lugar ng seg0 (ang lumang array sa 0xff00 ay head+lumang hair lang), ang bagong stream A at index buffer
        ay nasa dulo ng seg1 resource (ang index ptr ay nasa descriptor), kaya basura ang nababasa ng script para sa hair.
    Ang solusyon: gumawa ng NORMALIZED na view (s0v, s1v) sa mismong layout na inaasahan ng buong script (index buffer sa 0,
    stream A kasunod, position array sa unang lugar), at ang list ay ginagawang strip. Returns (s0v, s1v, info) o None kapag
    legacy ang layout (walang binabago - ang mga file na gumagana na ay dumadaan sa lumang landas)."""
    try:
        tab = find_hi_table(seg0)
    except SystemExit:
        return None
    recs = [(t[1], t[2]) for t in tab]
    H = recs[-1][0] + recs[-1][1]
    stride = tab[1][0] - tab[0][0]
    w = np.frombuffer(bytes(seg0[:len(seg0) // 4 * 4]), '<u4')
    o_next = tab[-1][0] + stride
    list_hair = None
    if o_next // 4 + 6 < len(w):
        k = o_next // 4
        prim, st, cnt, tri = int(w[k - 1]), int(w[k]), int(w[k + 1]), int(w[k + 2])
        if prim == 4 and cnt >= 3 and cnt % 3 == 0 and tri == cnt // 3 and st >= H:
            list_hair = (k, st, cnt)
    d = _k14_mesh_desc(seg0, seg1, H)
    if d is None:
        if list_hair is not None and verbose:
            print("  BABALA (v39): may triangle-list hair record ang 2K14 pero hindi mabasa ang mesh descriptor - hindi na-normalize.")
        return None
    s_n0 = max(int(np.frombuffer(bytes(seg1[mesh_base + a * 2:mesh_base + (a + c) * 2]), '<u2').max()) for a, c in recs) + 1
    try:
        pos_legacy = find_pos_array(seg0, s_n0)
    except SystemExit:
        pos_legacy = None
    relocated = (d['idx_abs'] != mesh_base) or (pos_legacy is None) or (d['pos_abs'] != pos_legacy) or (d['nv'] != s_n0 and list_hair is None)
    if list_hair is None and not relocated:
        return None                                              # legacy: walang gagalawin
    nv = d['nv']
    allidx = np.frombuffer(bytes(seg1[d['idx_abs']:d['idx_abs'] + d['idx_total'] * 2]), '<u2').astype(np.int64)
    canon = allidx[:H].tolist()
    new_cnt = None
    hair_info = ''
    if list_hair is not None:
        k, st, cnt = list_hair
        t = allidx[st:st + cnt].reshape(-1, 3)
        ok = (t < nv).all(1) & (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
        t2 = t[ok]
        strip = _list_to_strip([tuple(int(x) for x in r) for r in t2])
        new_cnt = len(strip)
        canon += strip
        hair_info = f"hair: triangle LIST {cnt // 3} tris ({int((~ok).sum())} sira/degenerate ang itinapon) -> strip {new_cnt} idx"
    elif d['idx_total'] > H:
        canon = allidx.tolist()
    idx_bytes = np.asarray(canon, '<u2').tobytes()
    L = len(idx_bytes)
    a_bytes = bytes(seg1[d['a_abs']:d['a_abs'] + nv * 28])
    s1v = bytearray(idx_bytes + b'\x00' * 12 + a_bytes)          # T(stream A) = L + 12 -> hula ng find_stream_a() ay tumpak
    s0v = bytearray(seg0)
    pos_bytes = bytes(seg0[d['pos_abs']:d['pos_abs'] + nv * 8])
    L0 = pos_legacy if pos_legacy is not None else d['pos_abs']
    if L0 + nv * 8 > len(s0v):
        s0v.extend(b'\x00' * (L0 + nv * 8 - len(s0v)))
    s0v[L0:L0 + nv * 8] = pos_bytes
    if list_hair is not None:
        k = list_hair[0]
        struct.pack_into('<I', s0v, (k - 1) * 4, 5)              # prim: strip
        struct.pack_into('<I', s0v, k * 4, H)                    # start = dulo ng head chain (tuloy-tuloy ang chain)
        struct.pack_into('<I', s0v, (k + 1) * 4, new_cnt)
        struct.pack_into('<I', s0v, (k + 2) * 4, new_cnt - 2)
    if verbose:
        print(f"  2K14 mesh NORMALIZED (v39): {nv} vertices (head {s_n0 if s_n0 <= nv else '?'} + hair), index buffer @seg1+{d['idx_abs']:#x}, "
              f"stream A @seg1+{d['a_abs']:#x}, positions @seg0+{d['pos_abs']:#x} (dating hula: {('0x%x' % pos_legacy) if pos_legacy is not None else '?'})"
              + (f"; {hair_info}" if hair_info else ''))
    return s0v, s1v, {'nv': nv, 'hair': hair_info}


def find_pos_array(seg0, nverts):
    """Simula ng SNORM16x4 position array (w == 0x7fff sa karamihan)."""
    n = len(seg0) // 8
    a = np.frombuffer(bytes(seg0[:n * 8]), '<i2').reshape(n, 4)
    ok = (a[:, 3] == 32767) & (np.abs(a[:, :3]) < 20000).all(1)
    i = 0
    while i < n:
        if ok[i]:
            j = i
            while j < n and ok[j]:
                j += 1
            if j - i >= 60 and i + nverts <= n and (a[i:i + nverts, 3] == 32767).mean() > 0.5:
                return i * 8
            i = j
        else:
            i += 1
    raise SystemExit("Hindi makita ang position array. Gamitin ang --src-pos / --dst-pos.")


def read_pos(seg0, off, n):
    return np.frombuffer(bytes(seg0[off:off + n * 8]), '<i2').reshape(n, 4).astype(np.float64)


def anchor_weights(seg1, rec, pos_old, hops, low_frac):
    """Seam-blend para sa balat: ang outer-boundary vertices sa ibabang bahagi (leeg) ay anchor
    (weight 0) at tumataas ang weight papasok sa loob ng `hops`."""
    tris = strip_to_tris(submesh_indices(seg1, rec))
    edges, adj = collections.Counter(), collections.defaultdict(set)
    for x, y, z in tris:
        for u, v in ((x, y), (y, z), (z, x)):
            edges[tuple(sorted((u, v)))] += 1
            adj[u].add(v)
            adj[v].add(u)
    bed = [e for e, n in edges.items() if n == 1]
    if not bed or hops <= 0:
        return {}
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for u, v in bed:
        parent[find(u)] = find(v)
    loops = collections.defaultdict(set)
    for u, v in bed:
        loops[find(u)].update((u, v))
    outer = max(loops.values(), key=len)
    ids = np.array(sorted(adj))
    ymin, ymax = pos_old[ids, 1].min(), pos_old[ids, 1].max()
    y_lim = ymin + low_frac * (ymax - ymin)
    anchors = [v for v in outer if pos_old[v, 1] <= y_lim]
    if not anchors:
        return {}
    dist = {v: 0 for v in anchors}
    q = collections.deque(anchors)
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    weights = {}
    for v, d in dist.items():
        t = min(1.0, d / float(hops))
        weights[v] = t * t * (3 - 2 * t)
    return weights



# ============================================================================
# Topology matching ng mga submesh  (HINDI na batay sa layo ng hugis ng mukha)
# ============================================================================
def sub_struct(seg1, rec):
    """ids (sorted), triangles, at edge set sa LOKAL na index (i-th na pinakamaliit na vertex-id).
    Kaya matutugma ang submesh kahit magkaiba ang global vertex-id ng dalawang file."""
    idx = submesh_indices(seg1, rec)
    ids = np.unique(idx).astype(np.int64)
    tris = strip_to_tris(idx)
    loc = {int(v): i for i, v in enumerate(ids)}
    edges = set()
    for x, y, z in tris:
        for u, v in ((x, y), (y, z), (z, x)):
            a, b = loc[u], loc[v]
            edges.add((a, b) if a < b else (b, a))
    return {'ids': ids, 'tris': tris, 'edges': edges}


def edge_jaccard(e1, e2):
    if not e1 and not e2:
        return 1.0
    return len(e1 & e2) / float(len(e1 | e2))


# ============================================================================
# Hair reshape: i-fit ang hair submesh ng target sa surface ng hair ng 2K14
# ============================================================================
def hair_sample_surface(P, tris, n):
    """Random na puntos sa surface ng source hair (area-weighted) + ang mga vertex mismo."""
    T = np.asarray(tris)
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    cr = np.cross(b - a, c - a)
    area = np.linalg.norm(cr, axis=1) / 2
    ok = area > 1e-12
    T, a, b, c, area = T[ok], a[ok], b[ok], c[ok], area[ok]
    rng = np.random.default_rng(0)
    i = rng.choice(len(T), size=n, p=area / area.sum())
    r1, r2 = rng.random(n), rng.random(n)
    sq = np.sqrt(r1)
    pts = (1 - sq)[:, None] * a[i] + (sq * (1 - r2))[:, None] * b[i] + (sq * r2)[:, None] * c[i]
    return np.vstack([pts, P[np.unique(T)]])


def hair_nearest(points, cloud, chunk=64):
    idx = np.empty(len(points), int)
    dist = np.empty(len(points))
    c2 = (cloud ** 2).sum(1)
    for i in range(0, len(points), chunk):
        p = points[i:i + chunk]
        d2 = (p ** 2).sum(1)[:, None] - 2 * p @ cloud.T + c2[None, :]
        j = d2.argmin(1)
        idx[i:i + chunk] = j
        dist[i:i + chunk] = np.sqrt(np.maximum(d2[np.arange(len(p)), j], 0))
    return idx, dist


def hair_fit(V0, tris, cloud, iters, smooth_start, smooth_end=2, step=0.6, lam=0.6, back=None, back_w=0.7):
    """DALAWANG-DIREKSYON na smoothed closest-point deformation.
    forward : bawat vertex ng target hair ay hinihila sa pinakamalapit na puntos ng 2K14 hair.
    backward: bawat puntos ng 2K14 hair ay 'bumoboto' sa pinakamalapit na target vertex; ang vertex ay
              hinihila sa gitna ng mga bumoto sa kanya -> natatakpan din ang mga bahagi ng 2K14 hair na
              hindi naaabot ng forward lang (mahabang buhok, tufts) at pantay ang pagkakalat ng vertices.
    Ang displacement ay pinapakinis sa mesh graph para hindi masira ang hugis/UV."""
    n = len(V0)
    nb = [set() for _ in range(n)]
    for a, b, c in tris:
        nb[a] |= {b, c}
        nb[b] |= {a, c}
        nb[c] |= {a, b}
    maxd = max(1, max(len(x) for x in nb))
    nidx = np.zeros((n, maxd), int)
    nmsk = np.zeros((n, maxd), bool)
    for i, x in enumerate(nb):
        l = sorted(x)
        nidx[i, :len(l)] = l
        nmsk[i, :len(l)] = True
    cnt = nmsk.sum(1)
    has = cnt > 0
    V = V0.copy()
    for it in range(iters):
        j, _ = hair_nearest(V, cloud)
        d = cloud[j] - V
        if back is not None and back_w > 0:
            tj, _ = hair_nearest(back, V)
            bc = np.bincount(tj, minlength=n).astype(np.float64)
            acc = np.stack([np.bincount(tj, weights=back[:, a] - V[tj, a], minlength=n) for a in range(3)], 1)
            db = acc / np.maximum(bc, 1)[:, None]
            d = np.where((bc > 0)[:, None], (d + back_w * db) / (1.0 + back_w), d)
        sm = int(round(smooth_start + (smooth_end - smooth_start) * it / max(1, iters - 1)))
        for _ in range(sm):
            mean = (d[nidx] * nmsk[..., None]).sum(1) / np.maximum(cnt, 1)[:, None]
            d = np.where(has[:, None], (1 - lam) * d + lam * mean, d)
        V = V + step * d
    return V


def tri_areas(P, T):
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    return np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2


def reshape_hair(hk, sk, s_st, d_st, PS, PD, t, args, skin_ids_d=None):
    """I-reshape ang hair submesh `hk` ng target para sumunod sa hair submesh `sk` ng 2K14.
    (v4-style: payak na smoothed closest-point/ICP na pag-fit, per-vertex - walang strand-rigid
    na paghahati at walang push-out-of-skin na margin. Ibinalik ito dahil mas maganda ang resulta
    nito kaysa sa strand-rigid na paraan ng v6 para sa maraming hairstyle.)
    v9: talagang na-restore ang 'collapse' (itago sa loob ng balat/anit) kapag walang/halos-walang
    buhok ang 2K14 - dati'y naka-print lang ito pero HINDI talaga ginagalaw ang hair ng target
    (kaya hindi nawawala ang hair sa output). Ginaan din ang size/location guard dahil masyado
    itong madaling nagkakamali sa mga totoong buhok na malayo lang ang laki/hugis (hal. maiksi
    kumpara sa mataas/malaki), kaya sa dating bersyon naiiwan itong hindi na-fit.
    Returns 'fit' | 'collapse' | None."""
    tD = np.array(d_st[hk]['tris'])
    tS = np.array(s_st[sk]['tris']) if len(s_st[sk]['tris']) else np.zeros((0, 3), int)
    idsD = d_st[hk]['ids']
    idsD = idsD[idsD < len(PD)]
    idsS = s_st[sk]['ids']
    S3 = (PS[:, :3] + t) / SNORM
    D3 = PD[:, :3] / SNORM
    if len(tD) < 20:
        print(f"  hair: masyadong maliit ang hair mesh ng target ({len(tD)} tris) - skip")
        return None
    V0 = D3[idsD]

    def _collapse(reason):
        """Kung hindi dapat i-fit (walang buhok ang 2K14, o hindi sigurado kung tugma), itago ang
        hair submesh ng target sa loob ng balat/anit: idikit ang bawat vertex nito sa pinakamalapit
        na punto sa BALAT (skin) ng target mismo, kaya nawawala ang dating hugis ng buhok sa output."""
        if skin_ids_d is None or len(skin_ids_d) < 20:
            print(f"  hair: {reason} pero walang balat-reference para itago - iniwan ang hair ng target "
                  f"(gamitin ang --hair off kung sinasadya mo talagang panatilihin ito).")
            return None
        skin_cloud = D3[np.asarray(skin_ids_d)]
        j, _ = hair_nearest(V0, skin_cloud)
        PD[idsD, :3] = skin_cloud[j] * SNORM
        print(f"  hair: {reason} - itinago ang hair ng target sa loob ng balat/anit ({len(idsD)} verts).")
        return 'collapse'

    if len(tS) < 20:            # walang buhok sa 2K14 (kalbo / napaka-ikli)
        return _collapse(f"halos walang buhok ang 2K14 ({len(tS)} tris)")
    if args.hair != 'force':          # guard: magkatulad ba ang lokasyon/laki ng dalawang hair mesh?
        cS, cD = S3[idsS].mean(0), V0.mean(0)
        eS = S3[idsS].max(0) - S3[idsS].min(0)
        eD = V0.max(0) - V0.min(0)
        ratio = eD / np.maximum(eS, 1e-6)
        # v9: pinalaki ang tolerance (dati 0.10 / 0.3-3.5) - maiksi vs. mataas/malaking hairstyle
        # ay malayo talaga sa isa't isa kahit totoong buhok pareho, hindi ito dapat ituring na
        # "ibang submesh". Kung sobra-sobra lang talaga (hal. mali ang --hair-sub) ito babalaan.
        if np.linalg.norm(cS - cD) > 0.22 or ratio.min() < 0.15 or ratio.max() > 6.0:
            print(f"  hair: hindi magkatulad ang lokasyon/laki ng hair mesh (layo ng center {np.linalg.norm(cS - cD):.3f}); "
                  f"mukhang hindi buhok ang submesh {hk}. Skip. (Gamitin ang --hair force o --hair-sub.)")
            return None
    loc = -np.ones(len(PD), int)
    loc[idsD] = np.arange(len(idsD))
    tDl = loc[tD]
    tDl = tDl[(tDl >= 0).all(1)]
    cloud = hair_sample_surface(S3, tS, args.hair_samples)
    _, d_before = hair_nearest(V0, cloud)
    V = hair_fit(V0, tDl, cloud, args.hair_iters, args.hair_stiffness)
    _, d_after = hair_nearest(V, cloud)
    _, cov_b = hair_nearest(cloud[::10], V0)
    _, cov_a = hair_nearest(cloud[::10], V)
    ar = tri_areas(V, tDl) / np.maximum(tri_areas(V0, tDl), 1e-12)
    PD[idsD, :3] = V * SNORM
    print(f"  hair: submesh {hk} ({len(idsD)} verts, {len(tD)} tris) na-reshape sa 2K14 hair "
          f"({len(idsS)} verts, {len(tS)} tris)")
    print(f"        layo ng hair vertices sa 2K14 hair surface: {d_before.mean():.4f} -> {d_after.mean():.4f} "
          f"(max {d_before.max():.3f} -> {d_after.max():.3f})")
    print(f"        saklaw ng 2K14 hair (layo sa pinakamalapit na target vertex): {cov_b.mean():.4f} -> {cov_a.mean():.4f}")
    bad = 100.0 * (ar < 0.1).mean()
    print(f"        triangles na halos naglaho (<10% ng area): {bad:.1f}%")
    if bad > 5:
        print("        BABALA: maraming triangle ang naipit. Subukan ang mas mataas na --hair-stiffness.")
    return 'fit'



# ============================================================================
# v24: HAIR REMODEL (in-place) - papalitan ang mismong hair mesh ng target ng hair mesh ng 2K14
# ============================================================================
def find_hi_table(seg0):
    """Kapareho ng find_hi_chain() pero ibinabalik ang [(rec_offset, idx_start, idx_count)] - kailangan ang
    offset ng record para mabasa/mabago ang vstart(+16)/vcount(+20)/tri-count(+52 sa 2K20)."""
    w = np.frombuffer(bytes(seg0[:len(seg0) // 4 * 4]), '<u4')
    m = (w[1:-1] >= 3) & (w[1:-1] < _MAX_SUBMESH_IDX) & (w[2:] == w[1:-1] - 2) & (w[:-2] < _MAX_SUBMESH_IDX)
    cand = {int(i) * 4: (int(w[i]), int(w[i + 1])) for i in np.flatnonzero(m)}
    best = None
    for off in sorted(cand):
        if cand[off][0] != 0:
            continue
        for stride in range(0x20, 0x84, 4):
            chain, o = [(off,) + cand[off]], off
            while (o + stride) in cand and cand[o + stride][0] == chain[-1][1] + chain[-1][2]:
                o += stride
                chain.append((o,) + cand[o])
            if len(chain) >= 8 and (best is None or len(chain) > len(best)):
                best = chain
    if best is None:
        raise SystemExit("Hindi makita ang HiHead submesh table.")
    return best


def find_stream_a(seg1, idx_end_words, nv):
    """Hanapin ang simula (byte offset sa seg1) ng 28-byte/vertex 'stream A' (UV u16x2, bone idx, weights,
    normal, tangent). Nasa likod ito ng index buffer (may 0-6+ bytes na pad depende sa file). Ang tamang
    simula ay ang pinakamaagang offset kung saan LAHAT ng normal (cols 6-8) at tangent (cols 10-12) ay unit
    length (~32767). Returns offset o None."""
    n = min(nv, 1500)
    base = idx_end_words * 2
    for o in range(base, base + 96, 2):
        if o + nv * 28 > len(seg1):
            break
        A = np.frombuffer(bytes(seg1[o:o + n * 28]), '<i2').reshape(n, 14).astype(np.float64)
        nn = np.linalg.norm(A[:, 6:9], axis=1)
        tn = np.linalg.norm(A[:, 10:13], axis=1)
        if ((abs(nn - 32768) < 600).mean() + (abs(tn - 32768) < 600).mean()) / 2 >= 0.9:
            return o
    return None



def _vertex_normals(P, tris, n):
    N = np.zeros((n, 3))
    T = np.asarray(tris, dtype=np.int64)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for k in range(3):
        np.add.at(N, T[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def find_stream_a_geo(seg0, seg1, verbose=True):
    """v28 FIX: TAMANG simula ng stream A. Ang find_stream_a() (unit-length na normal) ay pare-pareho ang resulta sa
    bawat 28 bytes, kaya sa ilang IFF (hal. NOTFIXED) ay ISANG RECORD ang mali -> ang UV/normal/tangent/bones ng bawat
    vertex ay napupunta sa KATABING vertex (mali ang alpha/texture ng buhok sa game). Ang solusyon: subukan ang
    pagkakalipat na m = -6..+8 record at piliin ang kung saan pinakatugma ang naka-store na NORMAL sa NORMAL na kinuwenta
    mula sa mismong geometry (posisyon + triangles) ng mukha. Returns 'row start' (T - 12) tulad ng find_stream_a."""
    tab = find_hi_table(seg0)
    ie = max(s + c for _, s, c in tab)
    st = [sub_struct(seg1, (t[1], t[2])) for t in tab]
    nv = max(int(x['ids'].max()) for x in st) + 1
    sa0 = find_stream_a(seg1, ie, nv)
    if sa0 is None:
        return None
    try:
        P = read_pos(seg0, find_pos_array(seg0, nv), nv)[:, :3].astype(np.float64)
        body = [k for k in range(len(st) - 1) if len(st[k]['tris']) > 0]
        k_face = max(body, key=lambda k: len(st[k]['ids']))
        ids = np.unique(st[k_face]['ids'])
        Ng = _vertex_normals(P, st[k_face]['tris'], nv)
        res = []
        for m in range(-6, 9):
            T = sa0 + 12 + 28 * m
            if T < ie * 2 or T + 28 * nv > len(seg1):
                continue
            R = np.frombuffer(bytes(seg1[T:T + 28 * nv]), '<i2').reshape(nv, 14).astype(np.float64)
            Ns = R[:, 0:3] / np.maximum(np.linalg.norm(R[:, 0:3], axis=1, keepdims=True), 1e-9)
            res.append((float((Ns[ids] * Ng[ids]).sum(1).mean()), m))
        res.sort(reverse=True)
        if not res or res[0][0] < 0.6 or (len(res) > 1 and res[0][0] - res[1][0] < 0.05):
            if verbose:
                print("  BABALA: hindi tiyak ang geometric na pag-align ng stream A - gagamitin ang karaniwang hula.")
            return sa0
        m = res[0][1]
        if m != 0 and verbose:
            print(f"  stream A: inayos ang pag-align ng {m:+d} record (28 bytes) - tugma ang normal sa geometry ({res[0][0]:.3f})")
        return sa0 + 28 * m
    except Exception as e:
        if verbose:
            print(f"  BABALA: find_stream_a_geo: {type(e).__name__}: {e} - karaniwang hula ang gagamitin.")
        return sa0



def recompute_face_normals(d1, da_true, out_pos, d_st, skin_k, d_n):
    """v29: ang mga vertex NORMAL ng mukha (submesh `skin_k`) ay para sa LUMANG hugis ng target. Kapag napalitan ang
    hugis (bibig/labi/ilong ng 2K14), mali ang liwanag: ang labi ay nagmumukhang puffy/patag at may maitim na guhit.
    Kinukuwenta ulit ang normal mula sa BAGONG geometry (area-weighted, naka-weld ang magkakaparehong posisyon kaya
    walang tahi sa UV seam). Sinukat sa orihinal na target: ang pamamaraang ito ay tumutugma sa naka-store na normal
    ng mukha (median ~3 deg, p90 ~10 deg), kaya ito mismo ang convention ng 2K20. Ang tangent ay iniiwan pero
    ina-orthogonalize sa bagong normal. Returns (bilang ng vertex, median na pagbabago ng anggulo) o None."""
    ids = np.unique(d_st[skin_k]['ids'])
    ids = ids[ids < d_n]
    T = np.asarray(d_st[skin_k]['tris'], dtype=np.int64)
    if len(T) == 0 or len(ids) == 0:
        return None
    P = out_pos[:, :3].astype(np.float64)
    key = np.round(P[ids]).astype(np.int64)
    uk, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    pos_of = np.full(d_n, -1, dtype=np.int64)
    pos_of[ids] = inv
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    acc = np.zeros((len(uk), 3))
    for q in range(3):
        np.add.at(acc, pos_of[T[:, q]], fn)
    ln = np.linalg.norm(acc, axis=1, keepdims=True)
    acc = acc / np.maximum(ln, 1e-9)
    Nn = acc[inv]
    good = (ln[inv, 0] > 1e-6)
    rec = np.frombuffer(bytes(d1[da_true:da_true + 28 * d_n]), '<i2').reshape(d_n, 14).copy()
    oldN = rec[ids, 0:3].astype(np.float64)
    oldN /= np.maximum(np.linalg.norm(oldN, axis=1, keepdims=True), 1e-9)
    cosang = np.clip((oldN * Nn).sum(1), -1, 1)
    tg = rec[ids, 4:7].astype(np.float64)
    tg = tg - (tg * Nn).sum(1, keepdims=True) * Nn                       # Gram-Schmidt
    tl = np.linalg.norm(tg, axis=1, keepdims=True)
    tg = np.where(tl > 1e-6, tg / np.maximum(tl, 1e-9), rec[ids, 4:7] / 32767.0)
    sel = ids[good]
    rec[sel, 0:3] = np.clip(np.round(Nn[good] * 32767.0), -32767, 32767).astype('<i2')
    rec[sel, 4:7] = np.clip(np.round(tg[good] * 32767.0), -32767, 32767).astype('<i2')
    d1[da_true:da_true + 28 * d_n] = rec.tobytes()
    return int(good.sum()), float(np.median(np.degrees(np.arccos(cosang[good]))))



def find_tri_descriptor_table(d0, tri_counts, first_rec_off, d_pos):
    """v29: hanapin ang TUNAY na lokasyon ng tri-count ng bawat submesh sa descriptor list ng seg0: magkakasunod na
    u32 na may pare-parehong stride, na ang halaga ay ang tri count ng submesh 0,1,2,... Mas ligtas ito kaysa sa paghahanap
    ng halaga (maraming submesh ang may parehong bilang, hal. 60/36). Returns (base, stride) o None."""
    lo_w = max(0, first_rec_off - 0x1000) // 4 * 4
    w = np.frombuffer(bytes(d0[lo_w:d_pos // 4 * 4]), '<u4') & 0xFFFF      # ang tri count ay nasa LOW 16 bits (may flags sa itaas)
    K = len(tri_counts)
    if K < 3 or len(w) == 0:
        return None
    for stride in range(0x10, 0x100, 4):
        sw = stride // 4
        for i in np.flatnonzero(w == tri_counts[0]):
            i = int(i)
            if i + sw * (K - 1) >= len(w):
                continue
            if all(int(w[i + sw * k]) == int(tri_counts[k]) for k in range(K)):
                return (lo_w + i * 4, stride)
    return None


def _u32(buf, o):
    return struct.unpack_from('<I', buf, o)[0]


def _pad_strip(idx, total, last_slot):
    """Punan ng degenerate ang index strip hanggang `total`: [.., b, c, c, X, X, ...]. Ang X ay ang HULING vertex
    slot ng submesh, para ang pinakamataas na index (kaya ang vertex count na hinuhulaan ng script sa susunod na
    pagbasa) ay HINDI magbago. Lahat ng padding triangle ay degenerate (walang iginuguhit)."""
    idx = np.asarray(idx, dtype=np.int64)
    n = total - len(idx)
    if n <= 0:
        return idx
    pad = np.full(n, int(last_slot), dtype=np.int64)
    pad[0] = idx[-1]
    return np.concatenate([idx, pad])



def compact_hair_strip(s_idx, P_int, min_area=25.0, drop=None):
    """v26: Tanggalin ang zero-area (collapsed/nakatagong) na triangles at ang mga vertex na hindi na nagagamit.
    s_idx: raw triangle-strip (absolute vertex id, may degenerate/stitch), P_int: int posisyon (Nx3) ng 2K14.
    Ang natitirang totoong triangles ay ibinabalik bilang bagong strip (pareho ang winding/orientation - iniingatan
    ang parity ng strip at may degenerate-stitch sa pagitan ng mga run). Returns dict o None kung walang matitipid.
    (area sa int16 units^2; ang collapsed ay 0..~1.5, ang totoo ay libo-libo pataas.)"""
    idx = np.asarray(s_idx, dtype=np.int64)
    n = len(idx) - 2
    if n <= 0:
        return None
    a, b, c = idx[:-2], idx[1:-1], idx[2:]
    real_idx = (a != b) & (b != c) & (a != c)
    A, B, C = P_int[a], P_int[b], P_int[c]
    area = np.linalg.norm(np.cross(B - A, C - A), axis=1) / 2.0
    keep = real_idx & (area > min_area)
    if drop is not None:                         # v27: sapilitang tanggalin (pang-fit sa budget)
        keep = keep & ~np.asarray(drop, dtype=bool)
    n_total, n_real = int(real_idx.sum()), int(keep.sum())
    if n_real == 0 or n_real == n_total:
        return None
    rows = np.unique(idx[:-2][keep].tolist() + idx[1:-1][keep].tolist() + idx[2:][keep].tolist())
    remap = {int(v): i for i, v in enumerate(rows)}
    out = []
    i = 0
    while i < n:
        if not keep[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and keep[j + 1]:
            j += 1
        seg = [remap[int(v)] for v in idx[i:j + 3]]         # run ng magkakasunod na totoong triangles
        if out:
            out.append(out[-1])                              # stitch: [.., z] + [z, a] + [a, b, c ..]
            out.append(seg[0])
        else:
            pass
        if len(out) % 2 != i % 2:                            # ingatan ang winding: parehong parity ng orihinal
            out.append(seg[0])
        out.extend(seg)
        i = j + 1
    strip_local = np.array(out, dtype=np.int64)
    # --- self-check: pareho ba ang (oriented) triangles ng bagong strip at ng mga kept?
    want = sorted((int(idx[k]), int(idx[k + 1]), int(idx[k + 2])) if k % 2 == 0 else
                  (int(idx[k + 1]), int(idx[k]), int(idx[k + 2])) for k in np.flatnonzero(keep))
    want_local = sorted(tuple(remap[v] for v in tr) for tr in want)
    got = sorted(tuple(int(v) for v in tr) for tr in strip_to_tris(strip_local))
    if got != want_local:
        print("  BABALA compact: hindi tumugma ang bagong strip sa orihinal na triangles - hindi ginamit ang compact.")
        return None
    # tris_abs: (absolute id) para sa verify, ayon sa orihinal na orientation
    return {'rows': rows.astype(np.int64), 'strip_local': strip_local, 'strip': strip_local,
            'n_total': n_total, 'n_real': n_real, 'tris_abs': want}



# ============================================================================
# v27: HAIR BUDGET FIT - kapag mas malaki ang hair ng 2K14 kaysa sa vertex/index budget ng hair submesh ng target
# (hal. Jalen Johnson afro: 1106 verts / 1938 idx laban sa 900 verts / 1606 idx), HINDI na babalik sa reshape (na walang
# 2K14 UV/alpha). Tatanggalin ang mga triangle na PINAKAMALIIT ang epekto sa itsura para kumasya - ang pagiging "hindi
# nakikita" (natatakpan ng ibang buhok/ulo) at ang alpha (transparent sa texture) ang batayan, hindi random.
# ============================================================================
def _hair_raster_ids(X, Y, Z, T, labels, size):
    """Painter's algorithm (malayo -> malapit). labels[i] >= 0 = hair window, -2 = pantakip (ulo). Returns id buffer."""
    buf = np.full((size, size), -1, np.int32)
    for i in np.argsort(Z[T].mean(1)):
        a, b, c = T[i]
        x0, x1, x2 = X[a], X[b], X[c]
        y0, y1, y2 = Y[a], Y[b], Y[c]
        minx, maxx = max(0, int(np.floor(min(x0, x1, x2)))), min(size - 1, int(np.ceil(max(x0, x1, x2))))
        miny, maxy = max(0, int(np.floor(min(y0, y1, y2)))), min(size - 1, int(np.ceil(max(y0, y1, y2))))
        if maxx < minx or maxy < miny:
            continue
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            continue
        gx = np.arange(minx, maxx + 1)[None, :] + 0.5
        gy = np.arange(miny, maxy + 1)[:, None] + 0.5
        l0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / den
        l1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / den
        m = (l0 >= 0) & (l1 >= 0) & (l0 + l1 <= 1)
        buf[miny:maxy + 1, minx:maxx + 1][m] = labels[i]
    return buf


def hair_window_scores(idx, ok, P_int, uvn, alpha, occ_tris, size=112, n_dirs=26):
    """Score ng bawat strip-window (triangle): (nakikitang pixel mula sa maraming direksyon) x (alpha ng texture sa UV
    ng triangle). Mababa = halos walang epekto (nakatago o transparent)."""
    n = len(idx) - 2
    a, b, c = idx[:-2], idx[1:-1], idx[2:]
    Pf = P_int.astype(np.float64) / 32767.0
    wins = np.flatnonzero(ok)
    T = np.stack([a[wins], b[wins], c[wins]], 1)
    labels = wins.astype(np.int32)
    if occ_tris is not None and len(occ_tris):
        T = np.vstack([T, np.asarray(occ_tris, dtype=np.int64)])
        labels = np.concatenate([labels, np.full(len(occ_tris), -2, np.int32)])
    ctr = Pf[np.unique(idx)].mean(0)
    ext = float(np.abs(Pf[np.unique(idx)] - ctr).max()) * 1.05 + 1e-9
    vis = np.zeros(n)
    k = np.arange(n_dirs) + 0.5
    phi = np.arccos(1 - 2 * k / n_dirs)
    th = np.pi * (1 + 5 ** 0.5) * k
    for d in np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1):
        up = np.array([0.0, 1.0, 0.0]) if abs(d[1]) < 0.95 else np.array([1.0, 0.0, 0.0])
        u = np.cross(up, d)
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        X = (Pf - ctr) @ u / ext * (size * 0.5 * 0.95) + size * 0.5
        Y = (Pf - ctr) @ v / ext * (size * 0.5 * 0.95) + size * 0.5
        Z = (Pf - ctr) @ d
        buf = _hair_raster_ids(X, Y, Z, T, labels, size)
        vis += np.bincount(buf[buf >= 0], minlength=n).astype(np.float64)
    w_alpha = np.ones(n)
    flipv = None
    if alpha is not None and alpha.ndim == 2 and alpha.size:
        H, W = alpha.shape

        def samp(uv, fv):
            x = np.clip((uv[:, 0] * W).astype(int), 0, W - 1)
            y = uv[:, 1] * H
            y = np.clip(((H - 1 - y) if fv else y).astype(int), 0, H - 1)
            return alpha[y, x].astype(np.float64) / 255.0

        best = None
        for fv in (False, True):
            ws = (samp(uvn[a[wins]], fv) + samp(uvn[b[wins]], fv) + samp(uvn[c[wins]], fv)
                  + samp((uvn[a[wins]] + uvn[b[wins]] + uvn[c[wins]]) / 3.0, fv)) / 4.0
            if best is None or ws.mean() > best[0]:
                best = (float(ws.mean()), fv, ws)
        flipv = best[1]
        w_alpha[wins] = best[2]
    return vis * w_alpha + 1e-6 * vis.max(), flipv



# ============================================================================
# v34: UNIQUE-COVERAGE na pagpili ng tatanggaling hair triangles
# ----------------------------------------------------------------------------
# Ang lumang pagpili (v27) ay nagra-rank ng bawat quad ayon sa dami ng NAKIKITANG pixel nito sa pinakaharap na layer. Pero
# kapag may ibang card sa likod/tabi na sumasakop sa parehong pixel, ang pagtanggal sa quad na iyon ay walang epekto - at
# kapag WALANG iba, kahit maliit ang quad ay may mawawala (GUHIT/BUTAS sa harap, gilid o taas ng buhok). Ang bago:
#   - maraming view (harap, 3/4, gilid, taas, likod); ang bawat pixel na may buhok (alpha texture ng 2K14 >= 0.5, hindi natatakpan ng ulo)
#     ay may bilang kung ilang quad ang sumasakop;
#   - ang "halaga" ng quad = timbang ng mga pixel na SIYA LANG ang sumasakop (unique coverage);
#   - GREEDY: laging tanggalin ang quad na may pinakamaliit na (unique coverage) / (bilang ng vertex na mabibitawan), at i-update
#     pagkatapos ng bawat tanggal (kapag natanggal ang isa, ang katabi niya ay maaaring maging unique na).
# Sinukat (offline): Lamelo - nakikitang pagkawala 3.8% -> 0.00%; Johnson - 0.00% -> 0.00% (parehong kasya sa budget).
# ============================================================================
_UC_VIEWS = [(0, 0, 3.0), (25, 0, 2.2), (-25, 0, 2.2), (50, 0, 1.6), (-50, 0, 1.6), (90, 0, 1.4), (-90, 0, 1.4), (180, 0, 0.6),
             (0, 35, 2.0), (0, 70, 1.6), (40, 25, 1.5), (-40, 25, 1.5), (0, -20, 0.8)]


def _uc_project(Pf, yaw, pitch, ctr, ext, size):
    th, ph = np.radians(yaw), np.radians(pitch)
    Q = Pf - ctr
    x = Q[:, 0] * np.cos(th) + Q[:, 2] * np.sin(th)
    z = -Q[:, 0] * np.sin(th) + Q[:, 2] * np.cos(th)
    y = Q[:, 1]
    y2 = y * np.cos(ph) - z * np.sin(ph)
    z2 = y * np.sin(ph) + z * np.cos(ph)
    sc = size * 0.5 * 0.95 / ext
    return x * sc + size * 0.5, (-y2) * sc + size * 0.5, z2


def _uc_tri_pixels(px, py, pz, T, size):
    for ti in range(len(T)):
        a, b, c = T[ti]
        x0, x1, x2 = px[a], px[b], px[c]
        y0, y1, y2 = py[a], py[b], py[c]
        minx, maxx = max(0, int(np.floor(min(x0, x1, x2)))), min(size - 1, int(np.ceil(max(x0, x1, x2))))
        miny, maxy = max(0, int(np.floor(min(y0, y1, y2)))), min(size - 1, int(np.ceil(max(y0, y1, y2))))
        if maxx < minx or maxy < miny:
            continue
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            continue
        gx = np.arange(minx, maxx + 1)[None, :] + 0.5
        gy = np.arange(miny, maxy + 1)[:, None] + 0.5
        l0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / den
        l1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / den
        l2 = 1 - l0 - l1
        m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        l0m, l1m, l2m = l0[m], l1[m], l2[m]
        yield ti, ys + miny, xs + minx, l0m * pz[a] + l1m * pz[b] + l2m * pz[c], l0m, l1m, l2m


def hair_window_scores(idx, ok, P_int, uvn, alpha, occ_tris, size_=None, n_dirs=None, fixed=None, size=190):
    """v34: importance ng bawat strip-window = posisyon sa GREEDY na pagkakasunod (mas mataas = mas huling tatanggalin).
    `fixed` = mga window na HINDI tatanggalin pero sumasakop pa rin ng pixel (hal. ang naiwan sa unang hair submesh kapag
    pinipili ang ilalagay sa overflow submesh). Returns (score_per_window, flipv)."""
    n = len(idx) - 2
    a, b, c = idx[:-2], idx[1:-1], idx[2:]
    Pf = P_int.astype(np.float64) / 32767.0
    start = ok & ~np.r_[False, ok[:-1]]
    rsp = np.maximum.accumulate(np.where(start, np.arange(n), -1))
    ukey = np.where(ok, rsp * 4096 + (np.arange(n) - rsp) // 2, -1)
    uk, inv = np.unique(ukey[ok], return_inverse=True)
    unit = np.full(n, -1, np.int64)
    unit[ok] = inv
    nu = len(uk)
    wins = np.flatnonzero(ok)
    fwins = np.flatnonzero(fixed) if fixed is not None else np.zeros(0, np.int64)
    allw = np.concatenate([wins, fwins]).astype(np.int64)
    T = np.stack([a[allw], b[allw], c[allw]], 1)
    wunit = np.concatenate([unit[wins], np.full(len(fwins), nu, np.int64)])          # nu = "fixed" (hindi tatanggalin)
    flipv, samp = None, None
    if alpha is not None and alpha.ndim == 2 and alpha.size:
        H, W = alpha.shape

        def mk(fv):
            def f(u, v):
                x = np.clip((u * W).astype(int), 0, W - 1)
                y = v * H
                y = np.clip(((H - 1 - y) if fv else y).astype(int), 0, H - 1)
                return alpha[y, x].astype(np.float64) / 255.0
            return f
        best = None
        for fv in (False, True):
            f = mk(fv)
            m_ = np.mean([f(uvn[a[wins]][:, 0], uvn[a[wins]][:, 1]).mean(), f(uvn[b[wins]][:, 0], uvn[b[wins]][:, 1]).mean(),
                          f(uvn[c[wins]][:, 0], uvn[c[wins]][:, 1]).mean()])
            if best is None or m_ > best[0]:
                best = (m_, fv, f)
        flipv, samp = best[1], best[2]
    face = np.asarray(occ_tris, dtype=np.int64) if occ_tris is not None and len(occ_tris) else None
    ids_all = np.unique(idx)
    ctr = Pf[ids_all].mean(0)
    ext = float(np.abs(Pf[ids_all] - ctr).max()) * 1.08 + 1e-9
    pix_l, unit_l, w_l = [], [], []
    off = 0
    for (yaw, pitch, wv) in _UC_VIEWS:
        px, py, pz = _uc_project(Pf, yaw, pitch, ctr, ext, size)
        zb = np.full((size, size), -9.0)
        if face is not None:
            for ti, ys, xs, z, *_r in _uc_tri_pixels(px, py, pz, face, size):
                zb[ys, xs] = np.maximum(zb[ys, xs], z)
        for ti, ys, xs, z, l0, l1, l2 in _uc_tri_pixels(px, py, pz, T, size):
            vis = z >= zb[ys, xs] - 0.004
            if samp is not None:
                u = l0 * uvn[T[ti, 0], 0] + l1 * uvn[T[ti, 1], 0] + l2 * uvn[T[ti, 2], 0]
                v = l0 * uvn[T[ti, 0], 1] + l1 * uvn[T[ti, 1], 1] + l2 * uvn[T[ti, 2], 1]
                vis &= samp(u, v) >= 0.5
            if not vis.any():
                continue
            k_ = int(vis.sum())
            pix_l.append(off + ys[vis] * size + xs[vis])
            unit_l.append(np.full(k_, wunit[ti], np.int64))
            w_l.append(np.full(k_, wv))
        off += size * size
    sc = np.full(n, 1e-6)
    if not pix_l or nu == 0:
        return sc, flipv
    pix, un, wt = np.concatenate(pix_l), np.concatenate(unit_l), np.concatenate(w_l)
    key = pix * (nu + 1) + un
    _, first = np.unique(key, return_index=True)
    pix, un, wt = pix[first], un[first], wt[first]
    cnt = np.bincount(pix, minlength=off).astype(np.int64)
    alive = np.ones(len(pix), bool)
    unit_alive = np.ones(nu, bool)
    by_unit = np.argsort(un, kind='stable')
    bounds = np.searchsorted(un[by_unit], np.arange(nu + 2))
    uverts = [set() for _ in range(nu)]
    for w_ in wins:
        uverts[unit[w_]].update((int(a[w_]), int(b[w_]), int(c[w_])))
    vcnt = np.zeros(int(idx.max()) + 1, np.int64)
    for u_ in range(nu):
        for v_ in uverts[u_]:
            vcnt[v_] += 1
    eps = 1e-4 * float(wt.sum()) / max(nu, 1)
    order, marg = [], np.zeros(nu)
    hair_window_scores.fast_used = False
    _fast = bool(_FIT_FAST['on'] and nu > _FIT_FAST['units'] and fixed is None)
    if _fast:
        # (v41) BATCH-GREEDY para sa NAPAKALAKING hair (hal. 37K tris): ang eksaktong greedy loop sa ibaba ay O(nu^2) sa Python
        # (oras-oras ang inaabot). Dito, bawat round ay tinatanggal ang pinakamababang-cost na 3% ng natitirang unit (vectorized),
        # tapos kinukuwenta ulit ang unique coverage - halos kapareho ng eksaktong greedy pero segundo lang. Ang compact na hair na
        # ito ay para na lang sa lo-mesh/fallback dahil ang BUONG hair ay isusulat ng HAIR GROW.
        real_ent = un < nu
        un_c = np.minimum(un, nu)
        Vn = int(idx.max()) + 1
        wu = np.concatenate([unit[wins]] * 3)
        wv_ = np.concatenate([a[wins], b[wins], c[wins]])
        pk_ = np.unique(wu * Vn + wv_)
        pu_, pv_ = pk_ // Vn, pk_ % Vn
        vcf = np.bincount(pv_, minlength=Vn).astype(np.int64)
        remaining = nu
        while remaining > 0:
            msk = alive & (cnt[pix] == 1) & real_ent
            uniq = np.bincount(un[msk], weights=wt[msk], minlength=nu + 1)[:nu]
            fm = unit_alive[pu_] & (vcf[pv_] == 1)
            freed_ = np.bincount(pu_[fm], minlength=nu)[:nu].astype(np.float64)
            cost_ = (uniq + eps) / (freed_ + 0.25)
            cost_[~unit_alive] = np.inf
            B = max(1, int(0.03 * remaining))
            if B >= remaining:
                pick = np.flatnonzero(unit_alive)
            else:
                pick = np.argpartition(cost_, B - 1)[:B]
            pick = pick[np.argsort(cost_[pick], kind='stable')]
            marg[pick] = uniq[pick]
            order.extend(pick.tolist())
            rem = np.zeros(nu + 1, bool)
            rem[pick] = True
            unit_alive[pick] = False
            vcf -= np.bincount(pv_[rem[pu_]], minlength=Vn)
            rm_ent = alive & rem[un_c]
            cnt -= np.bincount(pix[rm_ent], minlength=cnt.size)
            alive[rm_ent] = False
            remaining -= len(pick)
        hair_window_scores.fast_used = True
        hair_window_scores.last_data = (pix, un, wt, nu)
    for _ in (range(nu) if not _fast else ()):
        msk = alive & (cnt[pix] == 1) & (un < nu)
        uniq = np.bincount(un[msk], weights=wt[msk], minlength=nu + 1)[:nu]
        freed = np.array([sum(1 for v_ in uverts[u_] if vcnt[v_] == 1) if unit_alive[u_] else 0 for u_ in range(nu)], dtype=np.float64)
        cost = (uniq + eps) / (freed + 0.25)
        cost[~unit_alive] = np.inf
        u = int(np.argmin(cost))
        marg[u] = uniq[u]
        order.append(u)
        unit_alive[u] = False
        for v_ in uverts[u]:
            vcnt[v_] -= 1
        sl = by_unit[bounds[u]:bounds[u + 1]]
        sl = sl[alive[sl]]
        alive[sl] = False
        np.subtract.at(cnt, pix[sl], 1)
    imp = np.empty(nu)
    imp[np.array(order)] = np.arange(1, nu + 1, dtype=np.float64)
    for k in range(nu):
        ws = np.flatnonzero(unit == k)
        sc[ws] = imp[k] / len(ws)
    hair_window_scores.last_marginal = (marg, float(wt[un < nu].sum()))
    return sc, flipv


def _hair_base_ok(s_idx, P_int, min_area=25.0):
    """Mga strip-window na TOTOONG triangle (hindi degenerate/collapsed) - pareho ng ginagamit ng compact_hair_strip."""
    idx = np.asarray(s_idx, dtype=np.int64)
    a, b, c = idx[:-2], idx[1:-1], idx[2:]
    area = np.linalg.norm(np.cross(P_int[b] - P_int[a], P_int[c] - P_int[a]), axis=1) / 2.0
    return (a != b) & (b != c) & (a != c) & (area > min_area)


def _keep_window_mask(s_idx, tris_abs, P_int):
    """Aling strip-window ng orihinal na strip ang napunta sa `tris_abs` (oriented, absolute id) ng compact/fit."""
    idx = np.asarray(s_idx, dtype=np.int64)
    base = _hair_base_ok(idx, P_int)
    if tris_abs is None:
        return base
    want = set(tuple(int(v) for v in tr) for tr in tris_abs)
    a, b, c = idx[:-2], idx[1:-1], idx[2:]
    k = np.arange(len(a))
    ori = np.where((k % 2 == 0)[:, None], np.stack([a, b, c], 1), np.stack([b, a, c], 1))
    return base & np.array([tuple(r_) in want for r_ in ori.tolist()], dtype=bool)


def fit_hair_budget(s_idx, P_int, uvn, alpha, occ_tris, max_v, max_i, only=None):
    """Tanggalin ang pinakamaliit-ang-epekto na quads (pares ng triangle sa strip) hanggang kasya sa max_v verts / max_i
    idx. Returns dict (kapareho ng compact_hair_strip + 'dropped', 'total', 'lost') o None."""
    idx = np.asarray(s_idx, dtype=np.int64)
    n = len(idx) - 2
    if n <= 0:
        return None
    a, b, c = idx[:-2], idx[1:-1], idx[2:]
    area = np.linalg.norm(np.cross(P_int[b] - P_int[a], P_int[c] - P_int[a]), axis=1) / 2.0
    ok = (a != b) & (b != c) & (a != c) & (area > 25.0)
    base_ok_ = ok.copy()
    if only is not None:                          # v33: isama LANG ang mga window na ito (hal. ang mga natanggal sa unang pag-fit)
        ok = ok & np.asarray(only, dtype=bool)
    if ok.sum() < (3 if only is not None else 8):
        return None
    _fixed = (base_ok_ & ~ok) if only is not None else None      # v34: ang naiwan sa unang submesh ay sumasakop pa rin ng pixel
    score, flipv = hair_window_scores(idx, ok, P_int, uvn, alpha, occ_tris, fixed=_fixed)
    # "quad" = magkasunod na pares ng totoong triangle sa loob ng isang run
    start = ok & ~np.r_[False, ok[:-1]]
    run_start_pos = np.maximum.accumulate(np.where(start, np.arange(n), -1))
    unit_key = np.where(ok, run_start_pos * 4096 + (np.arange(n) - run_start_pos) // 2, -1)
    uk, inv = np.unique(unit_key[ok], return_inverse=True)
    unit = np.full(n, -1, np.int64)
    unit[ok] = inv
    nu = len(uk)
    us = np.bincount(unit[ok], weights=score[ok], minlength=nu)
    rank = np.empty(nu, np.int64)
    rank[np.argsort(us, kind='stable')] = np.arange(nu)          # 0 = pinakamaliit ang epekto

    def attempt(kk):
        dropw = np.zeros(n, bool)
        dropw[ok] = rank[unit[ok]] < kk
        if only is not None:
            dropw |= ~np.asarray(only, dtype=bool)
        cc = compact_hair_strip(idx, P_int, drop=dropw)
        good = cc is not None and len(cc['rows']) <= max_v and len(cc['strip']) <= max_i
        return good, cc

    lo, hi = 1, nu - 1
    g, cc = attempt(hi)
    if not g:
        return None
    best = (hi, cc)
    while lo < hi:
        mid = (lo + hi) // 2
        g, c2 = attempt(mid)
        if g:
            best, hi = (mid, c2), mid
        else:
            lo = mid + 1
    kk, cc = best
    _dw = np.zeros(n, bool)
    _dw[ok] = rank[unit[ok]] < kk
    if only is not None:
        _dw |= ~np.asarray(only, dtype=bool)
    cc['keep_win'] = base_ok_ & ~_dw
    dropped_units = rank < kk
    cc['dropped'] = int(ok.sum()) - cc['n_real']
    cc['total'] = int(ok.sum())
    _lm = getattr(hair_window_scores, 'last_marginal', None)
    _ld = getattr(hair_window_scores, 'last_data', None)
    if getattr(hair_window_scores, 'fast_used', False) and _ld is not None and _ld[3] == nu:
        # (v41) single-pass: eksaktong nawawalang coverage = pixel na natatakpan ng lahat ng unit vs ng naiwan lang
        _px, _un, _wt, _nu = _ld
        _real = _un < _nu
        _keep = ~dropped_units
        _kr = _real & _keep[np.minimum(_un, _nu - 1)]
        _t = float(_wt[_real][np.unique(_px[_real], return_index=True)[1]].sum())
        _k = float(_wt[_kr][np.unique(_px[_kr], return_index=True)[1]].sum()) if _kr.any() else 0.0
        cc['lost'] = float(max(0.0, 1.0 - _k / _t)) if _t > 0 else 0.0
    elif _lm is not None and len(_lm[0]) == nu and _lm[1] > 0:
        cc['lost'] = float(_lm[0][dropped_units].sum() / _lm[1])          # timbang ng pixel na MAWAWALA (unique coverage)
    else:
        cc['lost'] = float(us[dropped_units].sum() / max(us.sum(), 1e-12))
    cc['flipv'] = flipv
    return cc


def lo_hair_idx_capacity(d0, d1, dst_raw, d_hdr):
    """Idx budget ng hair submesh ng LO-MESH ng target (mas maliit ng kaunti kaysa sa hi). None kung hindi mahanap."""
    try:
        off, _ = locate_portrait_resource(dst_raw, d_hdr, d1)
        w, hh, tot = 512, 256, 0
        for _ in range(7):
            tot += w * hh
            w //= 2
            hh //= 2
        _rs, nlo, _t = locate_lomesh(d1, off + tot)
        tab = find_lo_table(d0, nlo)
        hv = _u32(d0, find_hi_table(d0)[-1][0] + 20)
        cand = [e for e in (tab or []) if e[4] == hv]
        return int(cand[-1][2]) if cand else None
    except Exception:
        return None


def remodel_hair(s0, s1, d0, d1, PS, out_pos, t, hk, sk, s_tab, d_tab, s_st, d_st, s_n, d_n, d_pos, force_compact=False,
                 fit_ctx=None, only_win=None):
    """PALITAN ang hair submesh `hk` ng target (d0/d1, in-place) ng hair submesh `sk` ng 2K14.
    Isinusulat ang position sa out_pos (int16 Nx4, isusulat sa d0 ng caller); ang index strip, stream A at ang
    tri-count fields ay direktang binabago sa d0/d1. Returns dict o None (may printed na dahilan) kung hindi
    kasya/hindi mahanap ang kailangan - ang caller ay babalik sa reshape."""
    def fail(msg):
        print(f"  hair REMODEL: {msg} -> babalik sa reshape.")
        return None
    s_off, s_is, s_ic = s_tab[sk]
    d_off, d_is, d_ic = d_tab[hk]
    ids_s, ids_d = s_st[sk]['ids'], d_st[hk]['ids']
    if len(s_st[sk]['tris']) < 20:
        return fail(f"halos walang buhok ang 2K14 ({len(s_st[sk]['tris'])} tris)")
    s_vs = int(ids_s.min())
    s_vc = int(ids_s.max()) - s_vs + 1
    d_vs, d_vc = _u32(d0, d_off + 16), _u32(d0, d_off + 20)
    if d_vs != int(ids_d.min()) or d_vs + d_vc <= int(ids_d.max()):
        return fail(f"hindi tugma ang vstart/vcount ng target record ({d_vs},{d_vc}) sa index buffer")
    s_idx = np.frombuffer(bytes(s1[s_is * 2:(s_is + s_ic) * 2]), '<u2').astype(np.int64)
    if (s_idx == 0xFFFF).any() or s_idx.min() < s_vs or s_idx.max() >= s_vs + s_vc:
        return fail("may primitive-restart / labas-sa-range na index ang hair ng 2K14")
    # v26: COMPACT. Ang hair/facial-hair ng 2K14 ay madalas may MALAKING bahagi na nakatago (collapsed sa iisang
    # punto = zero-area triangles, hal. ang ulong-buhok ng isang player na balbas lang ang gamit). Ito ang dahilan
    # kung bakit "hindi kasya" at hindi nare-remodel ang facial hair. Tinatanggal ang mga iyon (hindi naman
    # nakikita) at ang natitirang totoong triangles lang ang inililipat, kaya kasya na sa budget ng target.
    src_rows = np.arange(s_vs, s_vs + s_vc)                 # absolute na vertex id ng 2K14, ayon sa pagkakasunod
    P_src_int = np.round(PS[:, :3] + t)
    compact = False
    loc_idx = s_idx - s_vs                                   # local (0..s_vc-1)
    kept_tris_abs = None
    lost_frac = 0.0
    if s_vc > d_vc or len(s_idx) > d_ic or force_compact or only_win is not None:
        c = compact_hair_strip(s_idx, P_src_int, drop=(None if only_win is None else ~np.asarray(only_win, dtype=bool)))
        if c is not None:
            print(f"  hair REMODEL: submesh {hk}: tinanggal ang nakatagong (collapsed) na bahagi ng 2K14 hair: "
                  f"{s_vc} -> {len(c['rows'])} verts, {len(s_idx)} -> {len(c['strip'])} idx, "
                  f"{c['n_total']} -> {c['n_real']} tris ({c['n_total'] - c['n_real']} zero-area ang tinanggal)")
            src_rows = c['rows']
            loc_idx = c['strip_local']
            kept_tris_abs = c['tris_abs']
            s_vc = len(src_rows)
            compact = True
    cap_v, cap_i = d_vc, d_ic
    if fit_ctx and fit_ctx.get('lo_ic'):
        cap_i = min(cap_i, int(fit_ctx['lo_ic']))              # dapat kasya rin sa lo-mesh hair
    if fit_ctx and fit_ctx.get('enable') and (s_vc > cap_v or len(loc_idx) > cap_i):
        s_end_ = max(s_ + c_ for _, s_, c_ in s_tab)
        sa_ = find_stream_a_geo(s0, s1, verbose=False)
        if sa_ is not None:
            SAall = np.frombuffer(bytes(s1[sa_ + 12:sa_ + 12 + 28 * s_n]), '<i2').reshape(s_n, 14)
            uvn = SAall[:, 8:10].astype(np.float64) / 32767.0
            alpha_img = fit_ctx['alpha_fn']() if fit_ctx.get('alpha_fn') else None
            occ = np.array(s_st[1]['tris'], dtype=np.int64) if len(s_st) > 1 and len(s_st[1]['tris']) else None
            v0, i0 = s_vc, len(loc_idx)
            f = fit_hair_budget(s_idx, P_src_int, uvn, alpha_img, occ, cap_v, cap_i, only=only_win)
            if f is not None:
                lost_frac = float(f.get('lost', 0.0))
                src_rows, loc_idx, kept_tris_abs = f['rows'], f['strip_local'], f['tris_abs']
                s_vc = len(src_rows)
                compact = True
                print(f"  hair REMODEL: submesh {hk}: KULANG ANG BUDGET ng target ({cap_v} verts / {cap_i} idx, kasama ang lo-mesh) "
                      f"kaya tinanggal ang {f['dropped']} sa {f['total']} triangles ({100.0 * f['dropped'] / f['total']:.1f}%) na "
                      f"PINAKAMALIIT ang epekto (nakatago/transparent; nawalang nakikitang buhok (unique coverage) {100.0 * f['lost']:.2f}%): "
                      f"{v0} -> {s_vc} verts, {i0} -> {len(loc_idx)} idx"
                      + ("" if f.get('flipv') is None else f" | alpha UV flip-V: {f['flipv']}"))
            else:
                print("  hair REMODEL: hindi nagtagumpay ang pag-fit sa budget (hindi kayang paliitin ng pagtanggal ng triangles).")
    if s_vc > d_vc:
        return fail(f"hindi kasya ang vertex: 2K14 hair {s_vc} verts > budget ng target {d_vc}")
    new_idx = loc_idx + d_vs
    if len(new_idx) > d_ic:
        return fail(f"hindi kasya ang index: 2K14 hair {len(new_idx)} idx > budget ng target {d_ic}")
    s_end = max(s + c for _, s, c in s_tab)
    d_end = max(s + c for _, s, c in d_tab)
    sa, da = find_stream_a_geo(s0, s1), find_stream_a_geo(d0, d1)
    if sa is None or da is None:
        return fail("hindi mahanap ang stream A (UV/normal/tangent) " + ("ng 2K14" if sa is None else "ng target"))
    sa, da = sa + 12, da + 12      # v25: TUNAY na simula ng record [normal, tangent, uv, bones, weights] (16-byte aligned)

    # --- stream A rows (28 bytes/vertex)
    SA_all = np.frombuffer(bytes(s1[sa:sa + 28 * s_n]), '<i2').reshape(s_n, 14)
    SA = SA_all[src_rows].copy()                          # v26: ayon sa src_rows (compact o buo)
    DA = np.frombuffer(bytes(d1[da:da + 28 * d_n]), '<i2').reshape(d_n, 14)
    old_A = DA[d_vs:d_vs + d_vc].copy()                    # v28: orihinal na hair records ng target (para sa lo-mesh check)
    old_P = np.frombuffer(bytes(d0[d_pos:d_pos + d_n * 8]), '<i2').reshape(d_n, 4)[d_vs:d_vs + d_vc, :3].astype(np.float64)
    dw13 = int(np.median(DA[:, 7]))                       # 0 sa 2K20 (tangent.w); 2K14 ay 32767
    sign = np.where(SA[:, 7] >= 0, 32767, -32767)         # handedness -> position.w ng 2K20
    newA = np.empty((d_vc, 14), '<i2')
    newA[:s_vc] = SA
    newA[s_vc:] = SA[-1]                                  # sobrang slot: kopya ng huling tunay (walang gagamit)
    newA[:, 7] = dw13
    newP = np.zeros((d_vc, 4), '<i2')
    newP[:s_vc, :3] = np.clip(np.round(PS[src_rows, :3] + t), -32768, 32767)
    newP[s_vc:, :3] = newP[s_vc - 1, :3]
    newP[:s_vc, 3] = sign
    newP[s_vc:, 3] = sign[-1]

    # --- index strip: rebase + pad ng degenerate
    old_idx = np.frombuffer(bytes(d1[d_is * 2:(d_is + d_ic) * 2]), '<u2')
    old_tris = len(strip_to_tris(old_idx))
    full = _pad_strip(new_idx, d_ic, d_vs + d_vc - 1).astype('<u2')
    new_tris = len(strip_to_tris(full))

    # --- isulat
    out_pos[d_vs:d_vs + d_vc] = newP
    d1[da + 28 * d_vs:da + 28 * (d_vs + d_vc)] = newA.tobytes()
    d1[d_is * 2:(d_is + d_ic) * 2] = full.tobytes()
    seg0_ranges = []
    if old_tris != new_tris:
        cur = _u32(d0, d_off + 52)
        if cur == (old_tris << 16):
            struct.pack_into('<I', d0, d_off + 52, new_tris << 16)
            seg0_ranges.append((d_off + 52, d_off + 56))
        else:
            print(f"  BABALA: hindi inaasahan ang tri-count field sa record+52 ({cur:#x}); hindi ginalaw.")
        td = (fit_ctx or {}).get('tri_desc')
        hits = []
        if td is not None:
            addr = td[0] + td[1] * hk                      # eksaktong address ng tri-count ng submesh na ito
            if addr + 4 <= len(d0) and (_u32(d0, addr) & 0xFFFF) == old_tris:
                hits = [addr]
        if not hits:
            lo_w = max(0, d_tab[0][0] - 0x800) // 4 * 4
            wv = np.frombuffer(bytes(d0[lo_w:d_pos // 4 * 4]), '<u4')       # mga descriptor, bago ang position array
            hits = [lo_w + int(i) * 4 for i in np.flatnonzero(wv == old_tris)]
        if len(hits) == 1:
            struct.pack_into('<I', d0, hits[0], (_u32(d0, hits[0]) & 0xFFFF0000) | new_tris)      # panatilihin ang flags sa itaas
            seg0_ranges.append((hits[0], hits[0] + 4))
        else:
            print(f"  BABALA: {len(hits)} ang nahanap na descriptor ng tri-count ({old_tris}); hindi ginalaw ang isa.")
    print(f"  hair REMODEL: submesh {hk} <- hair ng 2K14 (submesh {sk}): {s_vc}/{d_vc} verts, {len(new_idx)}/{d_ic} idx, "
          f"{old_tris} -> {new_tris} tris (in-place, walang lumipat na offset{', compact' if compact else ''})")
    return {'hk': hk, 'sk': sk, 's_rec': (s_is, s_ic), 'd_vs': d_vs, 'd_vc': d_vc, 's_vc': s_vc, 's_vs': s_vs,
            'keep_win': _keep_window_mask(s_idx, kept_tris_abs, P_src_int), 'lost': lost_frac,
            'sa': sa, 'da': da, 'seg0_ranges': seg0_ranges, 'src_rows': src_rows, 'compact': compact,
            'src_tris_abs': kept_tris_abs, 'old_A': old_A, 'old_P': old_P,
            'newP': newP, 'newA': newA, 'src_local': loc_idx, 'old_tris': old_tris, 'new_tris': new_tris,
            'seg1_ranges': [(d_is * 2, (d_is + d_ic) * 2), (da + 28 * d_vs, da + 28 * (d_vs + d_vc))]}


def _tri_sig(P, tris):
    return sorted(tuple(sorted(map(tuple, P[list(tr)].astype(np.int64).tolist()))) for tr in tris)


def verify_hair_remodel(o0, o1, s1, PS, info, r):
    """I-verify sa OUTPUT: pareho ba ang hair triangles (position) at stream A (UV/bones/normal/tangent) ng 2K14?"""
    d_recs = find_hi_chain(o0)
    d_rec = d_recs[r['hk']]
    newP = read_pos(o0, info['d_pos'], info['d_n'])[:, :3]
    tn = strip_to_tris(submesh_indices(o1, d_rec))
    if r.get('src_tris_abs') is not None:            # v26: compact - ang kept (totoong) triangles lang ang ikukumpara
        ts = [tuple(x) for x in r['src_tris_abs']]
    else:
        ts = strip_to_tris(np.frombuffer(bytes(s1[r['s_rec'][0] * 2:(r['s_rec'][0] + r['s_rec'][1]) * 2]), '<u2'))
    same_geo = (len(tn) == len(ts)) and _tri_sig(newP, tn) == _tri_sig(np.round(PS[:, :3] + info['t']), ts)
    A_new = np.frombuffer(bytes(o1[r['da'] + 28 * r['d_vs']:r['da'] + 28 * (r['d_vs'] + r['s_vc'])]), '<i2').reshape(-1, 14)
    _s_n = int(len(PS))
    A_src = np.frombuffer(bytes(s1[r['sa']:r['sa'] + 28 * _s_n]), '<i2').reshape(_s_n, 14)[r['src_rows']]
    same_a = bool((np.delete(A_new, 7, 1) == np.delete(A_src, 7, 1)).all())
    print(f"  hair remodel: {len(tn)} tris (2K14: {len(ts)}) | eksaktong geometry ng 2K14: {same_geo} | "
          f"UV/bones/normal/tangent ng 2K14: {same_a}")
    return same_geo and same_a


# ============================================================================
# Shape transfer
# ============================================================================
def pair_residual(ids_s, ids_d, PS, PD, skin_pts, skin_disp):
    """Gaano kalayo ang galaw ng bahaging ito kumpara sa galaw ng pinakamalapit na balat (fraction).
    Maliit = sumasabay sa mukha (tunay na katumbas). Malaki = ibang kahulugan ang submesh sa 2K14."""
    delta = PS[ids_s, :3] - PD[ids_d, :3]
    j, _ = hair_nearest(PD[ids_d, :3], skin_pts)
    return float(np.median(np.linalg.norm(delta - skin_disp[j], axis=1)) / SNORM)


# ---------------------------------------------------------------------------------------------------------------
# (v51) BALAT NA IBA ANG TOPOLOGY: png2k14.iff (Red MC) - ang balat ng 2K14 ay 8,116 verts, ang sa 2K20 base ay 1,399 verts.
# Ang match_structure() ay nangangailangan ng EKSAKTONG parehong bilang/topology (vertex-sa-vertex) kaya "Walang katumbas ang
# balat". Ngayon: kapag walang katugmang topology, ang bawat vertex ng balat ng target ay ipino-PROYEKTO sa pinakamalapit na
# punto ng SURFACE ng balat ng 2K14 (nearest point sa triangle). Parehong coordinate frame ang dalawa (default ay walang align)
# at tugma ang UV layout (nasukat: stream A UV col 8/9), kaya tama ang texture. Ang vertex na MALAYO sa surface ng 2K14 (hal.
# tuktok ng ulo na wala sa balat ng 2K14, > _SKIN_PROJ['max'] x SNORM) ay HINDI pinipilit - sumusunod sila sa katabing vertex.
# ---------------------------------------------------------------------------------------------------------------
_SKIN_PROJ = {'mode': 'auto', 'max': 0.035, 'smooth': 8, 'uv_s': None, 'uv_d': None, 'method': 'auto', 'uv_max': 0.075}


def closest_point_on_tris(Q, V, T, chunk=64):
    """Nearest point on a triangle mesh for each query point (Ericson, Real-Time Collision Detection 5.1.5).
    Q (m,3) float, V (n,3) float, T (t,3) int. Returns (pts (m,3), dist (m,), tri (m,))."""
    Q = np.asarray(Q, np.float64); V = np.asarray(V, np.float64); T = np.asarray(T, np.int64)
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    AB, AC = B - A, C - A
    d00 = (AB * AB).sum(1); d01 = (AB * AC).sum(1); d11 = (AC * AC).sum(1)
    out_p = np.zeros_like(Q); out_d = np.zeros(len(Q)); out_t = np.zeros(len(Q), np.int64)
    for s in range(0, len(Q), chunk):
        q = Q[s:s + chunk][:, None, :]                       # (m,1,3)
        ap = q - A[None]                                     # (m,t,3)
        d1 = (AB[None] * ap).sum(2); d2 = (AC[None] * ap).sum(2)
        bp = q - B[None]
        d3 = (AB[None] * bp).sum(2); d4 = (AC[None] * bp).sum(2)
        cp = q - C[None]
        d5 = (AB[None] * cp).sum(2); d6 = (AC[None] * cp).sum(2)
        vc = d1 * d4 - d3 * d2
        vb = d5 * d2 - d1 * d6
        va = d3 * d6 - d5 * d4
        # default: interior
        denom = va + vb + vc
        denom = np.where(np.abs(denom) < 1e-12, 1e-12, denom)
        v = vb / denom; w = vc / denom
        u = 1.0 - v - w
        # region A
        rA = (d1 <= 0) & (d2 <= 0)
        # region B
        rB = (d3 >= 0) & (d4 <= d3)
        # region AB edge
        rAB = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
        # region C
        rC = (d6 >= 0) & (d5 <= d6)
        # region AC edge
        rAC = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
        # region BC edge
        rBC = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
        # edge params
        with np.errstate(divide='ignore', invalid='ignore'):
            t_ab = d1 / (d1 - d3)
            t_ac = d2 / (d2 - d6)
            t_bc = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        t_ab = np.nan_to_num(t_ab); t_ac = np.nan_to_num(t_ac); t_bc = np.nan_to_num(t_bc)
        U = u.copy(); Vv = v.copy(); W = w.copy()
        # apply in reverse priority so the earlier regions win (same order as Ericson's early returns)
        m_ = rBC; U = np.where(m_, 0.0, U); Vv = np.where(m_, 1 - t_bc, Vv); W = np.where(m_, t_bc, W)
        m_ = rAC; U = np.where(m_, 1 - t_ac, U); Vv = np.where(m_, 0.0, Vv); W = np.where(m_, t_ac, W)
        m_ = rC;  U = np.where(m_, 0.0, U); Vv = np.where(m_, 0.0, Vv); W = np.where(m_, 1.0, W)
        m_ = rAB; U = np.where(m_, 1 - t_ab, U); Vv = np.where(m_, t_ab, Vv); W = np.where(m_, 0.0, W)
        m_ = rB;  U = np.where(m_, 0.0, U); Vv = np.where(m_, 1.0, Vv); W = np.where(m_, 0.0, W)
        m_ = rA;  U = np.where(m_, 1.0, U); Vv = np.where(m_, 0.0, Vv); W = np.where(m_, 0.0, W)
        P = U[..., None] * A[None] + Vv[..., None] * B[None] + W[..., None] * C[None]
        dist = np.linalg.norm(P - q, axis=2)                 # (m,t)
        ti = dist.argmin(1)
        r = np.arange(len(ti))
        out_p[s:s + chunk] = P[r, ti]; out_d[s:s + chunk] = dist[r, ti]; out_t[s:s + chunk] = ti
    return out_p, out_d, out_t


def uv_surface_map(Quv, Q3, UV, P3, T, grid=96, tol=2e-4):
    """(v52) UV-SPACE na pagtutugma ng balat. Ang bawat vertex ng balat ng target ay may UV (u,v). Hinahanap ang triangle ng balat ng
    2K14 na NAGLALAMAN ng parehong UV at ini-interpolate ang 3D na posisyon nito (barycentric). Ibig sabihin: ang bawat bahagi ng texture
    (ilong, mata, labi, balbas) ay nasa TAMANG bahagi ng mukha ng 2K14 - hindi 'dumudulas' gaya ng nearest-point projection (v51), na
    siyang nagpapalapad/nagpapagusot ng mukha at nagpapalihis ng butas ng mata sa eyeball ng 2K14.
    - Kapag may overlap ang UV (maraming triangle ang naglalaman) -> ang pinakamalapit sa orihinal na 3D na posisyon.
    - Kapag walang triangle na naglalaman (butas ng mata/bibig, gilid ng UV island) -> pinakamalapit na punto SA UV SPACE.
    Returns (pos (m,3), inside (m,) bool, tri (m,))."""
    Quv = np.asarray(Quv, np.float64); Q3 = np.asarray(Q3, np.float64)
    UV = np.asarray(UV, np.float64); P3 = np.asarray(P3, np.float64); T = np.asarray(T, np.int64)
    A, B, C = UV[T[:, 0]], UV[T[:, 1]], UV[T[:, 2]]
    lo = np.minimum(np.minimum(A, B), C); hi = np.maximum(np.maximum(A, B), C)
    g0 = np.clip((lo * grid).astype(int), 0, grid - 1); g1 = np.clip((hi * grid).astype(int), 0, grid - 1)
    cells = {}
    for ti in range(len(T)):
        for gx in range(g0[ti, 0], g1[ti, 0] + 1):
            for gy in range(g0[ti, 1], g1[ti, 1] + 1):
                cells.setdefault((gx, gy), []).append(ti)

    def bary(q, ti):
        a, b, c = A[ti], B[ti], C[ti]
        v0, v1, v2 = b - a, c - a, q - a
        den = v0[0] * v1[1] - v1[0] * v0[1]
        if abs(den) < 1e-14:
            return None
        v = (v2[0] * v1[1] - v1[0] * v2[1]) / den
        w = (v0[0] * v2[1] - v2[0] * v0[1]) / den
        return np.array([1.0 - v - w, v, w])

    out = np.zeros((len(Quv), 3)); inside = np.zeros(len(Quv), bool); tri_of = np.zeros(len(Quv), np.int64)
    for qi in range(len(Quv)):
        q = Quv[qi]
        gx = min(max(int(q[0] * grid), 0), grid - 1); gy = min(max(int(q[1] * grid), 0), grid - 1)
        best = None
        for ti in cells.get((gx, gy), []):
            bb = bary(q, ti)
            if bb is None or bb.min() < -tol:
                continue
            bc = np.clip(bb, 0, None); bc /= bc.sum()
            p = bc @ P3[T[ti]]
            d = float(np.linalg.norm(p - Q3[qi]))
            if best is None or d < best[0]:
                best = (d, p, ti)
        if best is not None:
            out[qi], tri_of[qi], inside[qi] = best[1], best[2], True
    miss = np.flatnonzero(~inside)
    if len(miss):                      # walang triangle na naglalaman ng UV: pinakamalapit na punto sa UV space
        V2 = np.concatenate([UV, np.zeros((len(UV), 1))], axis=1)
        Qm = np.concatenate([Quv[miss], np.zeros((len(miss), 1))], axis=1)
        pts, _dist, tis = closest_point_on_tris(Qm, V2, T)
        for n_, qi in enumerate(miss):
            ti = int(tis[n_]); bb = bary(pts[n_, :2], ti)
            if bb is None:
                bb = np.array([1.0, 0.0, 0.0])
            bc = np.clip(bb, 0, None); bc /= max(bc.sum(), 1e-12)
            out[qi] = bc @ P3[T[ti]]; tri_of[qi] = ti
    return out, inside, tri_of


def _skin_surface_fallback(s_st, d_st, PS, PD, cand_s, skin_k):
    """(v51) Returns dict(j, Q, ok, near, med) o None kapag hindi ito mukhang parehong ulo (o naka-off).
    Sinusubukan ang 3 pinakamalaking submesh ng 2K14 (kapag --hair off, ang hair ang pinakamalaki) at pinipili ang may pinakamaliit
    na median na layo ng balat ng target sa surface nito."""
    if _SKIN_PROJ['mode'] == 'off' or not cand_s:
        return None
    ids_d = d_st[skin_k]['ids']
    n_d = len(ids_d)
    Qd = PD[ids_d, :3]
    uv_s, uv_d = _SKIN_PROJ.get('uv_s'), _SKIN_PROJ.get('uv_d')
    meth = _SKIN_PROJ.get('method', 'auto')
    best = None
    for j in sorted(cand_s, key=lambda q: -len(s_st[q]['ids']))[:3]:
        n_s = len(s_st[j]['ids'])
        if n_s < max(200, 0.5 * n_d) or len(s_st[j]['tris']) < 100:
            continue
        tris = np.asarray(s_st[j]['tris'], dtype=np.int64)
        pts, dist, _ti = closest_point_on_tris(Qd, PS[:, :3], tris)
        med = float(np.median(dist)) / SNORM
        if best is None or med < best[0]:
            best = (med, j, pts, dist, n_s)
    if best is None:
        return None
    med, j, pts, dist, n_s = best
    if med > 0.06:                      # hindi parehong ulo/frame - huwag manghula
        return None
    sids = s_st[j]['ids']

    # ---- (v52) UV-SPACE MATCH (default kapag may UV ang dalawang mesh) -------------------------------------------------
    if meth in ('auto', 'uv') and uv_s is not None and uv_d is not None:
        try:
            tris_s = np.asarray(s_st[j]['tris'], dtype=np.int64)
            Pu, inside, _t = uv_surface_map(uv_d[ids_d], Qd, uv_s, PS[:, :3], tris_s)
            du = np.linalg.norm(Pu - Qd, axis=1)
            medu = float(np.median(du)) / SNORM
            # tama lang kung halos lahat ng UV ng target ay nasa loob ng UV coverage ng 2K14 at hindi malayo ang resulta
            if inside.mean() >= 0.75 and medu <= 0.06:
                ok = inside | (du <= _SKIN_PROJ['uv_max'] * SNORM)
                _, nn = _cKDTree(PS[sids, :3]).query(Pu)
                return {'j': j, 'Q': Pu, 'ok': ok, 'near': sids[nn], 'med': medu, 'n_s': n_s, 'n_d': n_d,
                        'p95': float(np.percentile(du, 95)) / SNORM, 'smooth': 0, 'method': 'uv',
                        'inside': float(inside.mean()), 'n_out': int((~inside).sum())}
            print(f"  BABALA (v52): hindi tugma ang UV ng balat ({100 * inside.mean():.0f}% sa loob ng UV ng 2K14, median na layo {medu:.3f}) - "
                  f"ginamit ang nearest-point projection (v51).")
        except Exception as e:
            print(f"  BABALA (v52): UV match {type(e).__name__}: {e} - ginamit ang nearest-point projection (v51).")
    if meth == 'uv':
        return None

    ok = dist <= _SKIN_PROJ['max'] * SNORM
    if ok.mean() < 0.6:
        return None
    # (v51) Ang hilaw na nearest-point ay dumudulas (tangential) sa mga baluktot na bahagi -> ~3% ng triangles ang nababaligtad at
    # may gusot na edge. Pinapakinis ang DISPLACEMENT FIELD sa mesh graph. (--skin-proj-smooth 0 = hilaw)
    _, nn = _cKDTree(PS[sids, :3]).query(pts)
    Q = pts.copy()
    it = int(_SKIN_PROJ.get('smooth', 8))
    if it > 0:
        E = np.array(sorted(d_st[skin_k]['edges']), dtype=np.int64).reshape(-1, 2)
        Ea = E[ok[E[:, 0]] & ok[E[:, 1]]]
        deg = np.bincount(Ea.ravel(), minlength=n_d)
        has = deg > 0
        D = np.where(ok[:, None], pts - Qd, 0.0)
        for _ in range(it):
            S = np.zeros_like(D)
            np.add.at(S, Ea[:, 0], D[Ea[:, 1]])
            np.add.at(S, Ea[:, 1], D[Ea[:, 0]])
            avg = D.copy()
            avg[has] = S[has] / deg[has, None]
            D = np.where(ok[:, None], D + 0.5 * (avg - D), D)
        Q = Qd + D
    return {'j': j, 'Q': Q, 'ok': ok, 'near': sids[nn], 'med': med, 'n_s': n_s, 'n_d': n_d,
            'p95': float(np.percentile(dist, 95)) / SNORM, 'smooth': it, 'method': 'nearest'}


def match_structure(s_st, d_st, PS, PD, skip_s, skip_d, hair_pairs, thr, min_jac=0.5):
    cand_d = [k for k in range(len(d_st)) if k not in skip_d]
    cand_s = [j for j in range(len(s_st)) if j not in skip_s]
    skin_k = max(cand_d, key=lambda k: len(d_st[k]['ids']))
    best = None
    for j in cand_s:
        if len(s_st[j]['ids']) != len(d_st[skin_k]['ids']):
            continue
        jac = edge_jaccard(s_st[j]['edges'], d_st[skin_k]['edges'])
        if best is None or jac > best[0]:
            best = (jac, j)
    pj = None
    if best is None or best[0] < min_jac:
        pj = _skin_surface_fallback(s_st, d_st, PS, PD, cand_s, skin_k) if _cKDTree is not None else None
        if pj is None:
            raise SystemExit(f"Walang katumbas ang balat (submesh {skin_k}, {len(d_st[skin_k]['ids'])} verts) sa 2K14 - "
                             f"ibang head template ito. Ipadala ang file para ma-check.")
    if pj is not None:                                   # (v51) iba ang topology - surface projection
        skin_j = pj['j']
        d_st[skin_k]['proj_new'], d_st[skin_k]['proj_ok'], d_st[skin_k]['proj_src'] = pj['Q'], pj['ok'], pj['near']
        d_st[skin_k]['proj_info'] = pj
        _ok = pj['ok']
        skin_pts = PD[d_st[skin_k]['ids'], :3][_ok].copy()
        skin_disp = (pj['Q'] - PD[d_st[skin_k]['ids'], :3])[_ok]
        pairs = [(skin_k, skin_j, 0.0, 0.0)]
        if pj.get('method') == 'uv':
            print(f"  BALAT (v52): iba ang topology ng balat ng 2K14 ({pj['n_s']} verts, submesh {skin_j}) kaysa sa target ({pj['n_d']} verts) - "
                  f"ginamit ang UV-SPACE MATCH (bawat vertex ng target ay inilagay sa 3D na punto ng 2K14 na may PAREHONG UV, kaya tama ang texture at hugis): "
                  f"{100 * pj['inside']:.0f}% ng UV ay nasa loob ng UV ng 2K14, {pj['n_out']} vertex (butas ng mata/bibig) ay pinakamalapit sa UV space; "
                  f"median na layo {pj['med']:.4f}, p95 {pj['p95']:.4f} ng laki ng model; {int((~_ok).sum())} vertex na masyadong malayo ang susunod na lang sa katabi.")
        else:
            print(f"  BALAT (v51): iba ang topology ng balat ng 2K14 ({pj['n_s']} verts, submesh {skin_j}) kaysa sa target ({pj['n_d']} verts) - "
                  f"ginamit ang SURFACE PROJECTION (pinakamalapit na punto sa balat ng 2K14): median na layo {pj['med']:.4f}, p95 {pj['p95']:.4f} ng laki ng model; "
                  f"{int((~_ok).sum())} vertex na masyadong malayo (> {_SKIN_PROJ['max']}) ang susunod na lang sa katabi; pinakinis ang displacement ({pj['smooth']} iteration).")
    else:
        skin_j = best[1]
        skin_pts = PD[d_st[skin_k]['ids'], :3].copy()
        skin_disp = PS[s_st[skin_j]['ids'], :3] - skin_pts
        pairs = [(skin_k, skin_j, best[0], 0.0)]
    cands, notes = [], {}
    for k in cand_d:
        if k == skin_k:
            continue
        for j in cand_s:
            if j == skin_j or len(s_st[j]['ids']) != len(d_st[k]['ids']):
                continue
            jac = edge_jaccard(s_st[j]['edges'], d_st[k]['edges'])
            if jac < min_jac:
                continue
            cands.append((pair_residual(s_st[j]['ids'], d_st[k]['ids'], PS, PD, skin_pts, skin_disp), k, j, jac))
    cands.sort()
    used_k, used_s = {skin_k}, {skin_j}
    for res, k, j, jac in cands:
        if k in used_k or j in used_s:
            continue
        if res > thr:
            notes.setdefault(k, f"pareho ang topology pero iba ang kahulugan/lokasyon (residual {res:.3f} > {thr})")
            continue
        pairs.append((k, j, jac, res))
        used_k.add(k)
        used_s.add(j)
    for k in cand_d:
        if k not in used_k and k not in notes:
            notes[k] = "walang katumbas sa 2K14 (iba ang bilang ng vertex/topology)"
    hps = []
    if hair_pairs:
        for hk, sk in hair_pairs:
            hp = None
            if len(d_st[hk]['ids']) == len(s_st[sk]['ids']):
                jac = edge_jaccard(s_st[sk]['edges'], d_st[hk]['edges'])
                if jac >= min_jac:
                    res = pair_residual(s_st[sk]['ids'], d_st[hk]['ids'], PS, PD, skin_pts, skin_disp)
                    if res <= thr:
                        hp = (hk, sk, jac, res)
            hps.append(hp)
    return pairs, skin_k, skin_j, notes, hps


def _parse_idx_list(s):
    """'12' -> [12]; '12,9' -> [12, 9] (para sa --hair-sub/--src-hair-sub na maramihan, hal.
    ulong buhok + balbas/bigote bilang hiwalay na 'hair-like' na submesh)."""
    return [int(x) for x in str(s).split(',') if x.strip() != '']


def _src_has_no_hair(s_st, d_st):
    """(v38) True kung ang 2K14 ay WALANG hair submesh (kalbo / walang buhok na mesh).
    Dati: ang 'hair' ng 2K14 ay laging ang HULING submesh. Pero ang kalbong 2K14 ay may isang submesh na kulang
    (hal. 12 vs 13 ng target) - kaya ang huling submesh nito ay hindi buhok kundi kilay/pilikmata (31 verts,
    36 tris), at ang script ay pinapalitan ang buong hair ng target ng 36 triangle na iyon (+ maling UV/texture).
    Pamantayan: mas kaunti ang submesh ng 2K14 kaysa sa target AT ang huling submesh ng 2K14 ay may halos
    parehong bilang ng vertex/triangle sa submesh ng target na may PAREHONG slot (ibig sabihin ito ang slot na iyon,
    hindi hair)."""
    ns, nd = len(s_st), len(d_st)
    if ns >= nd or ns < 9:
        return False
    k = ns - 1
    vs, vd = len(s_st[k]['ids']), len(d_st[k]['ids'])
    ts, td = len(s_st[k]['tris']), len(d_st[k]['tris'])
    return vd > 0 and abs(vs - vd) <= 0.15 * vd and abs(ts - td) <= 0.15 * max(td, 1)


# ============================================================================
# v40: HAIR GROW - PALAWAKIN ang hair slot ng 2K20 kapag HINDI KASYA ang hair ng 2K14 (hal. png2k14.iff / MikelBrown-type
# na may HD braids: 20,432 verts / 17,252 tris laban sa 954 verts / 2,232 idx ng default na 2K20).
# DATI: tinatanggal ang 97.8% ng triangles para kumasya (unique-coverage fit) -> halos kalbo ang lumalabas, at ang mga
#       nakalawit na braids ay nawawala (ang natitira ay mukhang cornrows lang na nakapinta sa anit).
# NGAYON: ang BUONG hair mesh ng 2K14 ay isinusulat sa BAGONG, MAS MALAKING vertex/index buffers (hindi na kailangang kumasya
#       sa lumang slot). Ginagawa ito sa dulo (pagkatapos ng buong convert at VERIFY), kaya walang nababago sa gawi ng mga
#       file na gumagana na (kasya ang hair = walang grow):
#   seg0: ang bagong position array (8 B/vertex) at stream C (float32/vertex, 'vertex shade' - kinukuha sa stream B ng 2K14)
#         ay idinadagdag sa DULO ng seg0; ang self-relative pointer sa descriptor ay inuulit (field+ptr-1 = address).
#   seg1: ang bagong index buffer + stream A (28 B/vertex) ay inilalagay sa dulo ng pre-pool region (bago ang texture pool),
#         at ang texture pool ay inililipat nang sunod (V_t, tier table, 'vend' sa header - kapareho ng upres machinery).
#   descriptor: n, 8n, 28n, 4n, mga pointer, index total + pointer, at ang hair record (count, count-2, vcount, tri-count).
#   Ang lo-mesh (bench / malayuang view) ay HINDI ginagalaw - nananatili ang fit-version nito.
# Kapag pumalya ang anumang hakbang o hindi tugma ang layout, HINDI ginagalaw ang file (ang compact na output ang gagamitin).
# ============================================================================
_FIT_FAST = {'on': False, 'units': 5000}      # (v41) single-pass fit para sa napakalaking hair; naka-on lang kapag may HAIR GROW
_GROW_MIN_LOST = 0.03          # auto: mag-grow lang kapag >= 3% ng NAKIKITANG buhok ang mawawala sa pag-fit sa lumang slot


def _k14_stream_b(seg0):
    """(v40) Stream B ng 2K14 (float32 bawat vertex, 'vertex shade' 0.19..1.0) mula sa mesh descriptor ng seg0.
    Layout (na-verify sa png2k14.iff): [n, 3, 13, 13, X, 1, 1, 8, 8n, pos_ptr, ... 7, 1, 28, 28n, A_ptr, ... 1, 1, 4, 4n, B_ptr]
    (B_ptr ay self-relative: address ng field + (v-1)). Returns float32 array (n) o None kung hindi makumpirma."""
    try:
        w = np.frombuffer(bytes(seg0[:len(seg0) // 4 * 4]), '<u4')
        hits = []
        for i in np.flatnonzero((w[:-60] > 100) & (w[:-60] < 400000)):
            i = int(i)
            n = int(w[i])
            if i + 46 >= len(w):
                continue
            if (w[i + 5] == 1 and w[i + 6] == 1 and w[i + 7] == 8 and int(w[i + 8]) == 8 * n and int(w[i + 26]) == 28 * n
                    and int(w[i + 43]) == 4 and int(w[i + 44]) == 4 * n and (int(w[i + 45]) & 1)):
                hits.append(i)
        if len(hits) != 1:
            return None
        i = hits[0]
        n = int(w[i])
        ab = (i + 45) * 4 + int(w[i + 45]) - 1
        if ab < 0 or ab + 4 * n > len(seg0):
            return None
        B = np.frombuffer(bytes(seg0[ab:ab + 4 * n]), '<f4').copy()
        if not np.isfinite(B).all() or B.min() < -0.01 or B.max() > 4.0:
            return None
        return B
    except Exception:
        return None


def build_hair_grow_request(s0, s1, PS, t, s_tab, sk, r, s_n):
    """(v40) Ang BUONG hair ng 2K14 (walang budget limit; collapsed/zero-area lang ang tinatanggal) bilang data para sa
    hair_grow_apply(): position (SNORM16x4, w = handedness), stream A (28 B), stream C (float32) at ang index strip (lokal)."""
    s_off, s_is, s_ic = s_tab[sk]
    s_idx = np.frombuffer(bytes(s1[s_is * 2:(s_is + s_ic) * 2]), '<u2').astype(np.int64)
    P_int = np.round(PS[:, :3] + t)
    c = compact_hair_strip(s_idx, P_int)
    if c is not None:
        rows, strip = np.asarray(c['rows'], np.int64), np.asarray(c['strip_local'], np.int64)
    else:
        rows = np.unique(s_idx)
        remap = np.full(int(rows.max()) + 1, -1, np.int64)
        remap[rows] = np.arange(len(rows))
        strip = remap[s_idx]
    n_tris = len(strip_to_tris(strip))
    if n_tris < 20 or len(rows) < 3:
        return None
    sa = int(r['sa'])
    SA_all = np.frombuffer(bytes(s1[sa:sa + 28 * s_n]), '<i2').reshape(s_n, 14)
    SA = SA_all[rows].copy()
    sign = np.where(SA[:, 7] >= 0, 32767, -32767)
    SA[:, 7] = int(r['newA'][0, 7])                         # tangent.w ng 2K20 (0), tulad ng in-place remodel
    P = np.zeros((len(rows), 4), '<i2')
    P[:, :3] = np.clip(np.round(PS[rows, :3] + t), -32768, 32767)
    P[:, 3] = sign
    B = _k14_stream_b(s0)
    if B is not None and int(rows.max()) < len(B):
        C = np.clip(B[rows], 0.0, 1.0).astype('<f4')
        c_src = 'stream B ng 2K14'
    else:
        C = np.ones(len(rows), '<f4')
        c_src = 'default 1.0 (hindi mahanap ang stream B ng 2K14)'
    return {'pos': P, 'A': SA.astype('<i2'), 'C': C, 'strip': strip, 'n_tris': n_tris, 'c_src': c_src,
            'rows': rows, 'sk': sk}


def _grow_locate(s0, s1, tab, d_n):
    """(v40) Hanapin ang mesh descriptor ng 2K20 sa seg0 (n, 8n, 28n, 4n + mga pointer) at ang index descriptor
    [129, 0, total, 0, ptr, 0]. Returns dict o raise RuntimeError."""
    w = np.frombuffer(bytes(s0[:len(s0) // 4 * 4]), '<u4')
    hits = []
    for i in np.flatnonzero(w[:-40] == d_n):
        i = int(i)
        if (w[i + 11] == 8 and int(w[i + 12]) == 8 * d_n and w[i + 19] == 28 and int(w[i + 20]) == 28 * d_n
                and w[i + 27] == 4 and int(w[i + 28]) == 4 * d_n and (int(w[i + 13]) & 1) and (int(w[i + 21]) & 1)
                and (int(w[i + 29]) & 1)):
            hits.append(i)
    if len(hits) != 1:
        raise RuntimeError(f"{len(hits)} ang nahanap na mesh descriptor (inaasahan: 1) - ibang layout ang target")
    i = hits[0]
    H = max(s_ + c_ for _, s_, c_ in tab)
    jh = []
    for j in range(0, min(len(w) - 6, 0x2000 // 4)):
        if int(w[j]) == 129 and int(w[j + 1]) == 0 and int(w[j + 2]) == H and int(w[j + 3]) == 0 \
                and (int(w[j + 4]) & 1) and int(w[j + 5]) == 0:
            jh.append(j)
    if len(jh) != 1:
        raise RuntimeError(f"{len(jh)} ang nahanap na index descriptor (inaasahan: 1)")
    j = jh[0]
    return {'i': i, 'j': j, 'pos_abs': (i + 13) * 4 + int(w[i + 13]) - 1, 'a_abs': int(w[i + 21]) - 1,
            'c_abs': (i + 29) * 4 + int(w[i + 29]) - 1, 'idx_abs': int(w[j + 4]) - 1, 'H': H}


def _up_hdr_ok(raw):
    """(v40) Header lang ng upres_check (tier table, V_t, raw-size/vend field) - walang mip-error check."""
    hs_, ch_, _e, E_, dims_ = _up_read_tex(raw)
    s1_ = ch_[1]['data']
    V_ = {t: E_[t]['seg1off'] for t in _UP_ORDER}
    v0_ = V_['diffuse']
    vv_, vend_ = _up_virtual_offsets(v0_, dims_)
    _l, tot_ = _up_layout(dims_)
    return bool(_up_tier_entries(V_, v0_, dims_) == _up_read_pairs(raw[:hs_]) and vv_ == V_
                and tot_ == len(s1_) - v0_ and struct.unpack_from('<Q', raw, 120)[0] == vend_)


def hair_grow_apply(raw, req, log=print):
    """(v40) Isulat ang BUONG hair ng 2K14 (req) sa bagong, mas malaking buffers ng 2K20 .iff (bytes) at ibalik ang bagong bytes.
    Raises RuntimeError kapag hindi tugma ang layout o pumalya ang verify - ang caller ang bahalang magpanatili ng lumang output."""
    hs, chunks, end, E, dims = _up_read_tex(raw)                 # kailangan: kilalang texture-pool layout (para sa header)
    s0, s1 = bytearray(chunks[0]['data']), bytearray(chunks[1]['data'])
    v0 = E['diffuse']['seg1off']
    V_old, vend_old = _up_virtual_offsets(v0, dims)
    _lay, pool = _up_layout(dims)
    if (v0 + pool != len(s1) or {k: E[k]['seg1off'] for k in _UP_ORDER} != V_old
            or struct.unpack_from('<Q', raw, 120)[0] != vend_old
            or _up_tier_entries(V_old, v0, dims) != _up_read_pairs(raw[:hs])):
        raise RuntimeError("hindi tugma ang header/texture-pool layout sa inaasahan (hindi kilalang 2K20 template)")
    tab = find_hi_table(s0)
    hk = len(tab) - 1
    rec_off, h_start, h_cnt = tab[hk]
    d_vs, d_vc = _u32(s0, rec_off + 16), _u32(s0, rec_off + 20)
    d_n = d_vs + d_vc
    loc = _grow_locate(s0, s1, tab, d_n)
    i, j, H = loc['i'], loc['j'], loc['H']
    if h_start + h_cnt != H:
        raise RuntimeError("ang hair ay hindi ang huling bahagi ng index buffer")
    P_old = np.frombuffer(bytes(s0[loc['pos_abs']:loc['pos_abs'] + 8 * d_n]), '<i2').reshape(d_n, 4)
    C_old = np.frombuffer(bytes(s0[loc['c_abs']:loc['c_abs'] + 4 * d_n]), '<f4')
    A_old = np.frombuffer(bytes(s1[loc['a_abs']:loc['a_abs'] + 28 * d_n]), '<i2').reshape(d_n, 14)
    I_old = np.frombuffer(bytes(s1[loc['idx_abs']:loc['idx_abs'] + 2 * H]), '<u2')
    if int(I_old.max()) >= d_n or (P_old[:d_vs, 3] == 32767).mean() < 0.5:
        raise RuntimeError("hindi kapani-paniwala ang nabasang lumang buffers (maling pointer?)")
    hv = len(req['pos'])
    n_new = d_vs + hv
    strip = np.asarray(req['strip'], np.int64) + d_vs
    H_new = h_start + len(strip)
    new_tris = len(strip_to_tris(strip))
    if n_new >= 65535 or new_tris >= 65536 or int(strip.max()) >= n_new:
        raise RuntimeError(f"lampas sa limit: {n_new} verts / {new_tris} tris (max 65534 verts, 65535 tris bawat submesh)")
    # ---- mga bagong array: ulo (hindi ginagalaw) + BUONG hair
    P_new = np.concatenate([P_old[:d_vs], req['pos']]).astype('<i2')
    C_new = np.concatenate([C_old[:d_vs], req['C']]).astype('<f4')
    A_new = np.concatenate([A_old[:d_vs], req['A']]).astype('<i2')
    I_new = np.concatenate([I_old[:h_start].astype(np.int64), strip]).astype('<u2')
    # ---- seg0: idagdag sa DULO (walang nalilipat)
    s0_len_old = len(s0)
    pos_abs = (len(s0) + 15) // 16 * 16
    s0.extend(b'\x00' * (pos_abs - len(s0)))
    s0.extend(P_new.tobytes())
    c_abs = (len(s0) + 15) // 16 * 16
    s0.extend(b'\x00' * (c_abs - len(s0)))
    s0.extend(C_new.tobytes())
    s0.extend(b'\x00' * ((16 - len(s0) % 16) % 16))
    # ---- seg1: bagong index buffer + stream A sa dulo ng pre-pool region (bago ang texture pool); ililipat ang pool
    idx_abs = v0
    a_abs = idx_abs + (I_new.nbytes + 15) // 16 * 16
    blob = bytearray(I_new.tobytes())
    blob.extend(b'\x00' * (a_abs - idx_abs - len(blob)))
    blob.extend(A_new.tobytes())
    blob.extend(b'\x00' * ((16 - len(blob) % 16) % 16))
    delta = len(blob)
    s1_new = bytearray(s1[:v0]) + blob + bytearray(s1[v0:])
    v0_new = v0 + delta
    # ---- descriptor patches (seg0)
    def W(off, val):
        struct.pack_into('<I', s0, off, int(val))
    W(i * 4, n_new)
    W((i + 12) * 4, 8 * n_new)
    W((i + 13) * 4, pos_abs - (i + 13) * 4 + 1)
    W((i + 20) * 4, 28 * n_new)
    W((i + 21) * 4, a_abs + 1)
    W((i + 28) * 4, 4 * n_new)
    W((i + 29) * 4, c_abs - (i + 29) * 4 + 1)
    W((j + 2) * 4, H_new)
    W((j + 4) * 4, idx_abs + 1)
    # ---- hair record sa submesh table: count, count-2, vcount, tri-count
    old_tris = len(strip_to_tris(I_old[h_start:H]))
    W(rec_off + 4, len(strip))
    W(rec_off + 8, len(strip) - 2)
    W(rec_off + 20, hv)
    cur = _u32(s0, rec_off + 52)
    if cur == (old_tris << 16):
        W(rec_off + 52, new_tris << 16)
    else:
        raise RuntimeError(f"hindi inaasahan ang tri-count field sa record+52 ({cur:#x} != {old_tris << 16:#x})")
    d_st = [sub_struct(s1, (t_[1], t_[2])) for t_ in tab]       # (lumang idx buffer sa seg1+0.., hindi pa nagagalaw)
    td = find_tri_descriptor_table(s0, [len(x['tris']) for x in d_st], tab[0][0], loc['pos_abs'])
    if td is not None:
        addr = td[0] + td[1] * hk
        if (_u32(s0, addr) & 0xFFFF) == old_tris:
            W(addr, (_u32(s0, addr) & 0xFFFF0000) | new_tris)
        else:
            raise RuntimeError("hindi tugma ang tri-count sa descriptor table")
    else:
        log("  BABALA hair-grow: hindi nahanap ang tri-count descriptor table (record+52 lang ang na-update).")
    # ---- header: seg0 size, texture seg1off, tier table, vend
    hdr = bytearray(raw)
    if struct.unpack_from('<Q', hdr, 64)[0] == s0_len_old:
        struct.pack_into('<Q', hdr, 64, len(s0))
    else:
        log("  BABALA hair-grow: hindi tugma ang seg0-size field sa header (offset 64) - hindi ginalaw.")
    V_new = {k: V_old[k] + delta for k in _UP_ORDER}
    for k in _UP_ORDER:
        struct.pack_into('<Q', hdr, E[k]['hdr_off'] + 24, V_new[k])
    for q, (A_, B_) in enumerate(_up_tier_entries(V_new, v0_new, dims)):
        struct.pack_into('<QQ', hdr, _UP_TIER_OFF + 16 * q, A_, B_)
    struct.pack_into('<Q', hdr, 120, vend_old + delta)
    chunks[0]['data'], chunks[0]['modified'] = s0, True
    chunks[1]['data'], chunks[1]['modified'] = s1_new, True
    out = rebuild_container(bytes(hdr), hs, chunks)
    # ---- VERIFY (muling basahin ang output at ikumpara sa hair ng 2K14)
    if not _up_hdr_ok(out):
        raise RuntimeError("hindi pumasa ang header/texture-pool check pagkatapos ng grow")
    h2, ch2, end2 = read_container(out)
    if struct.unpack('>I', out[8:12])[0] != end2:
        raise RuntimeError("mali ang end field ng header")
    t0, t1 = ch2[0]['data'], ch2[1]['data']
    tab2 = find_hi_table(t0)
    if len(tab2) != len(tab) or [(a, b) for _, a, b in tab2[:-1]] != [(a, b) for _, a, b in tab[:-1]] \
            or tab2[-1][1] != h_start or tab2[-1][2] != len(strip):
        raise RuntimeError("hindi tugma ang submesh table pagkatapos ng grow")
    loc2 = _grow_locate(t0, t1, tab2, n_new)
    if (loc2['pos_abs'], loc2['c_abs'], loc2['a_abs'], loc2['idx_abs']) != (pos_abs, c_abs, a_abs, idx_abs):
        raise RuntimeError("hindi tugma ang mga pointer pagkatapos ng grow")
    Pn = np.frombuffer(bytes(t0[pos_abs:pos_abs + 8 * n_new]), '<i2').reshape(n_new, 4)
    An = np.frombuffer(bytes(t1[a_abs:a_abs + 28 * n_new]), '<i2').reshape(n_new, 14)
    In = np.frombuffer(bytes(t1[idx_abs:idx_abs + 2 * H_new]), '<u2').astype(np.int64)
    if not (np.array_equal(Pn[:d_vs], P_old[:d_vs]) and np.array_equal(An[:d_vs], A_old[:d_vs])
            and np.array_equal(In[:h_start], I_old[:h_start])):
        raise RuntimeError("nagbago ang bahagi ng ulo (hindi dapat)")
    want = sorted(tuple(sorted(map(tuple, req['pos'][list(tr), :3].astype(np.int64).tolist())))
                  for tr in strip_to_tris(req['strip']))
    got = sorted(tuple(sorted(map(tuple, Pn[list(tr), :3].astype(np.int64).tolist())))
                 for tr in strip_to_tris(In[h_start:]))
    if want != got:
        raise RuntimeError("hindi tugma ang geometry ng hair pagkatapos ng grow")
    if not (np.array_equal(An[d_vs:], req['A']) and np.array_equal(Pn[d_vs:], req['pos'])):
        raise RuntimeError("hindi tugma ang stream A/position ng hair pagkatapos ng grow")
    # ang texture pool ay dapat KAPAREHO ng dati (inilipat lang)
    if bytes(t1[v0_new:]) != bytes(s1[v0:]):
        raise RuntimeError("nagbago ang texture pool")
    log(f"  hair GROW: hair slot {d_vc} verts / {h_cnt} idx -> {hv} verts / {len(strip)} idx ({old_tris} -> {new_tris} tris); "
        f"mesh {d_n} -> {n_new} verts. stream C: {req.get('c_src', '?')}.")
    log(f"             seg0 +{len(s0) - s0_len_old} B (pos @{pos_abs:#x}, C @{c_abs:#x}), seg1 +{delta} B (idx @{idx_abs:#x}, A @{a_abs:#x}); "
        f"texture pool inilipat ng +{delta:#x}. Hindi ginalaw ang lo-mesh.")
    return out


def transfer_shape(s0, s1, d0, d1, args):
    _FIT_FAST['on'] = getattr(args, 'hair_grow', 'auto') != 'off'
    _SKIN_PROJ['mode'] = 'off' if getattr(args, 'skin_proj', 'auto') == 'off' else 'auto'
    _SKIN_PROJ['max'] = float(getattr(args, 'skin_proj_max', 0.035))
    _SKIN_PROJ['smooth'] = int(getattr(args, 'skin_proj_smooth', 8))
    s_recs, d_recs = find_hi_chain(s0), find_hi_chain(d0)
    print(f"HiHead submeshes: 2K14={len(s_recs)}  target={len(d_recs)}")
    s_st = [sub_struct(s1, r) for r in s_recs]
    d_st = [sub_struct(d1, r) for r in d_recs]
    s_n = max(int(x['ids'].max()) for x in s_st) + 1
    d_n = max(int(x['ids'].max()) for x in d_st) + 1
    s_pos = args.src_pos if args.src_pos is not None else find_pos_array(s0, s_n)
    d_pos = args.dst_pos if args.dst_pos is not None else find_pos_array(d0, d_n)
    print(f"2K14 positions @ {s_pos:#x} ({s_n} verts) | target positions @ {d_pos:#x} ({d_n} verts)")
    PS, PD = read_pos(s0, s_pos, s_n), read_pos(d0, d_pos, d_n)
    old = PD.copy()

    hk_list = _parse_idx_list(args.hair_sub) if args.hair_sub is not None else [len(d_recs) - 1]
    sk_list = _parse_idx_list(args.src_hair_sub) if args.src_hair_sub is not None else [len(s_recs) - 1]
    use_hair = args.hair != 'off'
    if use_hair and len(hk_list) != len(sk_list):
        print("  hair: hindi tugma ang bilang ng --hair-sub at --src-hair-sub")
        use_hair = False
    if use_hair and not (all(0 <= hk < len(d_recs) for hk in hk_list) and
                          all(0 <= sk < len(s_recs) for sk in sk_list)):
        print("  hair: mali ang --hair-sub / --src-hair-sub")
        use_hair = False
    skip_d = set(hk_list) if use_hair else set()
    skip_s = set(sk_list) if use_hair else set()
    src_bald = False
    if use_hair and args.hair_sub is None and args.src_hair_sub is None and args.hair != 'force' \
            and _src_has_no_hair(s_st, d_st):
        # (v38) walang hair submesh ang 2K14: gumamit ng walang-laman na 'source hair' para dumaan sa kalbo (collapse) na landas
        src_bald = True
        print(f"  hair: WALANG hair submesh ang 2K14 ({len(s_recs)} submesh vs {len(d_recs)} ng target; ang huling submesh nito, "
              f"{len(s_recs) - 1}, ay kapareho ng slot {len(s_recs) - 1} ng target - kilay/pilikmata, hindi buhok) -> kalbo: "
              f"itatago ang hair ng target. (--hair-sub/--src-hair-sub para pilitin ang ibang pagpili.)")
        s_st.append({'ids': np.zeros(0, np.int64), 'tris': [], 'edges': set()})
        sk_list = [len(s_st) - 1]
        skip_s = {sk_list[0]}

    # (v52) UV ng dalawang mesh (stream A, cols 8/9) para sa UV-space na pagtutugma ng balat
    _SKIN_PROJ['method'] = 'auto' if getattr(args, 'skin_proj', 'auto') in ('auto', 'uv') else getattr(args, 'skin_proj', 'auto')
    if getattr(args, 'skin_proj', 'auto') == 'uv':
        _SKIN_PROJ['method'] = 'uv'
    elif getattr(args, 'skin_proj', 'auto') == 'nearest':
        _SKIN_PROJ['method'] = 'nearest'
    _SKIN_PROJ['uv_s'] = _SKIN_PROJ['uv_d'] = None
    try:
        _sa_o = find_stream_a_geo(s0, s1, verbose=False)
        _da_o = find_stream_a_geo(d0, d1, verbose=False)
        if _sa_o is not None and _da_o is not None:
            _As = np.frombuffer(bytes(s1[_sa_o + 12:_sa_o + 12 + 28 * s_n]), '<i2').reshape(s_n, 14)
            _Ad = np.frombuffer(bytes(d1[_da_o + 12:_da_o + 12 + 28 * d_n]), '<i2').reshape(d_n, 14)
            _SKIN_PROJ['uv_s'] = _As[:, 8:10].astype(np.float64) / 32767.0
            _SKIN_PROJ['uv_d'] = _Ad[:, 8:10].astype(np.float64) / 32767.0
    except Exception as e:
        print(f"  BABALA (v52): hindi nabasa ang UV: {type(e).__name__}: {e}")
    t = np.zeros(3)      # alignment: default wala (pareho ang coordinate frame ng 2K14 at 2K20)
    pairs, skin_k, skin_j, notes, hps = match_structure(
        s_st, d_st, PS, PD, skip_s, skip_d, list(zip(hk_list, sk_list)) if use_hair else None, args.thr)
    if args.align != 'none':
        sids, dids = s_st[skin_j]['ids'], d_st[skin_k]['ids']
        if d_st[skin_k].get('proj_new') is not None:           # (v51)
            _pk = d_st[skin_k]['proj_ok']
            med3 = np.median(PD[dids[_pk], :3] - d_st[skin_k]['proj_new'][_pk], axis=0)
        else:
            med3 = np.median(PD[dids, :3] - PS[sids, :3], axis=0)
        t = np.array([0, med3[1], 0]) if args.align == 'y' else med3
    print(f"align offset (fraction ng laki ng model): {np.round(t / SNORM, 5)}")
    hair_direct_flags = [(hp is not None and args.hair != 'force') for hp in hps] if use_hair else []
    for i, hp in enumerate(hps):
        if hair_direct_flags[i]:
            pairs.append(hp)

    weights = anchor_weights(d1, d_recs[skin_k], old, args.blend_hops, args.neck_frac)

    moved, pd_all, ps_all, tgt_all = {}, [], [], []
    for k, j, jac, res in pairs:
        ids_d, ids_s = d_st[k]['ids'], s_st[j]['ids']
        if d_st[k].get('proj_new') is not None:                # (v51) surface projection (iba ang topology)
            _pk = d_st[k]['proj_ok']
            ids_d, ids_s = ids_d[_pk], d_st[k]['proj_src'][_pk]
            new = d_st[k]['proj_new'][_pk] + t
        else:
            new = PS[ids_s, :3] + t
        w = np.array([weights.get(int(v), 1.0) for v in ids_d]) if k == skin_k else np.ones(len(ids_d))
        tgt_all.append(new)
        PD[ids_d, :3] = old[ids_d, :3] + w[:, None] * (new - old[ids_d, :3])
        for v in ids_d:
            moved[int(v)] = True
        pd_all.append(ids_d)
        ps_all.append(ids_s)

    # ---- ang mga hindi tugma: sumusunod sa galaw ng mga katabing tugmang vertex
    mv = np.array(sorted(moved), dtype=int)
    delta = PD[mv, :3] - old[mv, :3]
    followed = {}
    d_sets = [set(x['ids'].tolist()) for x in d_st]
    for v in sorted(set().union(*d_sets)):
        if v in moved or v >= d_n:
            continue
        d = np.linalg.norm(old[mv, :3] - old[v, :3], axis=1)
        nn = np.argsort(d)[:6]
        wgt = 1.0 / (d[nn] ** 2 + 1e-6)
        disp = (delta[nn] * wgt[:, None]).sum(0) / wgt.sum()
        dmin = d[nn[0]] / SNORM
        f = 1.0 if dmin <= args.follow_r0 else max(0.0, 1.0 - (dmin - args.follow_r0) / (args.follow_r1 - args.follow_r0))
        PD[v, :3] = old[v, :3] + f * disp
        followed[v] = f

    hair_modes = {}
    if use_hair:
        for i, (hk, sk) in enumerate(zip(hk_list, sk_list)):
            if hair_direct_flags[i]:
                continue
            hair_modes[hk] = reshape_hair(hk, sk, s_st, d_st, PS, PD, t, args,
                                           skin_ids_d=d_st[skin_k]['ids'])

    # ---- v24: HAIR REMODEL - palitan ang mismong hair mesh (position + stream A + index strip) ng hair ng 2K14
    out_pos = np.clip(np.round(PD), -32768, 32767).astype('<i2')
    out_pos[:, 3] = old[:, 3].astype('<i2')          # w flags ng target
    PD_fit = PD.copy()                               # reshape-fit na hair: para sa lo-mesh (bench) lang
    remodeled, rm_list = {}, []
    grow_req = None
    if use_hair and args.hair_mode == 'remodel':
        s_tab, d_tab = find_hi_table(s0), find_hi_table(d0)
        tri_desc = find_tri_descriptor_table(d0, [len(x['tris']) for x in d_st], d_tab[0][0], d_pos)
        for i, (hk, sk) in enumerate(zip(hk_list, sk_list)):
            if hair_direct_flags[i] or hair_modes.get(hk) == 'collapse':
                continue
            if sk >= len(s_tab):                 # (v38) walang totoong source hair (kalbo) - walang ire-remodel
                continue
            fit_ctx = {'enable': getattr(args, 'hair_fit', 'auto') == 'auto', 'lo_ic': getattr(args, '_lo_ic', None),
                       'alpha_fn': getattr(args, '_k14_alpha_fn', None), 'tri_desc': tri_desc}
            r = remodel_hair(s0, s1, d0, d1, PS, out_pos, t, hk, sk, s_tab, d_tab, s_st, d_st, s_n, d_n, d_pos,
                             fit_ctx=fit_ctx)
            if r is not None:
                remodeled[hk] = r
                rm_list.append(r)
                # ---- v40: HAIR GROW - kapag marami ang nawawalang nakikitang buhok sa pag-fit sa lumang slot
                _gm = getattr(args, 'hair_grow', 'auto')
                if (_gm != 'off' and len(hk_list) == 1 and grow_req is None
                        and (_gm == 'force' or (r.get('compact') and float(r.get('lost', 0.0)) >= _GROW_MIN_LOST))):
                    try:
                        grow_req = build_hair_grow_request(s0, s1, PS, t, s_tab, sk, r, s_n)
                    except Exception as e:
                        print(f"  BABALA hair GROW: {type(e).__name__}: {e} - hindi magro-grow.")
                        grow_req = None
                    if grow_req is not None:
                        print(f"  hair GROW: kulang ang slot ng target (nawawalang nakikitang buhok {100.0 * float(r.get('lost', 0.0)):.1f}%) -> "
                              f"ang BUONG hair ng 2K14 ({len(grow_req['pos'])} verts / {grow_req['n_tris']} tris) ay isusulat sa bagong, mas "
                              f"malaking buffers sa dulo ng convert. (--hair-grow off para patayin.)")

    # ---- v29: BROW CARDS. Ang brow/lash cards ng 2K20 (submesh 8..hair-1) ay sumasampol sa hair atlas ng target. Kapag ang
    # hair atlas ay napalitan ng hair texture ng 2K14 (remodel), ang UV ng brow cards ay babagsak sa maling bahagi ng
    # atlas -> halos mawawala ang kilay. Sa 2K14 mismo, ang mga submesh na ito ay COLLAPSED (point) at ang kilay ay
    # PINTA sa diffuse. Kaya: itago (collapse) ang brow cards ng target na collapsed sa 2K14, at huwag nang nipisan
    # ang pinta na kilay sa diffuse.
    brow_hidden, brow_remodel, overflow_kbs = [], [], []
    brow_mode = getattr(args, 'brow_cards', 'auto')
    if (use_hair and remodeled and brow_mode in ('auto', 'hide')
            and getattr(args, 'hair_tex', None) in (None, 'src', 'dds')):
        # ---- v33: HAIR OVERFLOW. Kapag KULANG ang vertex/index budget ng hair submesh, dati ay TINATANGGAL ang ilang
        # triangle (kahit pinakamaliit ang epekto, may nakikitang bahagi pa ring nawawala -> \"guhit/butas\" sa buhok sa harap,
        # gilid o taas, depende sa player). Ang brow/lash cards ng target ay gumagamit ng PAREHONG hair atlas at hindi
        # ginagamit kapag collapsed sila sa 2K14 - kaya doon inilalagay ang mga triangle na hindi kasya sa hair submesh.
        if getattr(args, 'hair_overflow', 'auto') == 'auto' and grow_req is None:
            for hk_, r_ in list(remodeled.items()):
                if not r_.get('compact') or r_.get('keep_win') is None:
                    continue
                sk_ = r_['sk']
                s_idx_ = np.frombuffer(bytes(s1[s_tab[sk_][1] * 2:(s_tab[sk_][1] + s_tab[sk_][2]) * 2]), '<u2').astype(np.int64)
                remaining = _hair_base_ok(s_idx_, np.round(PS[:, :3] + t)) & ~np.asarray(r_['keep_win'], dtype=bool)
                n_miss0 = int(remaining.sum())
                if n_miss0 == 0:
                    continue
                if float(r_.get('lost', 0.0)) < 0.002:
                    print(f"  hair OVERFLOW: hindi kailangan - ang {n_miss0} tinanggal na triangle ng submesh {hk_} ay halos walang epekto "
                          f"(nawalang nakikitang buhok {100.0 * float(r_.get('lost', 0.0)):.2f}% < 0.2%), kaya hindi ginalaw ang brow cards.")
                    continue
                cand = []
                for kb in range(8, min(hk_list)):
                    if (kb >= len(s_st) or kb >= len(d_st) or len(d_st[kb]['ids']) == 0 or len(s_st[kb]['ids']) == 0
                            or kb in overflow_kbs):
                        continue
                    if float(np.ptp(PS[s_st[kb]['ids'], :3], axis=0).max()) < 0.006 * SNORM or brow_mode == 'hide':
                        cand.append(kb)
                cand.sort(key=lambda q: -_u32(d0, d_tab[q][0] + 20))
                for kb in cand:
                    if not remaining.any():
                        break
                    rb = remodel_hair(s0, s1, d0, d1, PS, out_pos, t, kb, sk_, s_tab, d_tab, s_st, d_st, s_n, d_n, d_pos,
                                      fit_ctx={'enable': True, 'lo_ic': None, 'tri_desc': tri_desc,
                                               'alpha_fn': getattr(args, '_k14_alpha_fn', None)}, only_win=remaining)
                    if rb is None:
                        continue
                    brow_remodel.append(rb)
                    overflow_kbs.append(kb)
                    remaining &= ~np.asarray(rb['keep_win'], dtype=bool)
                print(f"  hair OVERFLOW: {n_miss0} nakikitang triangle ng hair submesh {hk_} na hindi kasya ay inilagay sa brow/lash-card "
                      f"submesh {overflow_kbs} (parehong hair atlas) -> natitirang HINDI nailagay: {int(remaining.sum())} "
                      f"(0 = walang nawawalang buhok sa himesh). --hair-overflow off para patayin.")
        for kb in range(8, min(hk_list)):
            if kb in overflow_kbs:
                continue
            if kb >= len(s_st) or kb >= len(d_st) or len(d_st[kb]['ids']) == 0 or len(s_st[kb]['ids']) == 0:
                continue
            sP = PS[s_st[kb]['ids'], :3]
            collapsed = float(np.ptp(sP, axis=0).max()) < 0.006 * SNORM
            if not (collapsed or brow_mode == 'hide'):
                # may TOTOONG brow cards ang 2K14 (hindi collapsed): i-REMODEL din ang mga ito (2K14 UV + atlas ng 2K14)
                rb = remodel_hair(s0, s1, d0, d1, PS, out_pos, t, kb, kb, s_tab, d_tab, s_st, d_st, s_n, d_n, d_pos,
                                  fit_ctx={'enable': True, 'lo_ic': None, 'tri_desc': tri_desc,
                                           'alpha_fn': getattr(args, '_k14_alpha_fn', None)})
                if rb is not None:
                    brow_remodel.append(rb)
                    print(f"  kilay: na-REMODEL ang brow/lash cards (submesh {kb}) mula sa 2K14 (2K14 UV + atlas) - kapareho ng hair.")
                    continue
                collapsed = True        # hindi kasya/hindi ma-remodel -> itago na lang para hindi magulo ang atlas
            if collapsed or brow_mode == 'hide':
                pt = np.round(sP.mean(axis=0) + t)
                out_pos[d_st[kb]['ids'], :3] = np.clip(pt, -32768, 32767).astype('<i2')
                brow_hidden.append(kb)
        if brow_hidden:
            print(f"  kilay: itinago ang brow/lash cards ng target (submesh {brow_hidden}) - collapsed din sila sa 2K14 at PINTA ang "
                  f"kilay sa diffuse (kasi napalitan ang hair atlas, hindi na tama ang UV ng cards). --brow-cards keep para ibalik.")

    mp = {k: (j, jac, res) for k, j, jac, res in pairs}
    for k in range(len(d_st)):
        nv = len(d_st[k]['ids'])
        if k in mp:
            j, jac, res = mp[k]
            what = f"LILIPAT  (2K14 submesh {j}, topology {jac:.2f}, residual {res:.3f})"
            if d_st[k].get('proj_new') is not None:
                what = (f"LILIPAT sa SURFACE ng 2K14 submesh {j} ({d_st[k]['proj_info']['n_s']} verts; iba ang topology) - "
                        f"{int(d_st[k]['proj_ok'].sum())}/{nv} vertex ang naka-project")
            if k == skin_k:
                what += "  <- BALAT (mukha)"
            if use_hair and k in hk_list and hair_direct_flags[hk_list.index(k)]:
                what += "  <- HAIR (parehong hairstyle)"
        elif k in remodeled:
            what = "HAIR REMODEL (PINALITAN ng eksaktong hair mesh ng 2K14)"
        elif use_hair and k in hk_list and hair_modes.get(k) == 'fit':
            what = "HAIR RESHAPE (na-fit sa hair ng 2K14)"
        elif use_hair and k in hk_list and hair_modes.get(k) == 'collapse':
            what = "HAIR itinago (walang buhok ang 2K14)"
        else:
            fs = [followed[int(v)] for v in d_st[k]['ids'] if int(v) in followed]
            why = notes.get(k, "")
            what = (("SUMUSUNOD sa katabing vertex (avg follow %.2f)" % np.mean(fs)) if fs else "iniwan") + (f"  [{why}]" if why else "")
        print(f"  submesh {k:2d}: {nv:4d} verts  -> {what}")

    nrm_ranges = []
    if getattr(args, 'normals', 'auto') != 'keep':
        try:
            da_true = find_stream_a_geo(d0, d1, verbose=False) + 12      # d0 ay may lumang posisyon pa dito (para sa pag-align)
            rn = recompute_face_normals(d1, da_true, out_pos, d_st, skin_k, d_n)
            if rn is not None:
                nrm_ranges.append((da_true, da_true + 28 * d_n))
                print(f"  normals: {rn[0]} vertex ng mukha ang kinuwenta ulit mula sa bagong hugis (median na pagbabago ng normal {rn[1]:.1f} deg) "
                      f"- para tama ang liwanag sa labi/ilong. --normals keep para hindi galawin.")
        except Exception as e:
            print(f"  BABALA normals: {type(e).__name__}: {e} - hindi na-update ang normals.")
    d0[d_pos:d_pos + d_n * 8] = out_pos.tobytes()
    pd_ids = np.concatenate(pd_all)
    ps_ids = np.concatenate(ps_all)
    print(f"nailipat: {len(pd_ids)} vertices | sumunod: {len(followed)} vertices")
    return {'d_pos': d_pos, 'd_n': d_n, 'PS': PS, 'old': old, 't': t, 'pd': pd_ids, 'ps': ps_ids,
            'pd_tgt': np.concatenate(tgt_all, axis=0),
            'lo_pos': PD_fit, 'remodel': rm_list, 'hair_grow': grow_req, 'hair_collapsed': bool(src_bald or 'collapse' in hair_modes.values()), 'seg1_modified': bool(rm_list) or bool(brow_remodel) or bool(nrm_ranges),
            'brow_hidden': brow_hidden + overflow_kbs, 'brow_remodel': brow_remodel, 'nrm_ranges': nrm_ranges,
            'seg0_ranges': [rg for r in rm_list + brow_remodel for rg in r['seg0_ranges']],
            'seg1_ranges': [rg for r in rm_list + brow_remodel for rg in r['seg1_ranges']] + nrm_ranges}


# ============================================================================
# Texture: 2K14 diffuse -> 2K20 ETC2
# ============================================================================
K14_DIFFUSE_HASH = bytes.fromhex('6a482dae6990365c')     # resource hash ng diffuse sa header ng 2K14
K14_DIFFUSE_TAIL = 5592432                               # last-resort fallback: distansya mula dulo ng
                                                          # seg1, ipinapalagay 2048x2048 (calibrated lang
                                                          # sa laki ng isang HD file - gamitin lamang kapag
                                                          # talagang wala sa resource table, hal. sira/
                                                          # ibang-format na file)


def locate_k14_diffuse(src_raw, hdr_size, s0, s1, manual, tex_list=None):
    """Ibinabalik ang (offset, width, height, paglalarawan, fmt) ng 2K14 diffuse (resource 6a482dae).
    v18 FIX: gamit na ang resource table (list_k14_textures) para makuha ang TUNAY na w/h.
    v22 FIX: kasama na ngayon ang FORMAT ('DXT5' | 'DXT1' | 'BGRA') mula sa descriptor. Dati ay lagi
    itong ipinapalagay na DXT5, kaya ang mga 2K14 file na may uncompressed A8R8G8B8 (BGRA) na diffuse
    ay nade-decode bilang DXT5 = NOISE sa game. Tinatanggap na rin ang non-power-of-2 na laki (hal. 600x600).
    Kapag talagang hindi mahanap, hindi na tahimik na gumagamit ng maling 'dulo ng seg1' na hula na
    nagbibigay ng negatibong offset - malinaw na error na ang ibibigay, kasama ang listahan ng nakita."""
    skipped = []
    tex = tex_list if tex_list is not None else list_k14_textures(src_raw, hdr_size, s0, len(s1), skipped, seg1=s1)
    by_hash = [t for t in tex if t['name'] == '6a482dae']
    if manual is not None:
        if by_hash:
            return manual, by_hash[0]['w'], by_hash[0]['h'], "manual, --k14-diffuse-off", by_hash[0]['fmt']
        return manual, 2048, 2048, ("manual, --k14-diffuse-off (hindi nahanap sa resource table - "
                                     "ipinapalagay 2048x2048 DXT5)"), 'DXT5'
    if by_hash:
        t = by_hash[0]
        return t['off'], t['w'], t['h'], "resource 6a482dae sa resource table ng 2K14", t['fmt']
    hdr = src_raw[:hdr_size]
    p = hdr.find(K14_DIFFUSE_HASH)
    if p >= 0 and p + 20 <= len(hdr):
        off1 = struct.unpack_from('<I', hdr, p + 16)[0]
        if off1 + 2048 * 2048 <= len(s1):
            return off1, 2048, 2048, "header hash (walang descriptor, ipinapalagay 2048x2048 DXT5)", 'DXT5'
    fb = len(s1) - K14_DIFFUSE_TAIL
    if fb >= 0 and fb + 2048 * 2048 <= len(s1):
        return fb, 2048, 2048, "dulo ng seg1 (fallback, ipinapalagay 2048x2048 DXT5)", 'DXT5'
    lines = "\n".join(f"    nakita: {t['name']} {t['w']}x{t['h']} {t['fmt']} @seg1+{t['off']:#x}" for t in tex)
    lines += "".join(f"\n    itinapon: {x}" for x in skipped)
    raise SystemExit("HINDI mahanap ang diffuse (resource 6a482dae) ng 2K14 file na ito, at walang ligtas na "
                     "fallback.\n" + lines + "\n  Ipadala ang file para masuri, o gamitin ang --k14-diffuse-off.")


def decode_dxt5_rgb(data, w, h, chunk_rows=16):
    """DXT5 -> RGB (top mip lang). Chunked para hindi malaki ang memory.
    v22: gumagana na rin sa w/h na hindi power-of-2 / hindi multiple ng 4 (ceil ng blocks, tapos crop)."""
    bw, bh = (w + 3) // 4, (h + 3) // 4
    need = bw * bh * 16
    if len(data) < need:
        raise SystemExit(f"Kulang ang DXT5 data: kailangan {need}, meron {len(data)}")
    arr = np.frombuffer(bytes(data[:need]), np.uint8).reshape(bh, bw, 16)
    out = np.zeros((bh * 4, bw * 4, 3), np.uint8)
    for r0 in range(0, bh, chunk_rows):
        blk = arr[r0:r0 + chunk_rows, :, 8:16].reshape(-1, 8)
        c0 = blk[:, 0].astype(np.uint32) | (blk[:, 1].astype(np.uint32) << 8)
        c1 = blk[:, 2].astype(np.uint32) | (blk[:, 3].astype(np.uint32) << 8)
        idx = (blk[:, 4].astype(np.uint32) | (blk[:, 5].astype(np.uint32) << 8) |
               (blk[:, 6].astype(np.uint32) << 16) | (blk[:, 7].astype(np.uint32) << 24))

        def un(c):
            r, g, b = (c >> 11) & 31, (c >> 5) & 63, c & 31
            return np.stack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)], 1).astype(np.int16)
        C0, C1 = un(c0), un(c1)
        pal = np.zeros((len(blk), 4, 3), np.int16)
        pal[:, 0], pal[:, 1] = C0, C1
        four = (c0 > c1)[:, None]
        pal[:, 2] = np.where(four, (2 * C0 + C1) // 3, (C0 + C1) // 2)
        pal[:, 3] = np.where(four, (C0 + 2 * C1) // 3, 0)
        sel = np.stack([(idx >> (2 * p)) & 3 for p in range(16)], 1).astype(np.int64)
        px = np.take_along_axis(pal, sel[:, :, None].repeat(3, 2), axis=1)
        rows = min(chunk_rows, bh - r0)
        px = px.reshape(rows, bw, 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(rows * 4, bw * 4, 3)
        out[r0 * 4:r0 * 4 + rows * 4] = px.astype(np.uint8)
    return np.ascontiguousarray(out[:h, :w])


def decode_dxt5_alpha(data, w, h, chunk_rows=16):
    """DXT5 alpha (top mip lang) -> HxW uint8. Ang alpha block ay ang unang 8 bytes ng bawat 16-byte block:
    a0, a1, 16 x 3-bit index (row-major, little-endian). Ito ang hair/brow/beard alpha ng 2K14."""
    bw, bh = (w + 3) // 4, (h + 3) // 4
    need = bw * bh * 16
    if len(data) < need:
        raise SystemExit(f"Kulang ang DXT5 data: kailangan {need}, meron {len(data)}")
    arr = np.frombuffer(bytes(data[:need]), np.uint8).reshape(bh, bw, 16)
    out = np.zeros((bh * 4, bw * 4), np.uint8)
    for r0 in range(0, bh, chunk_rows):
        blk = arr[r0:r0 + chunk_rows, :, 0:8].reshape(-1, 8)
        a0 = blk[:, 0].astype(np.int32)
        a1 = blk[:, 1].astype(np.int32)
        bits = np.zeros(len(blk), np.uint64)
        for i in range(6):
            bits |= blk[:, 2 + i].astype(np.uint64) << np.uint64(8 * i)
        gt = a0 > a1
        pal = np.zeros((len(blk), 8), np.int32)
        pal[:, 0], pal[:, 1] = a0, a1
        for j in range(6):                                   # a0 > a1: 6 na interpolated (1/7 hakbang)
            v8 = ((6 - j) * a0 + (1 + j) * a1) // 7
            v6 = ((4 - j) * a0 + (1 + j) * a1) // 5 if j < 4 else (0 if j == 4 else 255)
            pal[:, 2 + j] = np.where(gt, v8, v6)
        sel = np.stack([(bits >> np.uint64(3 * p)) & np.uint64(7) for p in range(16)], 1).astype(np.int64)
        px = np.take_along_axis(pal, sel, axis=1)
        rows = min(chunk_rows, bh - r0)
        px = px.reshape(rows, bw, 4, 4).transpose(0, 2, 1, 3).reshape(rows * 4, bw * 4)
        out[r0 * 4:r0 * 4 + rows * 4] = px.astype(np.uint8)
    return np.ascontiguousarray(out[:h, :w])


# --- brow thinning (fixed ang UV layout ng mukha kaya constant ang lugar ng kilay sa atlas)
BROW_BOXES = ((0.320, 0.475), (0.525, 0.680))
BROW_Y = (0.295, 0.368)


def _box_blur(a, r):
    if r <= 0:
        return a
    out = a.astype(np.float64)
    for axis in (0, 1):
        pad = [(0, 0)] * out.ndim
        pad[axis] = (r + 1, r)
        cs = np.cumsum(np.pad(out, pad, mode='edge'), axis=axis)
        n = out.shape[axis]
        out = (np.take(cs, np.arange(2 * r + 1, 2 * r + 1 + n), axis=axis) -
               np.take(cs, np.arange(0, n), axis=axis)) / (2 * r + 1)
    return out


def _erode(mask, k, kx=0):
    m = mask.astype(np.int32)
    for axis, kk in ((0, k), (1, kx)):
        if kk <= 0:
            continue
        pad = [(0, 0)] * m.ndim
        pad[axis] = (kk + 1, kk)
        cs = np.cumsum(np.pad(m, pad, mode='edge'), axis=axis)
        n = m.shape[axis]
        cnt = np.take(cs, np.arange(2 * kk + 1, 2 * kk + 1 + n), axis=axis) - np.take(cs, np.arange(0, n), axis=axis)
        m = (cnt == 2 * kk + 1).astype(np.int32)
    return m.astype(bool)


def repair_brow_alpha(rgb, alpha, base_alpha=None, log=print):
    """(v42) AYOS NG ALPHA NG KILAY. Sa 2K20, ang ALPHA ng diffuse ang may hugis ng kilay (alpha 0 sa mga guhit ng kilay, 255 sa balat;
    tingnan ang default na 2K20 template). Maraming 2K14 diffuse (hal. png2k14, png2k14-2) ang PINTA lang ang kilay sa RGB at FLAT 255
    ang alpha sa lugar ng kilay (ang alpha ay para lang sa hairline/balbas) - kapag eksaktong kinopya ang alpha na iyon, nawawala ang
    hugis ng kilay sa alpha ng 2K20 -> NAWAWALA/PUTOL ANG KILAY sa game. Gayundin, kapag walang silbi ang alpha ng 2K14 at iniwan ang alpha ng
    target, ang kilay sa alpha ay galing sa template at hindi tugma sa pintang kilay ng 2K14.
    FIX (generic - walang file/offset na naka-hardcode): para sa BAWAT kilay (kaliwa/kanan) sa mga BROW_BOXES ng 2K14 face UV:
      * kung may pinta na madilim na kilay (>= 2% ng zone ay madilim kumpara sa balat) AT ang alpha ng 2K14 ay WALANG hugis ng kilay
        doon (< 1% ng zone ang alpha < 128), gagawa ng alpha mula sa DILIM ng pinta: alpha = 255 * (1 - bigat), malambot ang gilid;
      * kung may hugis na ng kilay ang alpha ng 2K14 (hal. png2k14-1), HINDI ginagalaw (eksaktong kopya, gaya ng dati).
    Ang alpha lang sa loob ng zone ang naaapektuhan (hindi ang hairline/balbas). alpha=None -> base_alpha (alpha ng target, na-upscale)
    ang pinagbabatayan. Returns (bagong_alpha o None kung walang binago, [(side, skin_lum, paint, alpha_cov, ginawa)])."""
    H, W = rgb.shape[:2]
    lum = (rgb.astype(np.float32) * np.array([0.299, 0.587, 0.114], np.float32)).sum(2)
    base = alpha if alpha is not None else base_alpha
    out = None if base is None else np.array(base, np.uint8, copy=True)
    info, changed = [], False
    for side, (fx0, fx1) in zip(('kaliwa', 'kanan'), BROW_BOXES):
        y0, y1 = int((BROW_Y[0] - 0.010) * H), int(BROW_Y[1] * H)
        x0, x1 = int((fx0 - 0.020) * W), int((fx1 + 0.020) * W)
        if y1 - y0 < 4 or x1 - x0 < 4:
            continue
        z = lum[y0:y1, x0:x1]
        up = lum[int(0.205 * H):y0, x0:x1]
        skin = float(np.percentile(np.concatenate([up.ravel(), z.ravel()]), 75))
        w = np.clip((0.82 * skin - z) / max(0.32 * skin, 1.0), 0.0, 1.0)
        paint = float((w > 0.5).mean())
        a_cov = float((alpha[y0:y1, x0:x1] < 128).mean()) if alpha is not None else None
        do = paint >= 0.02 and (a_cov is None or a_cov < 0.01) and out is not None
        if do:
            newz = np.round(255.0 * (1.0 - w)).astype(np.uint8)
            if alpha is not None:
                out[y0:y1, x0:x1] = np.minimum(out[y0:y1, x0:x1], newz)
            else:
                out[y0:y1, x0:x1] = newz                      # alpha ng target: hindi tugma ang hugis ng kilay - palitan sa zone
            changed = True
        info.append((side, round(skin), round(paint, 3), None if a_cov is None else round(a_cov, 3), bool(do)))
    return (out if changed else None), info


def _box_down_f(a, size):
    """HxW float -> size x size float32 (area/BOX average; eksaktong block average kapag divisible)."""
    a = np.asarray(a, dtype=np.float32)
    h, w = a.shape
    if h % size == 0 and w % size == 0:
        return a.reshape(size, h // size, size, w // size).mean((1, 3)).astype(np.float32)
    from PIL import Image
    return np.asarray(Image.fromarray(a, 'F').resize((size, size), Image.Resampling.BOX), dtype=np.float32)


def _brow_rows(cov, W, H, fx0, fx1):
    """(v43) Hanapin ang TUNAY na hanay (rows) ng kilay para sa isang kilay mula sa row-profile ng dilim ng alpha (cov = 1 - alpha/255).
    May dalawang 'lambak' ang profile: sa pagitan ng hairline at kilay (itaas) at sa pagitan ng kilay at ng guhit ng mata (ibaba).
    Doon puputulin ang window para HINDI mahalo ang hairline o ang eyeliner/pilikmata sa kilay. Kapag hindi malinaw ang mga lambak,
    gagamitin ang karaniwang hanay (0.310..0.358 ng taas, kalibrado sa fixed na UV layout ng mukha)."""
    x0, x1 = int((fx0 - 0.020) * W), int((fx1 + 0.020) * W)
    prof = cov[:, x0:x1].sum(1).astype(np.float64)
    k = max(3, int(0.004 * H)) | 1
    ps = np.convolve(prof, np.ones(k) / k, mode='same')

    def amin(a, b):
        r0, r1 = int(a * H), int(b * H)
        return r0 + int(np.argmin(ps[r0:r1]))
    yt, yb = amin(0.290, 0.335), amin(0.345, 0.372)
    ok = False
    if yb - yt > 0.015 * H:
        peak = float(ps[yt:yb].max())
        ok = peak > 0 and ps[yt] < 0.6 * peak and ps[yb] < 0.6 * peak
    if not ok:
        yt, yb = int(0.310 * H), int(0.358 * H)
    return x0, x1, yt, min(H, yb + max(1, int(0.002 * H)))


def brow_coverage_map(alpha, log=print):
    """(v43) AYOS NG ALPHA NG KILAY, bahagi 2: ang PAGLIIT ng alpha. Ang kilay sa alpha ng 2K14 ay MANIPIS (mga 8 px ang kapal @2048 = ~1 px
    @256). Kapag BOX-downsample sa 256/128/64, ang manipis na guhit ay nagiging malabong kulay-abo (alpha ~150-220 imbes na ~0) kaya NAWAWALA
    ang kilay sa game (ang template ng 2K20 ay may ~3 px na kapal na alpha 0). Ang function na ito ay kumukuha lang ng COVERAGE MAP
    (HxW float32, 0..1; 1 = guhit ng kilay) ng kilay sa buong-resolution na alpha, sa loob lang ng window ng kilay. Ang aktuwal na pagpapatingkad
    ay ginagawa sa bawat output size ng brow_alpha_boost(). Returns (cov_full o None, info)."""
    if alpha is None:
        return None, []
    H, W = alpha.shape
    cov = np.clip((1.0 - alpha.astype(np.float32) / 255.0 - 0.06) / 0.94, 0.0, 1.0)      # ignorahin ang napakahinang alpha (ingay)
    out = np.zeros((H, W), np.float32)
    info, any_ = [], False
    for side, (fx0, fx1) in zip(('kaliwa', 'kanan'), BROW_BOXES):
        x0, x1, yt, yb = _brow_rows(cov, W, H, fx0, fx1)
        if yb - yt < 4 or x1 - x0 < 4:
            continue
        sub = cov[yt:yb, x0:x1]
        frac = float((sub > 0.3).mean())
        if frac < 0.0015:
            info.append((side, frac, yt / H, yb / H, 'walang kilay sa alpha'))
            continue
        if frac > 0.30:                                          # sobrang daming madilim = buhok (mababang hairline), hindi kilay
            info.append((side, frac, yt / H, yb / H, 'sobrang dami (buhok?) - hindi ginalaw'))
            continue
        n = yb - yt
        ramp = max(2.0, 0.003 * H)
        i = np.arange(n, dtype=np.float32)
        taper = np.clip(np.minimum(i, n - 1 - i) / ramp, 0.0, 1.0)[:, None]
        out[yt:yb, x0:x1] = sub * taper
        info.append((side, frac, yt / H, yb / H, 'OK'))
        any_ = True
    return (out if any_ else None), info


def brow_alpha_boost(arr_a, cov_full, size, gain=3.2, return_cov=False):
    """(v43) Palakasin ang alpha ng kilay sa isang output size (size x size uint8 na alpha, galing sa BOX-downsample).
    1) c = area-coverage ng kilay sa size na ito;  2) c1 = clip(c * G): G = gain * 256/size (mas malakas sa mas maliit na mapa dahil
    mas manipis ang guhit doon; 1.0 ang minimum kaya hindi nababago ang HD 1024);  3) 'halo' na 50% sa paligid ng guhit (radius = size/256 px,
    min 1) para umabot sa ~3 px na kapal (tulad ng template ng 2K20).  alpha_bago = min(alpha, 255 * (1 - c2)) - nagdidilim lang, hindi
    nagpapaputi, at walang epekto sa labas ng window ng kilay."""
    if cov_full is None or gain <= 0:
        return (arr_a, None) if return_cov else arr_a
    from PIL import Image, ImageFilter
    c = _box_down_f(cov_full, size)
    if float(c.max()) < 0.02:
        return (arr_a, None) if return_cov else arr_a
    G = max(1.0, float(gain) * 256.0 / size)
    c1 = np.clip(c * G, 0.0, 1.0)
    r = max(1, int(round(size / 256.0)))
    mx = np.asarray(Image.fromarray(np.round(c1 * 255.0).astype(np.uint8), 'L').filter(ImageFilter.MaxFilter(2 * r + 1)), np.float32) / 255.0
    c2 = np.maximum(c1, 0.5 * mx)
    new = np.round(255.0 * (1.0 - c2)).astype(np.uint8)
    out = np.minimum(np.asarray(arr_a, np.uint8), new)
    return (out, c2.astype(np.float32)) if return_cov else out


def brow_color_from_src(rgb_full, cov_full, thr=0.5):
    """(v44) Ang TUNAY na kulay ng guhit ng kilay (RGB, float) mula sa ORIHINAL na full-res 2K14 diffuse, sa mga pixel na mataas ang
    coverage ng kilay (cov_full). None kung walang mahanap."""
    if rgb_full is None or cov_full is None or rgb_full.shape[:2] != cov_full.shape[:2]:
        return None
    for t in (thr, 0.3, 0.15):
        m = cov_full > t
        if int(m.sum()) >= 200:
            return rgb_full[m].astype(np.float64).mean(0)
    return None


def brow_rgb_boost(arr_rgb, c2, brow_col, strength=0.9):
    """(v44) Idiin ang RGB ng diffuse papunta sa kulay ng kilay gamit ang PAREHONG coverage (c2, 0..1) na ginamit sa alpha ng kilay, para
    magtugma ang RGB at alpha (alpha 0 = walang tint sa game, kaya ang RGB mismo ang makikita). Nagdidilim lang, hindi nagpapaputi."""
    if c2 is None or brow_col is None or strength <= 0:
        return arr_rgb
    a = np.asarray(arr_rgb, np.float32)
    m = np.clip(np.asarray(c2, np.float32) * float(strength), 0.0, 1.0)[..., None]
    blend = a * (1.0 - m) + np.asarray(brow_col, np.float32)[None, None, :] * m
    w = np.array([0.299, 0.587, 0.114], np.float32)
    use = ((blend * w).sum(2) < (a * w).sum(2))[..., None]
    return np.clip(np.round(np.where(use, blend, a)), 0, 255).astype(np.uint8)


def thin_brows(rgb, k, lighten, keep_frac=0.6, log=print):
    """(v44) ADAPTIVE: ang erosion k (px @2048) ay binabawasan hanggang manatili ang hindi bababa sa keep_frac ng mask ng kilay.
    Dati (k=12 palagi) ay nabubura ang manipis na kilay (hal. png2k14: 11% lang ng mask ng kanang kilay ang natira)."""
    if k <= 0 and lighten <= 0:
        return rgb
    H, W = rgb.shape[:2]
    y0, y1 = int(BROW_Y[0] * H), int(BROW_Y[1] * H)
    for fx0, fx1 in BROW_BOXES:
        x0, x1 = int(fx0 * W), int(fx1 * W)
        reg = rgb[y0:y1, x0:x1].astype(np.float64)
        luma = reg @ np.array([0.299, 0.587, 0.114])
        mask = luma < np.percentile(luma, 85) * 0.75
        if mask.sum() < 50:
            continue
        core, kk = mask, 0
        if k > 0:
            kk = int(k)
            while kk > 0:
                core = _erode(mask, kk, max(1, kk // 3))
                if core.sum() >= keep_frac * mask.sum():
                    break
                kk -= 1
            if kk <= 0:
                core, kk = mask, 0
            if kk != k:
                try:
                    log(f"  kilay (v44): thin {k} -> {kk} px @{W} ang ginamit (para hindi mabura ang manipis na kilay; "
                        f"natira {100.0 * core.sum() / max(1, mask.sum()):.0f}% ng mask)")
                except Exception:
                    pass
        removed = mask & ~core
        keep = (~mask).astype(np.float64)
        num = _box_blur(reg * keep[..., None], 40)
        den = _box_blur(keep, 40)[..., None]
        fallback = reg[~mask].mean(0) if (~mask).any() else reg.mean((0, 1))
        skin = np.where(den > 1e-3, num / np.maximum(den, 1e-3), fallback)
        soft = np.clip(_box_blur(removed.astype(np.float64), 5), 0, 1)[..., None]
        out = reg * (1 - soft) + skin * soft
        if lighten > 0:
            m2 = np.clip(_box_blur(core.astype(np.float64), 4), 0, 1)[..., None] * lighten
            out = out * (1 - m2) + skin * m2
        rgb[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)
    return rgb



GAME_LOD2_LAYOUT = (32, 4, 0)      # (roll, kaliwang kalahati pababa, kanang kalahati pababa) - ayon sa orihinal na Test/use


def apply_lod2_layout(arr, roll, dy_left, dy_right):
    """Ayusin ang lod2 diffuse (HxWx3) sa layout ng laro:
    1) roll ng `roll` px pahalang, 2) ibaba ng `dy_left`/`dy_right` px ang kaliwa/kanang kalahati
    (ang nabakanteng itaas na rows ay pinupunan ng edge)."""
    a = np.roll(arr, roll, axis=1) if roll else arr.copy()
    h, w = a.shape[:2]
    half = w // 2
    out = a.copy()
    for x0, x1, dy in ((0, half, dy_left), (half, w, dy_right)):
        if dy > 0:
            seg = a[:, x0:x1]
            out[dy:, x0:x1] = seg[:h - dy]
            out[:dy, x0:x1] = seg[0]
    return out


def detect_lod2_layout(d1, maps, hi_name='diffuse', lod2_name='lod2_diffuse'):
    """Alamin ang layout ng lod2 (diffuse o material) ng ORIHINAL na target kumpara sa hi.
    Returns ((roll, dy_left, dy_right), error_best, error_aligned)."""
    from PIL import Image
    o, w, h, f = maps[hi_name]
    o2, w2, h2, f2 = maps[lod2_name]
    hi = _decode(bytes(d1[o:]), w, h, f)
    l2 = _decode(bytes(d1[o2:]), w2, h2, f2).astype(np.float64)
    hi64 = np.asarray(Image.fromarray(hi).resize((w2, h2), Image.Resampling.BOX), dtype=np.float64)
    half = w2 // 2

    def half_err(a, x0, x1, dy):
        rows = slice(dy, h2)
        return np.abs(np.roll(a, dy, axis=0)[rows, x0:x1] - l2[rows, x0:x1]).mean()
    best = None
    for r in range(w2):
        a = np.roll(hi64, r, axis=1)
        el = min((half_err(a, 0, half, dy), dy) for dy in range(0, 9))
        er = min((half_err(a, half, w2, dy), dy) for dy in range(0, 9))
        tot = el[0] + er[0]
        if best is None or tot < best[0]:
            best = (tot, r, el[1], er[1])
    aligned = half_err(hi64, 0, half, 0) + half_err(hi64, half, w2, 0)
    return (best[1], best[2], best[3]), best[0] / 2, aligned / 2


# --- HAIR TEXTURE (hairmask): retone sa kulay ng buhok ng 2K14
HAIR_REGIONS = ((0.02, 0.16, 0.08, 0.92),      # (y0, y1, x0, x1) ng 2K14 diffuse: itaas na banda (anit)
                (0.10, 0.32, 0.02, 0.14),      # kaliwang gilid ng buhok
                (0.10, 0.32, 0.86, 0.98))      # kanang gilid ng buhok


def hair_color_from_diffuse(rgb):
    """Median ng bawat rehiyon ng buhok; kinukuha ang pinakamaliwanag bawat channel (ang itaas na banda ay
    minsan sobrang dilim dahil anino ng ugat, kaya hindi ito dapat mag-isa ang batayan)."""
    H, W = rgb.shape[:2]
    meds = []
    for y0, y1, x0, x1 in HAIR_REGIONS:
        reg = rgb[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].reshape(-1, 3).astype(np.float64)
        meds.append(np.median(reg, axis=0))
    return np.max(np.array(meds), axis=0)


def retone_hairmask(rgba, mu_s, min_alpha=128):
    """Ang RGB ng hairmask ay sinusukat (median ng opaque na pixel) at iginagain papunta sa kulay ng 2K14 hair.
    Relatibo ang gain kaya nananatili ang contrast ng mga hibla. Ang alpha ay hindi ginagalaw."""
    a = rgba[..., 3]
    sel = a >= min_alpha
    if int(sel.sum()) < 50:
        return None
    rgb = rgba[..., :3].astype(np.float64)
    mu_t = np.maximum(np.median(rgb[sel], axis=0), 4.0)
    out = rgb * (np.asarray(mu_s, dtype=np.float64) / mu_t)
    knee = 200.0                                        # malambot na compress ng highlights (blond/gray)
    hi = out > knee
    out[hi] = knee + (255.0 - knee) * (1.0 - np.exp(-(out[hi] - knee) / (255.0 - knee)))
    out[a < 8] = np.asarray(mu_s, dtype=np.float64)     # transparent: solidong kulay ng buhok (walang halo)
    res = rgba.copy()
    res[..., :3] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return res


def _gauss_blur(a, r):
    """Separable gaussian (numpy lang) para sa HxW o HxWxC float array."""
    a = np.asarray(a, dtype=np.float32)
    k = max(1, int(np.ceil(r * 3)))
    x = np.arange(-k, k + 1, dtype=np.float32)
    g = np.exp(-x * x / (2.0 * r * r))
    g /= g.sum()
    pad = [(k, k), (k, k)] + [(0, 0)] * (a.ndim - 2)
    p = np.pad(a, pad, mode='edge')
    t = sum(g[i] * p[i:i + a.shape[0], :] for i in range(2 * k + 1))
    return sum(g[i] * t[:, i:i + a.shape[1]] for i in range(2 * k + 1))


def beard_coverage(alpha_full, size):
    """v21: 0..1 na 'gaano karaming buhok/balbas' bawat pixel ng size x size, mula sa alpha ng 2K14 diffuse
    (0 = buhok, 255 = balat). Area average ng (1 - alpha/255)."""
    a = 255 - np.asarray(alpha_full, dtype=np.float32)
    h, w = a.shape
    if h % size == 0 and w % size == 0:
        f = a.reshape(size, h // size, size, w // size).mean((1, 3)) / 255.0
    else:                                            # v22: hal. 600x600 -> 256 (hindi divisible)
        from PIL import Image
        f = np.asarray(Image.fromarray(a, 'F').resize((size, size), Image.Resampling.BOX), dtype=np.float32) / 255.0
    return np.clip(f, 0.0, 1.0)


def beard_enhance(arr, cov, gain=1.2, radius=1.0):
    """v21: BALBAS NA HINDI MUKHANG CLAY. Ang BOX resize 2048->256 ay inaaverage ang bawat 8x8 kaya nawawala ang
    contrast ng mga hibla (kulot/abuhing buhok) at nagiging makinis na maitim na 'putik'. Dito, sa loob LAMANG ng
    balbas (cov), ibinabalik ang lokal na contrast (unsharp mask) para lumitaw ulit ang mga hibla. Ang balat sa
    labas ng balbas ay hindi ginagalaw."""
    f = arr.astype(np.float32)
    hp = f - _gauss_blur(f, radius)
    w = np.clip(np.asarray(cov, dtype=np.float32) * 2.0, 0.0, 1.0)[..., None]
    return np.clip(np.round(f + gain * hp * w), 0, 255).astype(np.uint8)


def beard_relief_normal(xy256, rgb256, cov, strength=6.0, radius=2.0):
    """v21: dagdagan ng relief ng mga hibla ang normal map (256x256, X=ch0, Y=ch1) sa loob ng balbas lang.
    Height = high-pass ng luminance ng (beard-enhanced) diffuse; Sobel -> (dx,dy) na idinadagdag sa umiiral na
    normal (unit vector space), saka ni-renormalize. Kung walang ganito, halos flat ang normal ng balbas
    (dahil sa random na sign ng gradient ng mga hibla kapag na-average) - iyon ang nagpaparamdam na plastik/clay."""
    lum = (rgb256.astype(np.float32) * np.array([0.299, 0.587, 0.114], np.float32)).sum(-1) / 255.0
    hp = lum - _gauss_blur(lum, radius)
    dx, dy = _sobel_gradient(hp.astype(np.float64))
    w = np.clip(np.asarray(cov, dtype=np.float32) * 2.0, 0.0, 1.0)
    nx = (xy256[..., 0].astype(np.float32) / 255.0 * 2 - 1) - dx.astype(np.float32) * strength * w
    ny = (xy256[..., 1].astype(np.float32) / 255.0 * 2 - 1) - dy.astype(np.float32) * strength * w
    mag = np.maximum(1.0, np.sqrt(nx * nx + ny * ny + 1e-6))
    nx, ny = nx / mag, ny / mag
    lim = 0.42                                          # max na tilt ng XY: iwas saturated na pula/berdeng specks
    m2 = np.sqrt(nx * nx + ny * ny + 1e-9)
    sc = np.minimum(1.0, lim / m2)
    nx, ny = nx * sc, ny * sc
    mag = 1.0
    out = xy256.copy()
    out[..., 0] = np.clip(np.round((nx / mag * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    out[..., 1] = np.clip(np.round((ny / mag * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    return out


K14_HAIRTEX_NAME = '51c65d83'      # 2K14: 1024x1024 A8R8G8B8 (8.8.8.8 ARGB 32bpp unsigned) hair/beard texture



def _k14_bad_pixel_masks(t, shape):
    """(v49) (lost, taint) na HxW bool mask ng top mip ng texture `t` ng 2K14 batay sa sirang bahagi ng seg1.
    lost = TUNAY na nawala (zero-filled); taint = nabasa pero umaasa sa nawalang data (magkaiba ang decode sa dalawang window)."""
    if not _K14_DAMAGED:
        return None
    h, w = shape[:2]
    off, fmt = t['off'], t['fmt']
    unit = 4 if fmt == 'BGRA' else 16
    need = _k14_need_bytes(fmt, w, h)
    if fmt == 'BGRA':
        gh, gw = h, w
    else:
        gh, gw = (h + 3) // 4, (w + 3) // 4
    lost = np.zeros(gh * gw, bool)
    taint = np.zeros(gh * gw, bool)
    for st, e, kd in _K14_DAMAGED:
        a, b = max(st, off), min(e, off + need)
        if b <= a:
            continue
        if kd == 'nawala':
            lost[(a - off) // unit:(b - off - 1) // unit + 1] = True
        elif _K14_TAINT_ARR[0] is None:                     # walang per-byte info: ituring na apektado ang buong range
            taint[(a - off) // unit:(b - off - 1) // unit + 1] = True
    arr = _K14_TAINT_ARR[0]
    if arr is not None and len(arr):
        sel = arr[(arr >= off) & (arr < off + need)] - off
        if len(sel):
            taint[np.unique(sel // unit)] = True
    lost, taint = lost.reshape(gh, gw), taint.reshape(gh, gw)
    if fmt != 'BGRA':
        lost = np.kron(lost, np.ones((4, 4), bool))[:h, :w]
        taint = np.kron(taint, np.ones((4, 4), bool))[:h, :w]
    return lost, (taint & ~lost)


def _k14_hair_footprint(good, alpha):
    """(v49) HxW bool mask ng UV na ginagamit ng HAIR mesh ng 2K14 (ang tunay na triangles lang, hindi ang collapsed), sa atlas.
    Ang V-flip ay pinipili gamit ang mga MAAASAHANG pixel lang (dapat tumama sa may alpha). Returns (mask, info) o (None, why)."""
    from PIL import Image, ImageDraw, ImageFilter
    ctx = _K14_REPAIR_CTX
    if not ctx:
        return None, 'walang mesh context'
    s0m, s1m, sk = ctx['s0m'], ctx['s1m'], ctx['sk']
    h, w = alpha.shape
    recs = find_hi_chain(s0m)
    st_all = [sub_struct(s1m, r) for r in recs]
    s_n = max(int(x['ids'].max()) for x in st_all) + 1
    PS = read_pos(s0m, find_pos_array(s0m, s_n), s_n)
    sa = find_stream_a_geo(s0m, s1m, verbose=False)
    if sa is None:
        return None, 'hindi mahanap ang stream A'
    SA = np.frombuffer(bytes(s1m[sa + 12:sa + 12 + 28 * s_n]), '<i2').reshape(s_n, 14)
    uv = SA[:, 8:10].astype(np.float64) / 32767.0
    P = np.round(PS[:, :3])
    tris = np.array(st_all[sk]['tris'], dtype=np.int64)
    if not len(tris):
        return None, 'walang triangle ang hair'
    area = 0.5 * np.linalg.norm(np.cross(P[tris[:, 1]] - P[tris[:, 0]], P[tris[:, 2]] - P[tris[:, 0]]), axis=1)
    tris = tris[area >= 25.0]                     # parehong threshold ng compact_hair_strip (ang collapsed ay hindi isinusulat)
    best = None
    for fv in (False, True):
        im = Image.new('L', (w, h), 0)
        dr = ImageDraw.Draw(im)
        for a, b, c in tris:
            pts = []
            for k in (a, b, c):
                x = uv[k, 0] * w
                y = uv[k, 1] * h
                pts.append((x, (h - 1 - y) if fv else y))
            dr.polygon(pts, fill=255)
        m = np.asarray(im) > 0
        gm = m & good
        score = float((alpha[gm] > 16).mean()) if gm.sum() >= 50 else -1.0
        if best is None or score > best[0]:
            best = (score, fv, m)
    m = np.asarray(Image.fromarray((best[2] * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    return m, {'flipv': best[1], 'score': best[0], 'tris': len(tris)}


def _repair_k14_hair(rgba, t):
    """(v49) AYUSIN ang sirang hair/beard texture ng 2K14 para magamit pa rin ang REMODEL (ang eksaktong hair mesh ng 2K14).
    * lost (zero-filled, tuluyang nawala): kinokopya ang detalye ng TUNAY na buhok (mirrored tiling ng isang maaasahang bloke; solid na kulay ng buhok kung wala) - SA LOOB LANG ng UV ng hair mesh
      (para hindi masira ang ibang gumagamit ng atlas, hal. brow/lash cards). Sa labas: transparent.
    * taint (nabasa pero hindi sigurado ang halaga): kinukuha ang pinakamalapit na MAAASAHANG pixel (ituloy ang hibla/alpha).
    Hindi ginagalaw ang mga maaasahang pixel."""
    masks = _k14_bad_pixel_masks(t, rgba.shape)
    if masks is None:
        return rgba
    lost, taint = masks
    bad = lost | taint
    if not bad.any():
        return rgba
    from scipy import ndimage as ndi
    good = ~bad
    h, w = lost.shape
    solid = good & (rgba[..., 3] >= 128)
    col = np.median(rgba[solid][:, :3], axis=0) if solid.sum() >= 64 else np.array([20., 18., 18.])
    out = rgba.copy()
    # (1) taint: nearest reliable pixel (RGB + alpha)
    if taint.any() and good.any():
        _, (iy, ix) = ndi.distance_transform_edt(~good, return_indices=True)
        out[taint] = rgba[iy[taint], ix[taint]]
    # (2) lost: solid sa loob ng footprint ng hair UV
    fp, info = None, None
    try:
        fp, info = _k14_hair_footprint(good, rgba[..., 3])
    except Exception as e:                      # hindi kailanman dahilan ng pagpalpak ng convert
        fp, info = None, f"{type(e).__name__}: {e}"
    if fp is None:
        fill = lost
        why = f"walang footprint ({info}) - lahat ng nawala ay pinuno"
    else:
        fill = lost & fp
        why = f"footprint ng hair UV: {int(fp.sum())} px, V-flip {info['flipv']}, {info['tris']} triangles"
    # donor block: pinakamalaking-detalyeng bloke ng TUNAY na buhok (maaasahan, siksik, madilim) -> mirrored tiling sa nawalang bahagi
    # (iwas "clay"/flat na itsura). Kapag walang makitang bloke, solid na kulay ng buhok.
    donor_how = 'solid'
    lum = rgba[..., :3].astype(np.float64).mean(axis=2)
    chroma = rgba[..., :3].max(axis=2).astype(np.float64) - rgba[..., :3].min(axis=2).astype(np.float64)
    hairpx = ((rgba[..., 3] >= 100) & (lum <= 110.0) & (chroma <= 40.0)).astype(np.float64)      # buhok lang, hindi balat
    goodf = good.astype(np.float64)
    for S in (64, 48, 32):
        full = ((ndi.uniform_filter(goodf, size=S, mode='constant') >= 0.999)
                & (ndi.uniform_filter(hairpx, size=S, mode='constant') >= 0.97))
        if not full.any():
            continue
        m1 = ndi.uniform_filter(lum, size=S, mode='nearest')
        var = ndi.uniform_filter(lum * lum, size=S, mode='nearest') - m1 * m1
        var[~full] = -1.0
        cy, cx = np.unravel_index(int(np.argmax(var)), var.shape)
        y0, x0 = min(max(cy - S // 2, 0), h - S), min(max(cx - S // 2, 0), w - S)
        B = rgba[y0:y0 + S, x0:x0 + S]
        yy, xx = np.nonzero(fill)
        ty, tx = yy % (2 * S), xx % (2 * S)
        ty = np.where(ty >= S, 2 * S - 1 - ty, ty)
        tx = np.where(tx >= S, 2 * S - 1 - tx, tx)
        out[yy, xx] = B[ty, tx]
        donor_how = f'texture ng buhok (donor {S}x{S} @ x{x0},y{y0}, mirrored tiling)'
        break
    if donor_how == 'solid':
        out[fill, :3] = np.round(col).astype(np.uint8)
        out[fill, 3] = 255
    rest = lost & ~fill
    out[rest, :3] = np.round(col).astype(np.uint8)
    out[rest, 3] = 0
    print(f"  *** (v49) AYOS ng sirang hair/beard texture ({K14_HAIRTEX_NAME}): nawala {100.0 * lost.mean():.1f}% ng atlas (zero-filled) + "
          f"{100.0 * taint.mean():.1f}% hindi sigurado. {why}.")
    print(f"      nawala -> {donor_how} [kulay ng buhok {col[0]:.0f},{col[1]:.0f},{col[2]:.0f}] (sa loob ng hair UV lang): {int(fill.sum())} px; "
          f"hindi sigurado -> pinakamalapit na maaasahang pixel: {int(taint.sum())} px. REMODEL pa rin ang hair (hindi reshape). "
          f"--no-repair-hairtex para bumalik sa dating (reshape); --export-hair-dds para ma-edit/ma-pinta mo ang atlas.")
    return out


def locate_k14_hair_bgra(src_raw, hdr_size, seg0, seg1):
    """v20: hanapin ang hair/beard texture ng 2K14. v39 FIX: ang resource 51c65d83 ang PINAKAUNA at hinahanap sa
    ANUMANG format (BGRA o DXT5) - dati, kapag may ibang BGRA na texture sa file (hal. png2k14-1.iff: ang 27a62111 =
    MATERIAL ay BGRA 256x256, ang 51c65d83 ay DXT5 512x512), ang BGRA lang ang tinitingnan kaya ang MATERIAL ang
    napagkamalang hairmask. Ang fallback (kapag walang 51c65d83) ay BGRA na may hindi-constant na alpha, PERO hindi
    kasama ang mga kilalang non-hair na texture (material/diffuse/normal/detail).
    Returns (rgba HxWx4 uint8, info) o (None, None). Ang byte order ng BGRA ay B,G,R,A -> ginagawang R,G,B,A."""
    tl = list_k14_textures(src_raw, hdr_size, seg0, len(seg1), seg1=seg1)

    def _read(t):
        w, h, off = t['w'], t['h'], t['off']
        if t['fmt'] == 'BGRA':
            need = w * h * 4
            if off + need > len(seg1):
                return None
            a = np.frombuffer(bytes(seg1[off:off + need]), np.uint8).reshape(h, w, 4)
            return np.ascontiguousarray(a[..., [2, 1, 0, 3]])
        if t['fmt'] == 'DXT5':
            rgb = decode_dxt5_rgb(seg1[off:], w, h)
            al = decode_dxt5_alpha(seg1[off:], w, h)
            return np.concatenate([rgb, al[..., None]], axis=2)
        return None                                  # DXT1: walang alpha, hindi hair/beard texture

    # (1) ang mismong 51c65d83, anuman ang format
    for t in tl:
        if t['name'] == K14_HAIRTEX_NAME:
            rgba = _read(t)
            if rgba is not None:
                if _K14_REPAIR_HAIR[0] and _K14_DAMAGED:
                    rgba = _repair_k14_hair(rgba, t)      # (v49)
                return rgba, t
    # (2) fallback: ibang BGRA na may totoong alpha, HINDI ang mga kilalang non-hair na texture
    _NOT_HAIR = (K14_MATERIAL_HASH, '6a482dae', '7ec1fc55', 'e53c961f')
    for t in tl:
        if t['fmt'] != 'BGRA' or t['name'] in _NOT_HAIR:
            continue
        rgba = _read(t)
        if rgba is None or rgba[..., 3].min() == rgba[..., 3].max():
            continue
        return rgba, t
    return None, None



# ============================================================================
# v26: .DDS na hair/facial-hair texture (8.8.8.8 ARGB 32bpp unsigned, may MIP maps) - tulad ng 2K14
# Ang settings ng NVIDIA dds plugin (Photoshop): "8.8.8.8  ARGB  32 bpp | unsigned", 2D Texture,
# Generate MIP maps, HINDI naka-check ang "Save Flipped Vertically".
# ============================================================================
def read_dds(path):
    """Basahin ang .dds -> (rgba HxWx4 uint8, paglalarawan). Tinatanggap: 32bpp/24bpp uncompressed (ARGB/BGRA/RGBA
    ayon sa bitmask), DXT1, DXT5 (at DX10 header na B8G8R8A8/R8G8B8A8/BC1/BC3). TOP mip lang ang binabasa."""
    d = open(path, 'rb').read()
    if len(d) < 128 or d[:4] != b'DDS ':
        raise SystemExit(f"--hair-dds: hindi valid na .dds ang {path} (mali ang 'DDS ' magic).")
    h, w = struct.unpack_from('<II', d, 12)
    pf_flags, fourcc, bpp, rm, gm, bm, am = struct.unpack_from('<IIIIIII', d, 80)
    mips = struct.unpack_from('<I', d, 28)[0]
    off = 128
    dx10 = None
    if pf_flags & 0x4 and d[84:88] == b'DX10':
        dx10 = struct.unpack_from('<I', d, 128)[0]
        off = 148
    body = d[off:]

    def _ch(px, mask):
        if mask == 0:
            return None
        sh = (mask & -mask).bit_length() - 1
        bits = bin(mask >> sh).count('1')
        v = (px & mask) >> sh
        if bits == 8:
            return v.astype(np.uint8)
        return np.round(v.astype(np.float64) * 255.0 / ((1 << bits) - 1)).astype(np.uint8)

    if pf_flags & 0x4 and dx10 is None:                                  # FourCC (compressed)
        tag = d[84:88]
        if tag == b'DXT1':
            rgb = decode_dxt1_rgb(body, w, h)
            rgba = np.concatenate([rgb, np.full((h, w, 1), 255, np.uint8)], 2)
            how = 'DXT1'
        elif tag == b'DXT5':
            rgba = np.concatenate([decode_dxt5_rgb(body, w, h), decode_dxt5_alpha(body, w, h)[..., None]], 2)
            how = 'DXT5'
        else:
            raise SystemExit(f"--hair-dds: hindi suportadong FourCC {tag!r}. I-save bilang 8.8.8.8 ARGB 32bpp (unsigned).")
    elif dx10 is not None:
        if dx10 in (87, 91):            # B8G8R8A8_UNORM (/_SRGB)
            a = np.frombuffer(bytes(body[:w * h * 4]), np.uint8).reshape(h, w, 4)
            rgba = np.ascontiguousarray(a[..., [2, 1, 0, 3]]); how = 'DX10 B8G8R8A8'
        elif dx10 in (28, 29):          # R8G8B8A8_UNORM (/_SRGB)
            rgba = np.frombuffer(bytes(body[:w * h * 4]), np.uint8).reshape(h, w, 4).copy(); how = 'DX10 R8G8B8A8'
        elif dx10 in (71, 72):
            rgb = decode_dxt1_rgb(body, w, h)
            rgba = np.concatenate([rgb, np.full((h, w, 1), 255, np.uint8)], 2); how = 'DX10 BC1'
        elif dx10 in (77, 78):
            rgba = np.concatenate([decode_dxt5_rgb(body, w, h), decode_dxt5_alpha(body, w, h)[..., None]], 2); how = 'DX10 BC3'
        else:
            raise SystemExit(f"--hair-dds: hindi suportadong DXGI format {dx10}. I-save bilang 8.8.8.8 ARGB 32bpp (unsigned).")
    elif bpp == 32:
        if len(body) < w * h * 4:
            raise SystemExit("--hair-dds: kulang ang pixel data ng .dds.")
        px = np.frombuffer(bytes(body[:w * h * 4]), '<u4').reshape(h, w).astype(np.uint64)
        r, g, b, a = _ch(px, rm), _ch(px, gm), _ch(px, bm), _ch(px, am)
        z = np.zeros((h, w), np.uint8)
        rgba = np.stack([r if r is not None else z, g if g is not None else z, b if b is not None else z,
                         a if a is not None else np.full((h, w), 255, np.uint8)], 2)
        how = '8.8.8.8 ARGB 32bpp' if (rm, gm, bm, am) == (0xFF0000, 0xFF00, 0xFF, 0xFF000000) else \
              f'32bpp masks R{rm:#x} G{gm:#x} B{bm:#x} A{am:#x}'
    elif bpp == 24:
        if len(body) < w * h * 3:
            raise SystemExit("--hair-dds: kulang ang pixel data ng .dds.")
        a3 = np.frombuffer(bytes(body[:w * h * 3]), np.uint8).reshape(h, w, 3)
        rgb = a3[..., [2, 1, 0]] if rm == 0xFF0000 else a3          # karaniwang BGR order
        rgba = np.concatenate([rgb, np.full((h, w, 1), 255, np.uint8)], 2)
        how = '24bpp RGB (walang alpha!)'
    else:
        raise SystemExit(f"--hair-dds: hindi suportadong pixel format ({bpp} bpp). I-save bilang 8.8.8.8 ARGB 32bpp (unsigned).")
    return np.ascontiguousarray(rgba), f"{w}x{h} {how}, {max(1, mips)} mip level(s)"


def write_dds_argb8888(path, rgba, mips=True):
    """Isulat ang rgba (HxWx4 uint8) bilang .dds na 8.8.8.8 ARGB 32bpp unsigned (parehong settings ng NVIDIA plugin sa
    Photoshop: 2D Texture, Generate MIP maps, hindi flipped). Byte order sa file: B,G,R,A."""
    rgba = np.ascontiguousarray(rgba, dtype=np.uint8)
    h, w = rgba.shape[:2]
    levels = [rgba]
    if mips:
        cur = rgba
        while cur.shape[0] > 1 or cur.shape[1] > 1:
            ch, cw = cur.shape[:2]
            nh, nw = max(1, ch // 2), max(1, cw // 2)
            if ch % 2 == 0 and cw % 2 == 0:
                nxt = np.round(cur.astype(np.float32).reshape(nh, 2, nw, 2, 4).mean((1, 3))).astype(np.uint8)
            else:
                from PIL import Image
                nxt = np.asarray(Image.fromarray(cur, 'RGBA').resize((nw, nh), Image.Resampling.BOX))
            levels.append(np.ascontiguousarray(nxt))
            cur = nxt
    hdr = bytearray(128)
    hdr[0:4] = b'DDS '
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000 | (0x20000 if len(levels) > 1 else 0)
    struct.pack_into('<IIIIIII', hdr, 4, 124, flags, h, w, w * 4, 0, len(levels) if len(levels) > 1 else 0)
    struct.pack_into('<IIIIIIII', hdr, 76, 32, 0x1 | 0x40, 0, 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    caps = 0x1000 | ((0x8 | 0x400000) if len(levels) > 1 else 0)
    struct.pack_into('<I', hdr, 108, caps)
    body = b''.join(np.ascontiguousarray(lv[..., [2, 1, 0, 3]]).tobytes() for lv in levels)
    open(path, 'wb').write(bytes(hdr) + body)
    return len(levels)


def _hd_flt(src_w, dst_w):
    """BOX kapag pababa/pareho ang laki (gaya ng dati); LANCZOS kapag PATAAS (hd pass lang) para hindi blocky/nearest ang
    pag-upsample kapag mas maliit ang source ng 2K14 kaysa sa target (hal. 512 na material -> 1024)."""
    from PIL import Image
    return Image.Resampling.LANCZOS if (_HD_PASS and dst_w > src_w) else Image.Resampling.BOX


def box_down_rgba_premult(rgba, size):
    """RGBA HxWx4 -> size x size (BOX). Ang RGB ay alpha-weighted (premultiplied), kaya ang itim/walang-lamang RGB ng
    transparent na pixel ay HINDI kumakalat sa gilid ng buhok (walang dark halo); ang alpha ay simpleng area average
    (tamang coverage). Ang ganap na transparent na lugar ay pinupuno ng average na kulay ng buhok."""
    a = rgba[..., 3].astype(np.float32) / 255.0
    rgb = rgba[..., :3].astype(np.float32)
    H, W = a.shape

    def down(x):
        if x.ndim == 2:
            x = x[..., None]
            sq = True
        else:
            sq = False
        h, w, c = x.shape
        if h % size == 0 and w % size == 0:
            y = x.reshape(size, h // size, size, w // size, c).mean((1, 3))
        else:
            from PIL import Image
            y = np.stack([np.asarray(Image.fromarray(np.ascontiguousarray(x[..., k]), 'F').resize(
                (size, size), _hd_flt(w, size)), dtype=np.float32) for k in range(c)], 2)
        return y[..., 0] if sq else y
    num = down(rgb * a[..., None])
    den = down(a)
    tot = float(a.sum())
    fill = (rgb * a[..., None]).reshape(-1, 3).sum(0) / tot if tot > 0 else rgb.reshape(-1, 3).mean(0)
    out_rgb = np.where(den[..., None] > 1e-4, num / np.maximum(den[..., None], 1e-4), fill[None, None, :])
    out = np.empty((size, size, 4), np.uint8)
    out[..., :3] = np.clip(np.round(out_rgb), 0, 255).astype(np.uint8)
    out[..., 3] = box_down_alpha(rgba[..., 3], size)          # kapareho ng dating alpha path (walang rounding difference)
    return out


def box_down_alpha(a, size):
    """Area (BOX) average ng HxW uint8 alpha papunta sa size x size (float32 -> uint8, rounded).
    Eksaktong integer-block average kapag divisible (hal. 1024 -> 128 = 8x8, 1024 -> 64 = 16x16)."""
    a = np.asarray(a, dtype=np.float32)
    h, w = a.shape
    if h % size == 0 and w % size == 0:
        f = a.reshape(size, h // size, size, w // size).mean((1, 3))
    else:
        from PIL import Image
        f = np.asarray(Image.fromarray(a, 'F').resize((size, size), _hd_flt(w, size)), dtype=np.float32)
    return np.clip(np.round(f), 0, 255).astype(np.uint8)


def convert_hair_texture(hair_mu, d1, maps, alpha_full=None, preview=None, rgba_full=None, remodeled=False):
    """hair_mu: kulay para sa retone ng RGB (None = huwag galawin ang RGB).
    alpha_full: HxW uint8 (mula sa 8.8.8.8 ARGB ng 2K14, v20) - ang alpha ng hairmask/lo_hairmask ay
    papalitan nito (BOX down mula sa buong resolution). None = iwan ang alpha ng target."""
    done = []
    for name in ('hairmask', 'lo_hairmask'):
        if name not in maps:
            print(f"  (skip) {name}: wala sa target")
            continue
        o, w, h, fmt = maps[name]
        if fmt != 'rgba8raw':
            print(f"  (skip) {name}: hindi inaasahang format ({fmt})")
            continue
        cur = _decode(bytes(d1[o:]), w, h, fmt)
        new = cur
        new_a = None
        if rgba_full is not None:
            # v26: RGB + ALPHA ay mula sa 8.8.8.8 ARGB (.dds / 2K14 hair texture), lossless na box-down (walang retone)
            if w != h:
                print(f"  (skip) {name}: hindi parisukat ({w}x{h})")
                continue
            new = box_down_rgba_premult(rgba_full, w)
            new_a = new[..., 3]
            m1, m0 = new_a >= 128, cur[..., 3] >= 128
            iou = (m1 & m0).sum() / max(1, (m1 | m0).sum())
            sel = m1
            med = np.round(np.median(new[..., :3][sel], 0), 0) if sel.any() else np.zeros(3)
            print(f"  hair/facial-hair texture {name}: {w}x{h} RGB+ALPHA mula sa {rgba_full.shape[1]}x{rgba_full.shape[0]} "
                  f"8.8.8.8 ARGB; median RGB {med}; saklaw ng alpha {100.0 * m0.mean():.1f}% -> {100.0 * m1.mean():.1f}%  IoU vs lumang {iou:.3f}")
            if preview:
                from PIL import Image
                ppath = preview.rsplit('.', 1)[0] + f'_{name}_alpha.png'
                Image.fromarray(new_a).resize((512, 512), Image.Resampling.NEAREST).save(ppath)
                print(f"  preview ({name} alpha): {ppath}")
            d1[o:o + w * h * 4] = encode_rgba8raw_image(new)
            chk = _decode(bytes(d1[o:]), w, h, fmt)
            print(f"  {name}: RGBA sa file vs inaasahan MAE {np.abs(chk.astype(float) - new.astype(float)).mean():.2f} "
                  f"(8.8.8.8 raw = dapat 0.00)")
            done.append(name)
            continue
        if hair_mu is not None:
            rt = retone_hairmask(cur, hair_mu)
            if rt is None:
                print(f"  (skip retone) {name}: halos walang opaque na pixel")
            else:
                new = rt
                sel = cur[..., 3] >= 128
                print(f"  hair texture {name}: {w}x{h}  median RGB {np.round(np.median(cur[..., :3][sel], 0), 0)} -> "
                      f"{np.round(np.median(new[..., :3][sel], 0), 0)}")
        new_a = None
        if alpha_full is not None:
            new_a = box_down_alpha(alpha_full, w) if w == h else None
            if new_a is None:
                print(f"  (skip alpha) {name}: hindi parisukat ({w}x{h})")
            else:
                if new is cur:
                    new = cur.copy()
                new[..., 3] = new_a                       # retone muna (gamit ang lumang alpha), saka alpha
                m1, m0 = new_a >= 128, cur[..., 3] >= 128
                iou = (m1 & m0).sum() / max(1, (m1 | m0).sum())
                print(f"  hair alpha {name}: {w}x{h} mula sa 8.8.8.8 ARGB ng 2K14 (lossless, BOX {alpha_full.shape[1]}->{w}); "
                      f"saklaw {100.0 * m0.mean():.1f}% -> {100.0 * m1.mean():.1f}%  IoU vs lumang alpha {iou:.3f}")
                if iou < 0.3 and remodeled:
                    print(f"  (info) {name}: mababa ang IoU ({iou:.3f}) - normal ito: na-remodel ang hair mesh kaya 2K14 UV layout na ang gamit.")
                elif iou < 0.3:
                    print(f"  BABALA {name}: mababa ang IoU - malamang ibang UV layout ang hair ng target kaysa sa 2K14. "
                          f"I-verify sa laro; --hair-mask-alpha keep para iwan ang alpha ng target.")
                if preview:
                    from PIL import Image
                    ppath = preview.rsplit('.', 1)[0] + f'_{name}_alpha.png'
                    Image.fromarray(new_a).resize((512, 512), Image.Resampling.NEAREST).save(ppath)
                    print(f"  preview ({name} alpha): {ppath}")
        if new is cur:
            continue
        d1[o:o + w * h * 4] = encode_rgba8raw_image(new)
        if new_a is not None:
            chk = _decode(bytes(d1[o:]), w, h, fmt)[..., 3]
            print(f"  {name}: alpha sa file vs inaasahan MAE {np.abs(chk.astype(float) - new_a.astype(float)).mean():.2f} "
                  f"(8.8.8.8 raw = dapat 0.00)")
        done.append(name)
    return done


# --- MATERIAL TEXTURE: retone sa bagong kulay ng balat (v13, DEFAULT - ibinalik mula sa v1).
# Ang literal na "extract" (v12, sa ibaba) ay pumili ng resource 27a62111 nang hindi sinusuri
# ang laki/hugis nito. Sa ilang 2K14 file (hal. ito) ang resource na iyon ay isang MALAKING
# body/torso atlas (hal. 4096x2048, hindi 512x512) na may magkakahiwalay na sub-crop (dibdib,
# kamay, paa). Ang "extract" ay basta bino-box-resize ang BUONG atlas papuntang 256/128/64
# kaya nagiging magulo/guhit-guhit ang resulta - lalo na sa lod2_material (64x64), kung saan
# lantad na lantad ang pagkakahalo-halo ng mga sub-crop kapag tiningnan ang mukha nang malayo.
# Kaya ang tone (retone, tulad ng hairmask) ang default: hindi ito umaasa sa laki/layout ng
# anumang resource ng 2K14 - kinukuha lang nito ang median na kulay ng balat mula sa noo/pisngi
# ng 2K14 diffuse (na matatag na hinahanap na) at ang eksistng detalye/contrast ng material ng
# target ang pinapanatili, tono lang ang pinapalitan.
SKIN_REGIONS = ((0.13, 0.23, 0.40, 0.60),      # (y0, y1, x0, x1) ng 2K14 diffuse: noo
                (0.47, 0.58, 0.20, 0.33),      # kaliwang pisngi
                (0.47, 0.58, 0.67, 0.80))      # kanang pisngi


def skin_color_from_diffuse(rgb):
    """Median na kulay ng balat mula sa noo at pisngi (malayo sa mata/kilay/labi/ilong)."""
    H, W = rgb.shape[:2]
    meds = []
    for y0, y1, x0, x1 in SKIN_REGIONS:
        reg = rgb[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].reshape(-1, 3).astype(np.float64)
        meds.append(np.median(reg, axis=0))
    return np.median(np.array(meds), axis=0)


def retone_material(rgb, mu_s):
    """I-retone ang material map papunta sa bagong kulay ng balat. Relatibong gain (tulad ng
    retone_hairmask) kaya nananatili ang detalye/contrast (pores, ridges, atbp.) ng target."""
    mu_t = np.maximum(np.median(rgb.reshape(-1, 3), axis=0), 4.0)
    gain = np.asarray(mu_s, dtype=np.float64) / mu_t
    out = rgb.astype(np.float64) * gain
    knee = 220.0                                         # malambot na compress ng highlights
    hi = out > knee
    out[hi] = knee + (255.0 - knee) * (1.0 - np.exp(-(out[hi] - knee) / (255.0 - knee)))
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def retone_diffuse_to_target(rgb, mu_s):
    """(--Retone, walang value = "AUTO") I-retone ang BUONG bagong diffuse (mula 2K14, buong-res
    'src' bago pa gawin ang mips) papunta sa EKSAKTONG kulay ng ORIHINAL/default na diffuse ng
    target (2K20) - parehong relative-gain na paraan (SKIN_REGIONS/skin_color_from_diffuse) tulad
    ng retone_material/retone_hairmask, kaya nananatili ang anino/liwanag/detalye ng bagong mukha;
    TONO/kulay ng balat lang ang inililipat.
    PAALALA: ipinapalagay na magkatulad ang pangkalahatang front-face na layout ng diffuse ng
    target sa 2K14 (noo/pisngi sa parehong pangkalahatang posisyon) - i-verify sa laro kung iba."""
    mu_t = np.maximum(skin_color_from_diffuse(rgb), 4.0)
    gain = np.asarray(mu_s, dtype=np.float64) / mu_t
    out = rgb.astype(np.float64) * gain[None, None, :]
    knee = 235.0                                          # malambot na compress ng highlights
    hi = out > knee
    out[hi] = knee + (255.0 - knee) * (1.0 - np.exp(-(out[hi] - knee) / (255.0 - knee)))
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def shade_shift(rgb, n, max_frac=0.55):
    """(--Retone N, N != 0, -10..10) Direktang pagpapadilim (N<0) o pagpapaputi (N>0) ng tono,
    HIWALAY sa "AUTO" na tone-copy sa itaas (walang kinukopyang default na kulay dito). N>0:
    screen-blend papunta sa puti; N<0: linear scale papunta sa itim. 0..max_frac (55%) ang saklaw
    mula magnitude 1 hanggang 10. Gumagana sa alinmang numpy uint8 array - buong larawan
    (diffuse/material) man o iisang RGB triplet lang (hal. isang mu_s color)."""
    if not n:
        return rgb
    out = np.asarray(rgb, dtype=np.float64)
    frac = min(abs(n), 10) / 10.0 * max_frac
    if n > 0:
        out = out + (255.0 - out) * frac
    else:
        out = out * (1.0 - frac)
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def hair_protect_mask(alpha, shape):
    """(v23) 0..1 na bigat kung gaano ka-'buhok' ang bawat pixel ng 2K14 diffuse (1 = buhok/braids/kilay/
    balbas, 0 = balat). Una: mula sa ALPHA ng 2K14 diffuse (0 = buhok, 255 = balat) - ito ang tunay na
    hugis ng buhok/balbas/kilay. Kung walang gamit na alpha (wala, o flat), ang mga HAIR_REGIONS (parehong
    ginagamit sa pagkuha ng kulay ng buhok) ang gagamitin, may malambot na gilid. Returns (mask, paraan)."""
    H, W = shape[:2]
    if alpha is not None and alpha.shape == (H, W) and int(alpha.max()) > int(alpha.min()):
        return np.clip(1.0 - alpha.astype(np.float32) / 255.0, 0.0, 1.0), 'alpha'
    m = np.zeros((H, W), np.float32)
    for y0, y1, x0, x1 in HAIR_REGIONS:
        m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1.0
    return np.clip(_gauss_blur(m, max(1.0, W / 128.0)), 0.0, 1.0), 'regions'


def retone_head_keep_hair(src, mode, dst_mu, hair_w):
    """(v23) I-retone ang BAGONG DIFFUSE (mukha/balat) LANG - hindi kasama ang buhok. mode: 'AUTO' (itugma
    sa kulay ng default diffuse ng target, dst_mu) o int -10..10 (direktang pagpapadilim/pagpapaputi,
    shade_shift). Ang mga pixel na buhok (hair_w = 1) ay nananatiling ORIHINAL na kulay ng 2K14;
    ang balat (hair_w = 0) ay ganap na nire-retone; malambot ang paglipat sa gilid."""
    if mode == 'AUTO':
        new = retone_diffuse_to_target(src, dst_mu)
    else:
        new = shade_shift(src, mode)
    w = hair_w[..., None]
    out = new.astype(np.float32) * (1.0 - w) + src.astype(np.float32) * w
    return np.clip(np.round(out), 0, 255).astype(np.uint8)



# ============================================================================
# v31: TAMANG SUKAT NG KULAY NG MUKHA + BALANCE NG MUKHA/BRASO (maiitim na player)
# ============================================================================
def face_skin_robust(s0, s1, rgb, alpha=None):
    """Kulay ng balat ng mukha na kinuha sa MISMONG mukha (hindi sa nakapirming rehiyon ng atlas): ang mga vertex ng mukha
    sa pisngi/noo/tulay ng ilong ay ginawang UV -> kinuha ang pixel sa diffuse. Hindi kasama ang balbas/buhok (alpha < 240,
    o sobrang dilim kumpara sa median). Ang lumang skin_color_from_diffuse() ay kumukuha ng nakapirming rehiyon sa pisngi
    na tinatamaan ng BALBAS sa maraming maiitim na player (hal. Lebron: [41,34,33] sa halip na ~[150,100,85])."""
    try:
        tab = find_hi_table(s0)
        st = [sub_struct(s1, (t[1], t[2])) for t in tab]
        nv = max(int(x['ids'].max()) for x in st) + 1
        P = read_pos(s0, find_pos_array(s0, nv), nv)[:, :3] / SNORM
        sa = find_stream_a_geo(s0, s1, verbose=False) + 12
        R = np.frombuffer(bytes(s1[sa:sa + 28 * nv]), '<i2').reshape(nv, 14)
        UV = R[:, 8:10].astype(np.float64) / 32767.0
        body = [k for k in range(len(st) - 1) if len(st[k]['tris']) > 0]
        ids = np.unique(st[max(body, key=lambda k: len(st[k]['ids']))]['ids'])
        x, y, z = P[ids, 0], P[ids, 1], P[ids, 2]
        sel = ids[(((np.abs(x) > 0.04) & (np.abs(x) < 0.09) & (y > 0.17) & (y < 0.26) & (z > 0.12))
                   | ((np.abs(x) < 0.012) & (y > 0.24) & (y < 0.29) & (z > 0.17))
                   | ((np.abs(x) < 0.08) & (y > 0.30) & (y < 0.36) & (z > 0.10)))]
        if len(sel) < 20:
            return None
        H, W = rgb.shape[:2]
        px = np.clip((UV[sel, 0] * W).astype(int), 1, W - 2)
        py = np.clip((UV[sel, 1] * H).astype(int), 1, H - 2)
        pts = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                c = rgb[py + dy, px + dx].astype(np.float64)
                ok = np.ones(len(sel), bool)
                if alpha is not None and alpha.shape[:2] == (H, W) and int(alpha.max()) > int(alpha.min()):
                    ok = alpha[py + dy, px + dx] >= 240
                pts.append(c[ok])
        pts = np.concatenate(pts, axis=0)
        if len(pts) < 50:
            return None
        lum = pts @ np.array([0.299, 0.587, 0.114])
        pts = pts[lum >= 0.55 * np.median(lum)]
        return np.median(pts, axis=0)
    except (Exception, SystemExit):          # (v38) SystemExit din (hal. 'Hindi makita ang position array') - fallback lang ang gusto dito
        return None


def k14_material_median(src_raw, s_hdr, s0, s1):
    """Median na kulay ng material (braso/katawan) ng 2K14, o None."""
    try:
        t = [t for t in list_k14_textures(src_raw, s_hdr, s0, len(s1), seg1=s1) if t['name'] == K14_MATERIAL_HASH]
        if not t:
            return None
        t = t[0]
        full = decode_k14_rgb(s1[t['off']:], t['w'], t['h'], t['fmt'])
        if full.shape[0] != full.shape[1]:
            full, _ = _auto_square_crop(full, 0)
        return np.median(full.reshape(-1, 3), axis=0)
    except Exception:
        return None


# Empirical mula sa 7 default na 2K20 (diffuse ng balat vs material): liwanag ng neutral na diffuse = A + B * liwanag ng material.
# Mas maitim ang material (maitim na player) -> mas mataas ang ratio ng diffuse sa material (hal. 1.5-1.9x), kaya HINDI puwedeng
# iisang nakapirming antas (200) para sa lahat - iyon ang dahilan kung bakit mas maitim ang braso sa maiitim na player.
NEUTRAL_A, NEUTRAL_B = 71.45, 0.7940


def neutral_level_for_material(mat_med, ratio=None):
    lum = float(np.asarray(mat_med, dtype=np.float64) @ np.array([0.299, 0.587, 0.114]))
    lvl = NEUTRAL_A + NEUTRAL_B * lum if ratio is None else lum * ratio
    return float(np.clip(lvl, 110.0, 235.0))


def convert_material_texture(skin_mu, d1, maps):
    done = []
    for name in ('material', 'lo_material', 'lod2_material'):
        if name not in maps:
            print(f"  (skip) {name}: wala sa target")
            continue
        o, w, h, fmt = maps[name]
        if fmt != 'etcrgb8':
            print(f"  (skip) {name}: hindi inaasahang format ({fmt})")
            continue
        cur = _decode(bytes(d1[o:]), w, h, fmt)
        new = retone_material(cur, skin_mu)
        enc = encode_etcrgb8_image(new)
        d1[o:o + len(enc)] = enc
        print(f"  material texture {name}: {w}x{h}  median RGB {np.round(np.median(cur.reshape(-1, 3), 0), 0)} -> "
              f"{np.round(np.median(new.reshape(-1, 3), 0), 0)}")
        done.append(name)
    return done


# --- MATERIAL TEXTURE (v12, opt-in via --material-tex extract): LITERAL na kinukuha mula sa 2K14.
# Ang 2K14 .iff ay may resource table sa header (20 bytes bawat entry: name hash, type hash, flag,
# offset ng descriptor sa seg0, offset ng pixel data sa seg1). Ang type 6990365c ay texture. Ang bawat
# texture ay may 240-byte descriptor sa seg0: format sa +0x08 ('DXT1' / 'DXT5' / 0x15 = BGRA8) at
# lapad/taas (little-endian 16-bit) sa +0x68 / +0x6a.
# Mga texture ng 2K14 (ayon sa resource hash): 6a482dae = diffuse (2048 DXT5), 7ec1fc55 = normal (2048 DXT5),
# 51c65d83 = hairmask (1024 BGRA), e53c961f = 256 DXT1 (flat), at 27a62111 = MATERIAL (512x512 DXT1
# body/skin texture - ito ang katumbas ng 'material' ng 2K20).
K14_MATERIAL_HASH = '27a62111'
K14_TEX_TYPE = bytes.fromhex('6990365c')
_K14_DESC_SIZE = 240


def _k14_need_bytes(fmt, w, h):
    """Bilang ng bytes ng TOP mip lang ng isang 2K14 texture (ceil ng 4x4 blocks para sa DXT)."""
    bw, bh = (w + 3) // 4, (h + 3) // 4
    return {'DXT1': bw * bh * 8, 'DXT5': bw * bh * 16, 'BGRA': w * h * 4}[fmt]


_K14_LAYOUT_NOTED = [False]       # (v50) isang beses lang ipapakita ang mensahe ng layout (maraming beses tinatawag ang list_k14_textures)
_K14_TAIL_RATIO = 0.6             # (v50) fallback (roughness) - tail lang kapag ang roughness nito ay < 0.6 x ng direct
_K14_CONS_OK = 15.0               # (v50) pinakamataas na MAE (top vs mip1) na ituturing na TUGMA ang layout (tunay: 0-4, noise: 60+)


def _k14_strip(seg1, off, fmt, w, row0, nrows):
    """(v50) Dine-decode ang `nrows` na rows (multiple of 4, simula sa row0) ng isang texture na nagsisimula sa seg1+off.
    Float32 (nrows, w, 3|4) o None kapag lampas sa seg1 / hindi suportado."""
    if fmt not in ('DXT1', 'DXT5', 'BGRA') or off < 0 or nrows < 4 or row0 % 4 or nrows % 4:
        return None
    if fmt == 'BGRA':
        o, n = off + row0 * w * 4, nrows * w * 4
    else:
        bw, bs = (w + 3) // 4, (8 if fmt == 'DXT1' else 16)
        o, n = off + (row0 // 4) * bw * bs, (nrows // 4) * bw * bs
    if o + n > len(seg1):
        return None
    data = bytes(seg1[o:o + n])
    try:
        rgb = decode_k14_rgb(data, w, nrows, fmt).astype(np.float32)
        al = decode_k14_alpha(data, w, nrows, fmt)
    except SystemExit:
        return None
    return rgb if al is None else np.concatenate([rgb, al.astype(np.float32)[..., None]], axis=2)


def _k14_rough_strip(seg1, off, fmt, w, h):
    """(v50) ROUGHNESS (average na |pagkakaiba| ng magkakatabing pixel) ng strip (<= 64 rows, sa gitna) mula sa seg1+off bilang
    TOP mip. Ang totoong larawan ay makinis; ang maling offset ay NOISE. (Pangalawang test lang - tingnan ang _k14_mip_consistency.)"""
    nrows = min(h, 64) // 4 * 4
    if nrows < 4:
        return None
    pl = _k14_strip(seg1, off, fmt, w, max(0, (h // 2 - nrows // 2) // 4 * 4), nrows)
    if pl is None:
        return None
    return float((np.abs(np.diff(pl, axis=1)).mean() + np.abs(np.diff(pl, axis=0)).mean()) / 2.0)


def _k14_mip_consistency(seg1, top_off, mip1_off, fmt, w, h):
    """(v50) PANGUNAHING TEST NG LAYOUT: ang mip1 (w/2 x h/2) ay dapat tugma sa 2x2-box-downsample ng TOP mip. Dalawang
    HIWALAY na rehiyon ng file ang pinaghahambing, kaya ang tamang layout lang ang makakapasa (tunay: 0-4 MAE, noise: 60+).
    Strip sa gitna lang ang dine-decode (mabilis). None kapag hindi masusukat."""
    if w % 2 or h % 2 or w < 8 or h < 8:
        return None
    w1, h1 = w // 2, h // 2
    nrows = min(32, h1) // 4 * 4
    if nrows < 4:
        return None
    r0 = max(0, (h1 // 2 - nrows // 2) // 4 * 4)
    top = _k14_strip(seg1, top_off, fmt, w, 2 * r0, 2 * nrows)
    m1 = _k14_strip(seg1, mip1_off, fmt, w1, r0, nrows)
    if top is None or m1 is None:
        return None
    ww = min(top.shape[1] // 2, m1.shape[1])
    dn = top[:, :ww * 2].reshape(nrows, 2, ww, 2, -1).mean((1, 3))
    return float(np.abs(dn - m1[:, :ww]).mean())


def _k14_detect_tail_layout(ents, seg1):
    """(v50) AYOS PARA SA ORIHINAL (WALANG RED MC) NA 2K14 .IFF - NOISE ANG TEXTURES.

    ROOT CAUSE (nasukat sa png2k14NoRedMc.iff, tugma sa mga PNG na ibinigay ng user: hairmask 0.0 error, diffuse/material < 1 MAE):
    sa ORIHINAL na 2K14 file ang offset sa resource table (bawat texture) ay VIRTUAL lang - hindi iyon ang lugar ng TOP mip.
    Level-major (tiered) ang texture pool (kapareho ng 2K20): ang MALILIIT na mip ay nasa pool na nagsisimula sa virtual offset;
    pagkatapos ay ang MIP1 ng lahat ng texture (magkakasunod ayon sa virtual offset), at sa pinakadulo ng seg1 ang TOP mip ng
    lahat ng texture (magkakasunod din). Kaya:   top(i)  = len(seg1) - (kabuuang top mip ng i-th hanggang huling texture)
                                                  mip1(i) = top(unang texture) - (kabuuang mip1 ng i-th hanggang huli)
    Ang Red MC ay isinusulat ulit ang file na top-mip-muna at kasunod mismo ang mip1, kaya doon gumagana ang dating lohika.

    Generic: HINDI hardcode ang file/offset/format. Sa BAWAT layout (direct at tail) sinusukat kung tugma ang mip1 sa
    downsample ng top mip (_k14_mip_consistency) at pinipili ang tugma. Kung wala sa dalawa ang pumasa (hal. kakaibang file),
    fallback sa roughness ng top mip; kung hindi pa rin malinaw -> direct (dating gawi) na may BABALA.
    Ibinabalik ang listahan ng totoong offset (kapareho ng pagkakasunod ng ents), o None kung direct ang tama.
    """
    if not ents:
        return None
    needs = [e['need'] for e in ents]
    start = len(seg1) - sum(needs)
    if start < 0:
        return None
    order = sorted(range(len(ents)), key=lambda i: ents[i]['off'])
    real, pos = [0] * len(ents), start
    for i in order:
        real[i] = pos
        pos += needs[i]
    m1sz = [_k14_need_bytes(e['fmt'], e['w'] // 2, e['h'] // 2) for e in ents]
    mip1_t, pos = [0] * len(ents), start - sum(m1sz)
    for i in order:
        mip1_t[i] = pos
        pos += m1sz[i]
    cd, ct, rd_l, rt_l, rows = [], [], [], [], []
    for i, e in enumerate(ents):
        f, w, h = e['fmt'], e['w'], e['h']
        c_d = _k14_mip_consistency(seg1, e['off'], e['off'] + needs[i], f, w, h)
        c_t = _k14_mip_consistency(seg1, real[i], mip1_t[i], f, w, h)
        r_d = _k14_rough_strip(seg1, e['off'], f, w, h)
        r_t = _k14_rough_strip(seg1, real[i], f, w, h)
        if r_t is None:
            return None                                        # hindi kasya ang tail layout sa seg1
        rd_l.append(255.0 if r_d is None else r_d)
        rt_l.append(r_t)
        if c_d is not None or c_t is not None:
            cd.append(255.0 if c_d is None else c_d)
            ct.append(255.0 if c_t is None else c_t)
        rows.append((e['name'], f, w, h, c_d, c_t, rd_l[-1], r_t))
    use_tail, why = False, ''
    if cd:
        md, mt = float(np.mean(cd)), float(np.mean(ct))
        if mt < _K14_CONS_OK and mt < 0.5 * md:
            use_tail, why = True, f"tugma ang mip1 sa TAIL layout (MAE {mt:.1f}) at hindi sa direct (MAE {md:.1f})"
        elif md < _K14_CONS_OK and md <= mt:
            use_tail, why = False, f"tugma ang mip1 sa DIRECT layout (MAE {md:.1f}; tail {mt:.1f})"
    if not why:                                               # walang pumasa sa mip-test -> roughness (pangalawang test)
        d_sum, t_sum = float(np.sum(rd_l)), float(np.sum(rt_l))
        use_tail = t_sum < _K14_TAIL_RATIO * d_sum and (not cd or float(np.mean(ct)) <= float(np.mean(cd)))
        why = (f"HINDI nakumpirma ng mip test - roughness direct {d_sum / len(ents):.1f} vs tail {t_sum / len(ents):.1f}"
               + ("" if use_tail else " (direct ang ginamit; kung noise pa rin, gamitin ang --k14-diffuse-off / --k14-material-off)"))
    if not _K14_LAYOUT_NOTED[0]:
        _K14_LAYOUT_NOTED[0] = True
        print("  (v50) layout ng 2K14 texture: " + ("ORIHINAL (walang Red MC) - ang TOP mip ay nasa DULO ng seg1; ang offset sa resource table ay "
                                                    "virtual lang" if use_tail else "direct (Red MC) - ang TOP mip ay nasa mismong offset")
              + f"  [{why}]")
        if use_tail:
            for i, (nm, f, w, h, c_d, c_t, r_d, r_t) in enumerate(rows):
                print(f"        {nm} {w}x{h} {f}: virtual @seg1+{ents[i]['off']:#x} -> TOP mip @seg1+{real[i]:#x}"
                      + (f"  (mip1 MAE direct {c_d:.1f} -> tail {c_t:.1f})" if c_d is not None and c_t is not None else ""))
    return real if use_tail else None


def list_k14_textures(src_raw, hdr_size, seg0, seg1_len, skipped=None, seg1=None):
    """Ilista ang lahat ng texture ng 2K14 (mula sa resource table + descriptor).
    v22 FIX: HINDI na kailangang power-of-2 ang w/h (may mga 2K14 file na 600x600, 1200x600, 800x800 -
    dati ay tahimik itong itinatapon ng pow2 check kaya hindi nahahanap ang diffuse at bumabagsak sa
    maling fallback). Ang mga entry na hindi tinanggap ay inilalagay sa 'skipped' (kung ibinigay) para
    maipakita kung bakit, sa halip na mawala nang walang paliwanag.
    v50 FIX: ang optional na `seg1` (bytes ng seg1 ng 2K14) ay kailangan para matukoy ang layout. ORIHINAL (walang Red MC) na 2K14:
    ang 'off' ay ang TOTOONG offset ng TOP mip sa DULO ng seg1 (ang offset sa resource table ay nasa 'voff'); Red MC: 'off' = 'voff'.
    Kapag walang `seg1`, dating gawi (direct)."""
    hdr = bytes(src_raw[:hdr_size])
    out, ents = [], []
    p = hdr.find(K14_TEX_TYPE)
    while p >= 4:
        ent = hdr[p - 4:p + 16]
        if len(ent) == 20:
            name = ent[:4].hex()
            a, b = struct.unpack_from('<II', ent, 12)
            if a + _K14_DESC_SIZE <= len(seg0):
                desc = bytes(seg0[a:a + _K14_DESC_SIZE])
                tag = desc[8:12]
                code = struct.unpack_from('<I', desc, 8)[0]
                if tag in (b'DXT1', b'DXT5'):
                    fmt = tag.decode()
                elif code == 0x15:
                    fmt = 'BGRA'
                else:
                    fmt = None
                w, h = struct.unpack_from('<HH', desc, 0x68)
                sane = lambda v: 4 <= v <= 16384
                if not fmt:
                    if skipped is not None:
                        skipped.append(f"{name}: hindi suportadong format (tag {tag!r} / code {code:#x}), {w}x{h}")
                elif not (sane(w) and sane(h)):
                    if skipped is not None:
                        skipped.append(f"{name}: kakaibang laki {w}x{h} ({fmt})")
                else:
                    ents.append({'name': name, 'fmt': fmt, 'w': w, 'h': h, 'off': b, 'voff': b, 'desc': a,
                                 'need': _k14_need_bytes(fmt, w, h), 'layout': 'direct'})
        p = hdr.find(K14_TEX_TYPE, p + 1)
    if seg1 is not None and ents:                                  # (v50) ORIHINAL (walang Red MC) = top mip sa DULO ng seg1
        real = _k14_detect_tail_layout(ents, seg1)
        if real:
            for e, o in zip(ents, real):
                e['off'], e['layout'] = o, 'tail'
    for e in ents:
        name, fmt, w, h, b, a, need = e['name'], e['fmt'], e['w'], e['h'], e['off'], e['desc'], e['need']
        _lost = sum(max(0, min(e_, b + need) - max(st, b)) for st, e_, kd in _K14_DAMAGED if kd == 'nawala')
        _tnt = sum(max(0, min(e_, b + need) - max(st, b)) for st, e_, kd in _K14_DAMAGED if kd == 'apektado')
        _bad = _K14_DAMAGE_FILTER[0] and (_lost > 0 or _tnt >= 0.05 * need)
        if _bad and name == K14_HAIRTEX_NAME and _K14_REPAIR_HAIR[0]:
            _K14_REPAIRED_TEX.add(name)      # (v49) hindi itatapon - aayusin sa locate_k14_hair_bgra()
            _bad = False
        if _bad:                                   # (v48) nasa loob ng nawala/apektadong bahagi ng sirang seg1
            _K14_DAMAGED_TEX.add(name)
            if skipped is not None:
                skipped.append(f"{name}: SIRA - tumatama sa nawalang bahagi ng seg1 ({w}x{h} {fmt} @seg1+{b:#x})")
        elif b + need <= seg1_len:
            out.append({'name': name, 'fmt': fmt, 'w': w, 'h': h, 'off': b, 'desc': a,
                        'voff': e['voff'], 'layout': e['layout']})
        elif skipped is not None:
            skipped.append(f"{name}: {w}x{h} {fmt} @seg1+{b:#x} lampas sa dulo ng seg1")
    return out


def decode_dxt1_rgb(data, w, h, chunk_rows=16):
    """DXT1 -> RGB (top mip lang). v22: sinusuportahan ang w/h na hindi multiple ng 4."""
    bw, bh = (w + 3) // 4, (h + 3) // 4
    need = bw * bh * 8
    if len(data) < need:
        raise SystemExit(f"Kulang ang DXT1 data: kailangan {need}, meron {len(data)}")
    arr = np.frombuffer(bytes(data[:need]), np.uint8).reshape(bh, bw, 8)
    out = np.zeros((bh * 4, bw * 4, 3), np.uint8)
    for r0 in range(0, bh, chunk_rows):
        blk = arr[r0:r0 + chunk_rows].reshape(-1, 8)
        c0 = blk[:, 0].astype(np.uint32) | (blk[:, 1].astype(np.uint32) << 8)
        c1 = blk[:, 2].astype(np.uint32) | (blk[:, 3].astype(np.uint32) << 8)
        idx = (blk[:, 4].astype(np.uint32) | (blk[:, 5].astype(np.uint32) << 8) |
               (blk[:, 6].astype(np.uint32) << 16) | (blk[:, 7].astype(np.uint32) << 24))

        def un(c):
            r, g, b = (c >> 11) & 31, (c >> 5) & 63, c & 31
            return np.stack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)], 1).astype(np.int16)
        C0, C1 = un(c0), un(c1)
        pal = np.zeros((len(blk), 4, 3), np.int16)
        pal[:, 0], pal[:, 1] = C0, C1
        four = (c0 > c1)[:, None]
        pal[:, 2] = np.where(four, (2 * C0 + C1) // 3, (C0 + C1) // 2)
        pal[:, 3] = np.where(four, (C0 + 2 * C1) // 3, 0)
        sel = np.stack([(idx >> (2 * p)) & 3 for p in range(16)], 1).astype(np.int64)
        px = np.take_along_axis(pal, sel[:, :, None].repeat(3, 2), axis=1)
        rows = min(chunk_rows, bh - r0)
        px = px.reshape(rows, bw, 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(rows * 4, bw * 4, 3)
        out[r0 * 4:r0 * 4 + rows * 4] = px.astype(np.uint8)
    return np.ascontiguousarray(out[:h, :w])


def decode_k14_rgb(data, w, h, fmt):
    if fmt == 'DXT1':
        return decode_dxt1_rgb(data, w, h)
    if fmt == 'DXT5':
        return decode_dxt5_rgb(data, w, h)
    if fmt == 'BGRA':
        need = w * h * 4
        if len(data) < need:
            raise SystemExit(f"Kulang ang BGRA data: kailangan {need}, meron {len(data)}")
        a = np.frombuffer(bytes(data[:need]), np.uint8).reshape(h, w, 4)
        return np.ascontiguousarray(a[..., [2, 1, 0]])
    raise SystemExit(f"Hindi suportadong format ng 2K14 texture: {fmt}")


def decode_k14_alpha(data, w, h, fmt):
    """v22: ALPHA channel ng 2K14 texture ayon sa FORMAT nito. DXT5 = alpha block; BGRA (A8R8G8B8,
    byte order B,G,R,A) = ika-4 na byte; DXT1 = walang alpha (returns None)."""
    if fmt == 'DXT5':
        return decode_dxt5_alpha(data, w, h)
    if fmt == 'BGRA':
        need = w * h * 4
        if len(data) < need:
            raise SystemExit(f"Kulang ang BGRA data: kailangan {need}, meron {len(data)}")
        a = np.frombuffer(bytes(data[:need]), np.uint8).reshape(h, w, 4)
        return np.ascontiguousarray(a[..., 3])
    return None


GAME_LOD2_MATERIAL_LAYOUT = (0, 4, 4)     # karaniwan sa 2K20: walang roll, buong imahe pababa 4px (sa 64px)


def _auto_square_crop(src, tile_index=0):
    """v13: kung hindi parisukat ang nahanap na 2K14 texture, huwag basta i-squish (nagpapa-warp/
    guhit-guhit lalo na sa maliit na lod2). Sa halip, AUTO-CROP sa isang parisukat na piraso:
    - kung ang mas mahabang gilid ay eksaktong multiple ng maikling gilid (hal. 4096x2048 = 2x
      magkatabing 2048x2048 na parisukat, karaniwan dahil dalawang magkatulad/mirrored na kopya
      magkatabi), hatiin sa mga parisukat na 'tile' at kunin ang tile #tile_index (default 0 =
      unang/kaliwang tile; gamitin ang --k14-material-tile para pumili ng ibang tile).
    - kung hindi eksaktong multiple, center-crop na lang sa maikling gilid.
    Returns (square_array, paglalarawan)."""
    h, w = src.shape[:2]
    if w == h:
        return src, "parisukat na (walang crop)"
    if w > h and w % h == 0:
        k = w // h
        ti = max(0, min(tile_index, k - 1))
        x0 = ti * h
        return src[:, x0:x0 + h], f"{k} magkatabing {h}x{h} na parisukat na tile - kinuha tile #{ti}"
    if h > w and h % w == 0:
        k = h // w
        ti = max(0, min(tile_index, k - 1))
        y0 = ti * w
        return src[y0:y0 + w, :], f"{k} magkapatong na {w}x{w} na parisukat na tile - kinuha tile #{ti}"
    s = min(w, h)
    x0, y0 = (w - s) // 2, (h - s) // 2
    return src[y0:y0 + s, x0:x0 + s], f"hindi eksaktong multiple - center-crop sa {s}x{s}"


def extract_material_texture(src_raw, s_hdr, s0, s1, d1, maps, manual_off=None, tile_index=0,
                              retone_mu=None, shade_n=0, balance=None, skin_gain=1.0):
    """Kunin MISMO ang material texture ng 2K14 (resource 27a62111) -> material/lo_material/
    lod2_material ng 2K20. Walang retone / auto tone ng kulay bilang default. (--material-tex
    extract, default) v13: kung hindi parisukat ang nahanap na resource (madalas atlas na may
    magkatabing tiles), AUTO-CROP muna sa isang parisukat na tile (walang pag-warp/stretch) bago
    i-resize pababa - tingnan ang _auto_square_crop().
    v19 (--Retone): retone_mu (opsyonal) = ORIHINAL/default na kulay ng material ng target - kung
    ibinigay, ang HUGIS/detalye ay mula pa rin sa 2K14 pero ang TONO ay na-retone papunta dito
    (retone_material, relative gain). shade_n (opsyonal, -10..10, hindi ginagamit kung may
    retone_mu) = direktang pagpapadilim/pagpapaputi ng tono (shade_shift)."""
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("Kailangan ng Pillow:  pip install pillow")
    tex = list_k14_textures(src_raw, s_hdr, s0, len(s1), seg1=s1)
    print("  mga texture ng 2K14: " + ", ".join(
        f"{t['name']}={t['w']}x{t['h']} {t['fmt']}@seg1+{t['off']:#x}" for t in tex))
    by_hash = [t for t in tex if t['name'] == K14_MATERIAL_HASH]
    by_shape = [t for t in tex if t['w'] == 512 and t['h'] == 512 and t['fmt'] == 'DXT1']
    if manual_off is not None:
        t = dict((by_hash or by_shape or [{'name': 'manual', 'fmt': 'DXT1', 'w': 512, 'h': 512}])[0])
        t['off'] = manual_off
        how = "manual, --k14-material-off"
    elif by_hash:
        t, how = by_hash[0], f"resource {K14_MATERIAL_HASH} sa resource table ng 2K14"
    elif by_shape:
        t, how = by_shape[0], "512x512 DXT1 sa resource table ng 2K14 (walang resource 27a62111)"
    else:
        print("  BABALA: walang nahanap na material texture (resource 27a62111 / 512x512 DXT1) sa 2K14 - "
              "HINDI ginalaw ang material ng target. (Puwedeng ituro nang manual gamit ang --k14-material-off.)")
        return []
    print(f"  2K14 material: {t['w']}x{t['h']} {t['fmt']} @ seg1+{t['off']:#x}  (nakuha sa: {how})")
    src_full = decode_k14_rgb(s1[t['off']:], t['w'], t['h'], t['fmt'])
    if src_full.shape[0] != src_full.shape[1]:
        src, how_sq = _auto_square_crop(src_full, tile_index)
        print(f"  (auto-resize) hindi parisukat ang nahanap ({src_full.shape[1]}x{src_full.shape[0]}) - "
              f"{how_sq} -> {src.shape[1]}x{src.shape[0]}  (walang warp/stretch; "
              f"gamitin ang --k14-material-tile para pumili ng ibang tile kung may iba pang piraso)")
    else:
        src = src_full
    print(f"  (sanity) average color {np.round(src.reshape(-1, 3).mean(0), 1)}  std {src.std():.1f}")
    if src.std() < 4:
        print("  BABALA: halos flat ang na-locate na texture - baka hindi ito ang tamang material. "
              "Gamitin ang --k14-material-off kung may alam kang ibang offset.")
    if balance is not None:
        tgt_, S_ = balance
        med_ = np.maximum(np.median(src.reshape(-1, 3), axis=0), 4.0)
        mu_ = np.exp((1.0 - S_) * np.log(med_) + S_ * np.log(np.maximum(np.asarray(tgt_, dtype=np.float64), 4.0)))
        src = retone_material(src, mu_)
        print(f"  --balance {S_:g}: material (braso/katawan) {np.round(med_).astype(int).tolist()} -> {np.round(np.median(src.reshape(-1, 3), 0)).astype(int).tolist()} "
              f"(target: kulay ng balat ng mukha ng 2K14 x ratio = {np.round(tgt_).astype(int).tolist()}) - hugis/detalye ng material ay hindi nagbago")
    if retone_mu is not None:
        src = retone_material(src, retone_mu)
        print(f"  --Retone: material mula 2K14 (hugis/detalye pa rin mula rito) ay na-retone papunta "
              f"sa EKSAKTONG kulay ng ORIHINAL/default na material ng target: "
              f"{np.round(retone_mu, 1)}  (bagong median {np.round(np.median(src.reshape(-1, 3), 0), 1)})")
    elif shade_n:
        src = shade_shift(src, shade_n)
        dark_or_light = "mas maitim" if shade_n < 0 else "mas maputi"
        print(f"  --Retone material {shade_n}: pinalitan ang tono ng material mula 2K14 ({dark_or_light}, "
              f"magnitude {abs(shade_n)}/10; bagong median {np.round(np.median(src.reshape(-1, 3), 0), 1)})")
    if skin_gain and abs(float(skin_gain) - 1.0) > 1e-6:
        med_g = np.maximum(np.median(src.reshape(-1, 3), axis=0), 4.0)
        src = retone_material(src, np.clip(med_g * float(skin_gain), 4.0, 250.0))
        print(f"  --skin-gain {float(skin_gain):g}: material (braso/katawan) {np.round(med_g).astype(int).tolist()} -> "
              f"{np.round(np.median(src.reshape(-1, 3), 0)).astype(int).tolist()} (kasabay ng mukha, para magkatugma pa rin)")
    img = Image.fromarray(src, 'RGB')

    layout = (0, 0, 0)
    if 'material' in maps and 'lod2_material' in maps:
        found, eb, e0 = detect_lod2_layout(d1, maps, 'material', 'lod2_material')   # bago mapalitan ang target
        print(f"  (info) orihinal na lod2 material ng target: roll {found[0]}px, kaliwa pababa {found[1]}px, "
              f"kanan pababa {found[2]}px  (error {eb:.1f} vs {e0:.1f} kung walang ayos)")
        layout = found if eb < 0.5 * e0 else GAME_LOD2_MATERIAL_LAYOUT
        if layout is GAME_LOD2_MATERIAL_LAYOUT:
            print("  (hindi malinaw ang layout ng target; gagamitin ang karaniwang layout ng laro)")

    done = []
    for name, size in (('material', 256), ('lo_material', 128), ('lod2_material', 64)):
        if name not in maps:
            print(f"  (skip) {name}: wala sa target")
            continue
        o, w, h, fmt = maps[name]
        if _HD_PASS:
            size = w
        if (w, h, fmt) != (size, size, 'etcrgb8'):
            print(f"  (skip) {name}: hindi inaasahang format/size ({w}x{h} {fmt})")
            continue
        if src.shape[0] == size and src.shape[1] == size:
            arr = src
        else:
            arr = np.asarray(img.resize((size, size), _hd_flt(img.size[0], size)), dtype=np.uint8)
        if name == 'lod2_material':
            arr = apply_lod2_layout(arr, *layout)
        enc = encode_etcrgb8_image(arr)
        d1[o:o + len(enc)] = enc
        dec = _decode(bytes(d1[o:]), w, h, fmt)
        print(f"  material texture {name}: {size}x{size} na-encode (extract, walang auto tone; encode error MAE "
              f"{np.abs(dec.astype(float) - arr.astype(float)).mean():.2f}; median RGB "
              f"{np.round(np.median(dec.reshape(-1, 3), 0), 0)})")
        done.append(name)
    return done


# --- NORMAL MAP TEXTURE: dalawang paraan.
#   (a) v16, BAGONG DEFAULT (--normal-tex diffuse): GENERATE mula sa buong-resolution na 2K14
#       diffuse (Sobel height-to-normal, multi-level) - tingnan ang v16 sa itaas ng file.
#   (b) v15, opt-in (--normal-tex extract): LITERAL na kinukuha mula sa 2K14 resource 7ec1fc55,
#       kapareho ng paraan ng MATERIAL - tingnan ang v15 sa itaas ng file para sa buong paliwanag
#       kung paano na-verify ang G=X / Alpha=Y na pagmamapa ng 2K14 DXT5 normal.
# Parehong paraan ay nagtatapos sa parehong _write_normal_maps() tail (BOX resize 256/128/64, lod2
# layout, encode_rg88raw_image).
K14_NORMAL_HASH = '7ec1fc55'


def _write_normal_maps(xy, d1, maps, source_tag):
    """Isulat ang xy (HxWx3 uint8; X sa channel 0, Y sa channel 1, channel 2 hindi ginagamit) papunta
    sa normal/lo_normal/lod2_normal ng target: BOX resize sa 256/128/64, sinusunod ang lod2 layout ng
    orihinal na target (tulad ng material/diffuse), tapos i-encode bilang rg88raw. Shared tail ito ng
    parehong extract (v15) at generate-mula-sa-diffuse (v16) na paraan - source_tag lang ang
    pagkakaiba sa log message bawat isa."""
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("Kailangan ng Pillow:  pip install pillow")
    img = Image.fromarray(xy, 'RGB')

    layout = (0, 0, 0)
    if 'normal' in maps and 'lod2_normal' in maps:
        found, eb, e0 = detect_lod2_layout(d1, maps, 'normal', 'lod2_normal')   # bago mapalitan ang target
        print(f"  (info) orihinal na lod2 normal ng target: roll {found[0]}px, kaliwa pababa {found[1]}px, "
              f"kanan pababa {found[2]}px  (error {eb:.1f} vs {e0:.1f} kung walang ayos)")
        layout = found if eb < 0.5 * e0 else GAME_LOD2_MATERIAL_LAYOUT
        if layout is GAME_LOD2_MATERIAL_LAYOUT:
            print("  (hindi malinaw ang layout ng target; gagamitin ang karaniwang layout ng laro)")

    done = []
    for name, size in (('normal', 256), ('lo_normal', 128), ('lod2_normal', 64)):
        if name not in maps:
            print(f"  (skip) {name}: wala sa target")
            continue
        o, w, h, fmt = maps[name]
        if _HD_PASS:
            size = w
        if (w, h, fmt) != (size, size, 'rg88raw'):
            print(f"  (skip) {name}: hindi inaasahang format/size ({w}x{h} {fmt})")
            continue
        if xy.shape[0] == size and xy.shape[1] == size:
            arr = xy
        else:
            arr = np.asarray(img.resize((size, size), _hd_flt(img.size[0], size)), dtype=np.uint8)
        if name == 'lod2_normal':
            arr = apply_lod2_layout(arr, *layout)
        enc = encode_rg88raw_image(arr)
        d1[o:o + len(enc)] = enc
        dec = _decode(bytes(d1[o:]), w, h, fmt)
        print(f"  normal texture {name}: {size}x{size} na-encode ({source_tag}; "
              f"X {arr[..., 0].astype(float).mean():.1f}, Y {arr[..., 1].astype(float).mean():.1f})")
        done.append(name)
    return done


def extract_normal_texture(src_raw, s_hdr, s0, s1, d1, maps, manual_off=None, tile_index=0):
    """Kunin MISMO ang normal map ng 2K14 (resource 7ec1fc55) -> normal/lo_normal/lod2_normal ng
    2K20. G channel (RGB block) ng 2K14 DXT5 = X, Alpha channel = Y (tingnan ang v15 sa itaas).
    Walang retone; direktang byte copy lang (parehong 0-255 unsigned-normalized na representasyon).
    Kapareho ng material (v13), AUTO-CROP muna kung hindi parisukat ang nahanap na resource."""
    tex = list_k14_textures(src_raw, s_hdr, s0, len(s1), seg1=s1)
    by_hash = [t for t in tex if t['name'] == K14_NORMAL_HASH]
    by_shape = [t for t in tex if t['fmt'] == 'DXT5' and t['w'] == t['h']
                and t['name'] not in ('6a482dae', '51c65d83')]
    if manual_off is not None:
        t = dict((by_hash or by_shape or [{'name': 'manual', 'fmt': 'DXT5', 'w': 512, 'h': 512}])[0])
        t['off'] = manual_off
        how = "manual, --k14-normal-off"
    elif by_hash:
        t, how = by_hash[0], f"resource {K14_NORMAL_HASH} sa resource table ng 2K14"
    elif by_shape:
        t, how = by_shape[0], "parisukat na DXT5 (maliban sa diffuse/hairmask) sa resource table ng 2K14"
    else:
        print("  BABALA: walang nahanap na normal map (resource 7ec1fc55) sa 2K14 - "
              "HINDI ginalaw ang normal ng target. (Puwedeng ituro nang manual gamit ang --k14-normal-off.)")
        return []
    print(f"  2K14 normal: {t['w']}x{t['h']} {t['fmt']} @ seg1+{t['off']:#x}  (nakuha sa: {how})")
    if t['fmt'] != 'DXT5':
        print(f"  BABALA: ang G=X/Alpha=Y na pagmamapa ay para sa DXT5 lang (ito ay {t['fmt']}) - "
              "HINDI ginalaw ang normal ng target. Gamitin ang --normal-tex diffuse.")
        return []
    data = s1[t['off']:]
    rgb_full = decode_dxt5_rgb(data, t['w'], t['h'])
    alpha_full = decode_dxt5_alpha(data, t['w'], t['h'])
    xy_full = np.zeros((t['h'], t['w'], 3), np.uint8)
    xy_full[..., 0] = rgb_full[..., 1]      # G -> X
    xy_full[..., 1] = alpha_full            # Alpha -> Y
    if xy_full.shape[0] != xy_full.shape[1]:
        xy, how_sq = _auto_square_crop(xy_full, tile_index)
        print(f"  (auto-resize) hindi parisukat ang nahanap ({xy_full.shape[1]}x{xy_full.shape[0]}) - "
              f"{how_sq} -> {xy.shape[1]}x{xy.shape[0]}  (walang warp/stretch; "
              f"gamitin ang --k14-normal-tile para pumili ng ibang tile kung may iba pang piraso)")
    else:
        xy = xy_full
    print(f"  (sanity) X mean {xy[..., 0].mean():.1f} std {xy[..., 0].std():.1f}; "
          f"Y mean {xy[..., 1].mean():.1f} std {xy[..., 1].std():.1f}  (dapat malapit sa 127 kung "
          f"gitna ang average na direksyon, may kaunting pagbabago per-pixel)")
    if xy[..., 0].std() < 2 and xy[..., 1].std() < 2:
        print("  BABALA: halos flat ang na-locate na normal texture - baka hindi ito ang tamang "
              "normal map. Gamitin ang --k14-normal-off kung may alam kang ibang offset.")
    return _write_normal_maps(xy, d1, maps, "extract, direktang G->X/Alpha->Y")


# --- NORMAL MAP MULA SA DIFFUSE (v16, BAGONG DEFAULT --normal-tex diffuse): tingnan ang v16 sa
# itaas ng file para sa buong paliwanag ng algorithm at mga parameter.
def _sobel_gradient(height):
    """3x3 Sobel operator (tanging suportadong --normal-filter sa ngayon) - ibinabalik ang dx
    (pahalang) at dy (pabatikal) na gradient ng height (2D float array, anumang sukat), na-normalize
    (hinati sa 8, ang kabuuan ng absolute na weight ng kernel) para malapit sa tunay na slope bawat
    pixel. 'edge' padding sa gilid para walang artifact sa hangganan ng texture."""
    h = np.pad(height, 1, mode='edge')
    a00, a01, a02 = h[0:-2, 0:-2], h[0:-2, 1:-1], h[0:-2, 2:]
    a10, a12 = h[1:-1, 0:-2], h[1:-1, 2:]
    a20, a21, a22 = h[2:, 0:-2], h[2:, 1:-1], h[2:, 2:]
    dx = ((a02 + 2 * a12 + a22) - (a00 + 2 * a10 + a20)) / 8.0
    dy = ((a20 + 2 * a21 + a22) - (a00 + 2 * a01 + a02)) / 8.0
    return dx, dy


def generate_normal_from_diffuse(diffuse_rgb, strength=3, level=3, blur_sharp=0.0, filter_name='sobel'):
    """Gumawa ng SYNTHETIC normal map (HxWx3 uint8; X=channel0, Y=channel1, channel2=0/hindi
    ginagamit - parehong convention ng extract_normal_texture) mula sa 'height' (luminance) ng
    diffuse_rgb (HxWx3 uint8), gamit ang Sobel gradient na pinagsama sa MARAMING ANTAS ng image
    pyramid (0..level, bawat antas ay kalahati ng resolution ng nauna) para may kasamang parehong
    pino at malawak na detalye. Tingnan ang v16 sa itaas ng file para sa buong paliwanag."""
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("Kailangan ng Pillow:  pip install pillow")
    if filter_name != 'sobel':
        raise SystemExit(f"--normal-filter {filter_name}: hindi pa suportado (Sobel lang sa ngayon).")
    h0, w0 = diffuse_rgb.shape[0], diffuse_rgb.shape[1]
    height = (diffuse_rgb.astype(np.float64) * np.array([0.299, 0.587, 0.114])).sum(-1) / 255.0

    if blur_sharp < 0:
        height = _box_blur(height, max(1, round(-blur_sharp)))
    elif blur_sharp > 0:
        blurred = _box_blur(height, max(1, round(blur_sharp)))
        height = np.clip(height + blur_sharp * (height - blurred), 0.0, 1.0)   # unsharp mask

    n_levels = max(1, int(level) + 1)
    dx_total = np.zeros((h0, w0), np.float64)
    dy_total = np.zeros((h0, w0), np.float64)
    cur = height
    weight = 1.0
    for lvl in range(n_levels):
        dx, dy = _sobel_gradient(cur)
        if cur.shape != (h0, w0):
            dx = np.asarray(Image.fromarray(dx.astype(np.float32), 'F')
                             .resize((w0, h0), Image.Resampling.BILINEAR), np.float64)
            dy = np.asarray(Image.fromarray(dy.astype(np.float32), 'F')
                             .resize((w0, h0), Image.Resampling.BILINEAR), np.float64)
        # v17 FIX: weighted SUM, hindi AVERAGE - ang pinong (level 0, full-res) na antas ang may
        # PINAKAMALAKING timbang (1.0) kaya DOMINANTE pa rin ito (pores/hairline/wrinkle detail);
        # bawat mas magaspang na antas ay dagdag lang (kalahati ng timbang ng nauna) na malawak/
        # macro na undulation SA IBABAW ng pinong detalye - hindi ito NAGDIDILUTE gaya ng dati
        # (dating BUG: hinati sa BILANG ng antas [/=10 sa level=9] - kaya lumalabas na LUMALAMBOT
        # sa halip na LUMALALIM ang resulta habang pinapataas ang --normal-level).
        dx_total += weight * dx
        dy_total += weight * dy
        weight *= 0.5
        if lvl < n_levels - 1:
            nh, nw = cur.shape[0] // 2, cur.shape[1] // 2
            if nh < 2 or nw < 2:
                n_levels = lvl + 1
                break
            cur = np.asarray(Image.fromarray(cur.astype(np.float32), 'F')
                              .resize((nw, nh), Image.Resampling.BOX), np.float64)

    nx = -dx_total * strength
    ny = -dy_total * strength
    nz = np.ones_like(nx)
    mag = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny = nx / mag, ny / mag        # unit vector; X/Y/Z lahat sa -1..+1 (Zrange -1..+1)

    print(f"  normal mula sa diffuse: {w0}x{h0} height (luminance ng diffuse), Sobel, "
          f"level {level} ({n_levels} antas ng pyramid), strength {strength}, blur/sharp {blur_sharp}")
    print(f"  (sanity) dx std {dx_total.std():.4f}, dy std {dy_total.std():.4f} bago i-strength "
          "(dapat maliit pero hindi zero - flat na diffuse dito = flat na normal)")

    xy = np.zeros((h0, w0, 3), np.uint8)
    xy[..., 0] = np.clip(np.round((nx * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    xy[..., 1] = np.clip(np.round((ny * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    return xy


def normal_from_diffuse_and_write(diffuse_rgb, d1, maps, strength=3, level=3, blur_sharp=0.0,
                                   filter_name='sobel', beard=None):
    """Buuin (generate_normal_from_diffuse) at isulat (_write_normal_maps) ang normal map mula sa
    diffuse - ito ang tinatawag ng convert_texture() kapag --normal-tex diffuse (BAGONG DEFAULT)."""
    xy = generate_normal_from_diffuse(diffuse_rgb, strength, level, blur_sharp, filter_name)
    if beard is not None:
        from PIL import Image
        cov, rgb256, bstr = beard
        _S = rgb256.shape[0]                                 # 256 sa pass 1; 512 sa hd pass
        xy256 = np.asarray(Image.fromarray(xy, 'RGB').resize((_S, _S), Image.Resampling.BOX), dtype=np.uint8)
        xy = beard_relief_normal(xy256, rgb256, cov, strength=bstr * 3.0, radius=2.0 * _S / 256.0)
        print(f"  normal: dinagdagan ng relief ng hibla sa loob ng balbas (--beard-normal {bstr})")
    return _write_normal_maps(xy, d1, maps, f"generate mula sa diffuse, Sobel level {level} strength {strength}")


PORTRAIT_TYPE = bytes.fromhex('5d9b6ce2')   # type ng named resource sa header (v14)


def parse_resource_table(raw, hdr_size):
    """Basahin ang listahan ng named resources sa header (name[4] + type[4] + count(8) + desc_off(8) +
    seg1_off(8), bawat 32 bytes) ng 2K20-style na .iff. Sinisipat ang buong header (hindi ipinapalagay ang
    eksaktong posisyon ng simula ng talahanayan) para tumakbo kahit magkaiba ang laki ng header ng ibang
    target file."""
    h = raw[:hdr_size]
    hb = np.frombuffer(h[:len(h) // 8 * 8], '<u8')
    out = []
    for i in range(len(hb) - 2):
        if hb[i] != 2:
            continue
        desc, seg1off = int(hb[i + 1]), int(hb[i + 2])
        off = i * 8 - 8
        if off < 0 or off + 32 > len(h):
            continue
        name, typ = h[off:off + 4], h[off + 4:off + 8]
        out.append({'name': name, 'type': typ, 'count': 2, 'desc': desc, 'seg1off': seg1off, 'hdr_off': off})
    return out


def locate_portrait_resource(raw, hdr_size, d1, manual_off=None):
    """Hanapin ang resource (v14 discovery) na isang buong ETC2_RGBA8 mip chain (512x256 -> 8x4, 2 magkatabing
    256x256 na kopya bawat antas) na GINAGAMIT ng laro para sa bench/menu/zoomed-out na view ng ulo. Ito ang
    'LoHead'-tulad na piraso na dating akala ay hiwalay na mesh - texture/portrait pala, at hindi nagagalaw
    ng lumang script kaya bumabalik sa DATING mukha ng target kapag naka-bench.
    Paraan: hanapin sa resource table ang entry na may type PORTRAIT_TYPE at seg1off != 0 (may laman, di tulad
    ng ibang slot na 0/0 = walang laman), pagkatapos i-sanity-check sa pamamagitan ng pag-decode at pagtingin
    kung may sapat na detalye (hindi patag)."""
    if manual_off is not None:
        return manual_off, "manual, --portrait-off"
    for e in parse_resource_table(raw, hdr_size):
        if e['type'] == PORTRAIT_TYPE and e['seg1off'] != 0:
            off = e['seg1off']
            need = 512 * 256 * 2   # RGBA (alpha+color blocks) para sa 512x256 etc2
            if off + need > len(d1):
                continue
            try:
                test = decode_etc2_image(bytes(d1[off:off + 512 * 256]), 512, 256)
            except Exception:
                continue
            if test.std() > 10:
                return off, f"resource {e['name'].hex()} sa resource table (type {PORTRAIT_TYPE.hex()})"
    # fallback: alam na offset sa file na ginamit sa pagtuklas nito (v14) - baka iba sa ibang target
    fallback = 95584
    if fallback + 512 * 256 * 2 <= len(d1):
        print(f"  BABALA: hindi nahanap sa resource table ang portrait resource - gagamitin ang "
              f"kilalang offset {fallback:#x} (baka mali kung ibang target file ito).")
        return fallback, "fallback offset (v14, hindi galing sa resource table)"
    return None, None


PORTRAIT_MIP_LEVELS = 7   # 512x256, 256x128, 128x64, 64x32, 32x16, 16x8, 8x4


def convert_portrait_texture(hi, hi_alpha, d1, off):
    """Isulat ang bagong BENCH/MENU PORTRAIT (v14) - buong mip chain (512x256 hanggang 8x4, bawat antas ay 2
    magkatabing kopya ng parehong mukha) - gamit ang BAGONG na-convert na 'hi' diffuse (256x256, mula 2K14)
    at ang kaakibat nitong alpha (hair mask). Kung walang hi_alpha (--hair-alpha keep), iniingatan na lang
    ang LUMANG alpha sa bawat antas (preserve_alpha_from) - hindi na binubuo ang alpha mula sa wala."""
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("Kailangan ng Pillow:  pip install pillow")
    base_rgb = np.concatenate([hi, hi], axis=1)                      # 512x256, 2 magkatabing kopya
    base_a = np.concatenate([hi_alpha, hi_alpha], axis=1) if hi_alpha is not None else None
    rgb_img = Image.fromarray(base_rgb, 'RGB')
    a_img = Image.fromarray(base_a, 'L') if base_a is not None else None
    w, h = 512, 256
    cur = off
    total_mae = []
    for lvl in range(PORTRAIT_MIP_LEVELS):
        need = w * h
        if cur + need * 2 > len(d1):
            print(f"  (huminto sa antas {lvl}: {w}x{h}) - wala nang puwang sa file.")
            break
        arr = np.asarray(rgb_img.resize((w, h), Image.Resampling.BOX), dtype=np.uint8)
        arr_a = np.asarray(a_img.resize((w, h), Image.Resampling.BOX), dtype=np.uint8) if a_img is not None else None
        old_bytes = bytes(d1[cur:cur + need])
        enc = encode_etc2_image(arr, preserve_alpha_from=old_bytes, alpha=arr_a)
        d1[cur:cur + len(enc)] = enc
        dec = decode_etc2_image(bytes(d1[cur:]), w, h)
        total_mae.append(np.abs(dec.astype(float) - arr.astype(float)).mean())
        cur += need
        w //= 2
        h //= 2
    print(f"  portrait (bench/menu, v14 discovery): {PORTRAIT_MIP_LEVELS} antas na mip mula 512x256 hanggang "
          f"{w * 2}x{h * 2} @ seg1+{off:#x}, na-encode mula sa bagong mukha "
          f"(avg encode error MAE {np.mean(total_mae):.2f}; {'may sariling bagong alpha' if base_a is not None else 'iniingatan ang lumang alpha'})")
    return ['portrait'], cur


def _lomesh_rec_score(d1, s, nverts, exact32767=True):
    """Iskor ng isang kandidatong simula ng record block: (fraction ng record na may dominanteng value sa byte
    offset 6 [ang w=32767 flag], bilang ng 'junk' na record na puro zero). Mas mataas ang una, mas mababa ang
    pangalawa = mas tama."""
    if s < 0 or s + 36 * nverts > len(d1):
        return None
    a = np.frombuffer(bytes(d1[s:s + 36 * nverts]), dtype=np.uint8)
    idx = 6 + np.arange(nverts) * 36
    wv = a[idx].astype(np.int32) | (a[idx + 1].astype(np.int32) << 8)
    wv = np.where(wv >= 32768, wv - 65536, wv)
    if exact32767:
        top = int((wv == 32767).sum())              # ang tunay na marka ng vertex record (w = 32767)
    else:
        _, counts = np.unique(wv, return_counts=True)
        top = int(counts.max())                      # dating gawi: kahit anong dominanteng value
    junk = int((~a.reshape(nverts, 36).any(axis=1)).sum())
    return float(top) / nverts, junk


def locate_lomesh(d1, mip_end):
    """Hanapin ang index buffer (maliliit na u16 value, karaniwang <4000) simula sa dulo ng portrait mip
    chain (mip_end), pagkatapos ay ang 36-byte-per-vertex na record block kasunod nito (v14b discovery:
    ang TUNAY na 3D mesh - ulo+buhok - na ginagamit sa bench/menu, hiwalay sa 2D portrait image).
    x,y,z (SNORM16) ay nasa unang 6 bytes ng bawat 36-byte record; ang natitira (weight/bone/uv, atbp.)
    ay hindi natin ginagalaw dahil hindi pa lubusang naiintindihan.
    v22 FIX: hindi laging TUMPAK na dulo ng index buffer ang dulo ng 'run' ng maliliit na u16 - kapag maliit
    (<4000) ang x (minsan pati y/z) ng UNANG vertex, nasasama ito sa run, kaya ang record block ay nagsisimula
    nang 2-6 bytes BAGO ang dulo ng run (sa png2k20.IFF: 2 bytes bago, x=428). Dati'y ipinapalagay na eksaktong
    dulo ng run ang simula (kaya laging bumabagsak ang sanity check at hindi na-a-update ang lo-mesh).
    Ngayon: sinusubukan ang ilang kandidatong simula (run_end-6 ... run_end+72) at pinipili ang may pinakamataas
    na consistency ng w=32767 flag, tapos ang pinakakaunting 'junk' (puro zero) na record, tapos ang pinakamaaga;
    ang nverts ay kinukuwenta lang mula sa index buffer BAGO ang napiling simula (hindi kasama ang nasamang x)."""
    window = bytes(d1[mip_end:mip_end + 20000])
    u16 = np.frombuffer(window[:len(window) // 2 * 2], '<u2')
    small = u16 < 4000
    i, run_start, run_len = 0, None, 0
    while i < len(small):
        if small[i]:
            j = i
            while j < len(small) and small[j]:
                j += 1
            if j - i >= 50:
                run_start, run_len = i, j - i
                break
            i = j
        else:
            i += 1
    if run_start is None:
        return None
    run_end = mip_end + (run_start + run_len) * 2
    best = None
    for s in range(run_end - 6, run_end + 74, 2):
        # nverts para sa kandidatong ito: max index sa index buffer na nasa ilalim (bago) ng s
        n_words = max(0, min(run_len, (s - mip_end) // 2 - run_start))
        if n_words < 50:
            continue
        nv = int(u16[run_start:run_start + n_words].max()) + 1
        sc = _lomesh_rec_score(d1, s, nv)
        if sc is None or sc[0] < 0.7:
            continue
        key = (-round(sc[0], 2), sc[1], s)
        if best is None or key < best[0]:
            best = (key, s, nv, n_words)
    if best is None:
        # fallback: dating gawi (eksaktong dulo ng run, kahit anong dominanteng value sa offset 6) - para sa
        # target na hindi gumagamit ng w=32767 sa lo-mesh
        nv = int(u16[run_start:run_start + run_len].max()) + 1
        sc = _lomesh_rec_score(d1, run_end, nv, exact32767=False)
        if sc is None or sc[0] < 0.7:
            return None
        best = ((0, 0, run_end), run_end, nv, run_len)
    _, rec_start, nverts, n_words = best
    delta = rec_start - run_end
    if delta != 0:
        print(f"    (lo-mesh: nagsisimula ang record block {delta:+d} bytes mula sa dulo ng index run; "
              f"inayos ang pagkakabasa)")
    # kunin din ang triangle list (para sa Laplacian smoothing ng displacement, v14e) - alisin ang mga
    # tila-artifact na tatsulok (napakahaba ang gilid, malamang mali ang pagkakabasa sa hangganan ng
    # magkahiwalay na strip segment sa loob ng index buffer)
    lo_idx = u16[run_start:run_start + n_words]
    lo_idx = lo_idx[lo_idx < nverts]
    tris = np.array(strip_to_tris(lo_idx), dtype=np.int64)
    if len(tris) > 0:
        pts = read_lomesh_xyz(d1, rec_start, nverts)
        p = pts[tris]
        e1 = np.linalg.norm(p[:, 0] - p[:, 1], axis=1)
        e2 = np.linalg.norm(p[:, 1] - p[:, 2], axis=1)
        e3 = np.linalg.norm(p[:, 2] - p[:, 0], axis=1)
        med = np.median(np.concatenate([e1, e2, e3])) or 1.0
        ok = (e1 < med * 3) & (e2 < med * 3) & (e3 < med * 3)
        tris = tris[ok]
    return rec_start, nverts, tris


def read_lomesh_xyz(d1, rec_start, nverts):
    a = np.frombuffer(bytes(d1[rec_start:rec_start + 36 * nverts]), dtype=np.uint8)
    out = np.zeros((nverts, 3), dtype=np.float64)
    for k, o in enumerate((0, 2, 4)):
        idx = o + np.arange(nverts) * 36
        v = a[idx].astype(np.int32) | (a[idx + 1].astype(np.int32) << 8)
        out[:, k] = np.where(v >= 32768, v - 65536, v)
    return out


def laplacian_smooth_disp(disp, tris, nverts, iters=4, alpha=0.5):
    """Pakinisin ang displacement field gamit ang SARILING topology ng mesh (mula sa triangle list) - bawat
    vertex ay hinahalo (alpha) sa average ng mga displacement ng kanyang kapitbahay (Laplacian smoothing).
    Kinakailangan (v14e) dahil ang per-vertex na k-NN follow ay maaaring magbunga ng magkaibang displacement
    sa magkatabing vertices (ingay), na nagreresulta sa magulong/jagged na ibabaw - lalo na sa likod ng ulo/
    buhok, base sa side-view na visual check."""
    neigh = [set() for _ in range(nverts)]
    for a, b, c in tris:
        a, b, c = int(a), int(b), int(c)
        neigh[a].update((b, c)); neigh[b].update((a, c)); neigh[c].update((a, b))
    idx_lists = [np.array(sorted(s), dtype=int) if s else None for s in neigh]
    f = disp.copy()
    for _ in range(iters):
        new = f.copy()
        for i, ns in enumerate(idx_lists):
            if ns is not None:
                new[i] = (1 - alpha) * f[i] + alpha * f[ns].mean(0)
        f = new
    return f


def transfer_lomesh_shape(d1, rec_start, nverts, hi_old, hi_new, lo_tris=None, hair_idx=None, k=6, k_search=20,
                           smooth_iters=4, smooth_alpha=0.5):
    """I-deform ang Lo-mesh (ulo+buhok, hiwalay na 3D mesh sa loob ng portrait resource, v14e) gamit ang
    PAREHONG displacement field na ginamit na ng transfer_shape() sa HiHead - bawat Lo-mesh vertex ay
    'sumusunod' (weighted, k-nearest) sa pinakamalapit na HiHead vertices pagkatapos i-align ang laki/gitna
    ng dalawang mesh (gamit ang BUONG Lo-mesh - v14c). May hair-bias (v14d): pinipili ang mga HAIR na
    miyembro sa loob ng k_search=20 na paligid kung meron, para hindi ma-dilute ng balat/mukha ang buhok.
    BAGO (v14e): pagkatapos kunin ang paunang displacement, PINAKIKINIS ito gamit ang SARILING topology ng
    Lo-mesh (Laplacian smoothing, lo_tris kung available) - kinumpirma sa side-view visual check na malaki
    ang epekto nito: bago nito, magulo/jagged ang likod ng ulo/buhok pagkatapos i-deform (per-vertex na ingay
    mula sa k-NN follow); pagkatapos, makinis na ang ibabaw at mas malinaw ang bagong hugis.
    Tanging ang x,y,z (unang 6 bytes bawat 36-byte record) ang binabago."""
    lo_old = read_lomesh_xyz(d1, rec_start, nverts)
    scale = hi_old[:, :3].std(0) / np.maximum(lo_old.std(0), 1e-6)
    translate = hi_old[:, :3].mean(0) - lo_old.mean(0) * scale
    lo_in_hi = lo_old * scale + translate
    d2 = ((lo_in_hi[:, None, :] - hi_old[None, :, :3]) ** 2).sum(-1)
    disp_all = hi_new[:, :3] - hi_old[:, :3]
    is_hair_hi = np.zeros(hi_old.shape[0], dtype=bool)
    if hair_idx is not None and len(hair_idx) > 0:
        is_hair_hi[np.asarray(hair_idx, dtype=int)] = True
    kk = min(k_search, hi_old.shape[0])
    order = np.argsort(d2, axis=1)[:, :kk]
    disp = np.zeros_like(lo_old)
    n_hair_biased = 0
    for i in range(nverts):
        cand = order[i]
        hair_c = cand[is_hair_hi[cand]]
        use = hair_c[:k] if len(hair_c) > 0 else cand[:k]
        if len(hair_c) > 0:
            n_hair_biased += 1
        dd = d2[i, use]
        w = 1.0 / (dd + 1e-6)
        w /= w.sum()
        disp[i] = (w[:, None] * disp_all[use]).sum(0) / scale
    if lo_tris is not None and len(lo_tris) > 0 and smooth_iters > 0:
        disp = laplacian_smooth_disp(disp, lo_tris, nverts, iters=smooth_iters, alpha=smooth_alpha)
    lo_new = lo_old + disp
    a = np.frombuffer(bytes(d1[rec_start:rec_start + 36 * nverts]), dtype=np.uint8).reshape(nverts, 36).copy()
    for k2, o in enumerate((0, 2, 4)):
        vals = np.clip(np.round(lo_new[:, k2]), -32768, 32767).astype('<i2')
        a[:, o:o + 2] = vals.view(np.uint8).reshape(nverts, 2)
    d1[rec_start:rec_start + 36 * nverts] = a.tobytes()
    print(f"    (hair-bias: {n_hair_biased}/{nverts} vertices; Laplacian smooth: {smooth_iters}x @ alpha={smooth_alpha})")
    return lo_old, lo_new, float(np.linalg.norm(lo_new - lo_old, axis=1).mean())



# ============================================================================
# v25: LO-MESH - eksaktong mukha (ICP + 1:1 na hi vertex) at remodel ng hair
# ============================================================================
_LO_PERM = [6, 7, 8, 9, 10, 11, 12, 13, 0, 1, 2, 3, 4, 5]   # hi stream-A col -> lo record col (pagkatapos ng x,y,z,w)


def find_lo_table(seg0, nlo):
    """Hanapin ang lo submesh table sa seg0. Bawat entry: (rec_off, idx_start, idx_count, vstart, vcount, tris);
    ang rec_off ay address ng idx_start (kapareho ng hi table: vstart +16, vcount +20, tri<<16 sa +52).
    Ang tamang chain ay nagsisimula sa vstart=0, magkakadikit ang vertex range, at ang kabuuan ay = nlo."""
    w = np.frombuffer(bytes(seg0[:len(seg0) // 4 * 4]), '<u4').astype(np.int64)
    cands = []
    for i in np.flatnonzero(w[:-16] == 5):
        i = int(i)
        c = int(w[i + 2])
        if int(w[i + 3]) == c - 2 and 3 <= c < 100000 and int(w[i + 4]) == 0 and int(w[i + 6]) > 0 and int(w[i + 5]) < nlo:
            cands.append(((i + 1) * 4, int(w[i + 1]), c, int(w[i + 5]), int(w[i + 6]), int(w[i + 14]) >> 16))
    for st in [c for c in cands if c[3] == 0]:
        chain = [st]
        while chain[-1][3] + chain[-1][4] < nlo:
            nxt = [c for c in cands if c[3] == chain[-1][3] + chain[-1][4] and 0 < c[0] - chain[-1][0] <= 0x100]
            if not nxt:
                break
            chain.append(nxt[0])
        if chain[-1][3] + chain[-1][4] == nlo and len(chain) >= 2:
            return chain
    return None


def find_lo_idx_base(d1, mip_end, rec_start, lo_tab, nlo):
    """Byte offset (seg1) ng TUNAY na simula ng lo index buffer: ang offset kung saan LAHAT ng lo submesh strip ay
    nagbibigay ng eksaktong tri-count na nasa table (karaniwang mip_end + 32)."""
    L = np.frombuffer(bytes(d1[mip_end:rec_start]), '<u2')
    for b in range(0, 96):
        ok = True
        for (_o, a, c, _vs, _vc, tr) in lo_tab:
            sl = L[b + a:b + a + c].astype(np.int64)
            if len(sl) < c or sl.max() >= nlo or len(strip_to_tris(sl)) != tr:
                ok = False
                break
        if ok:
            return mip_end + 2 * b
    return None


def _nn(X, Y, chunk=256):
    """Pinakamalapit na Y para sa bawat X (numpy lang, chunked)."""
    y2 = (Y * Y).sum(1)
    idx = np.empty(len(X), dtype=np.int64)
    dist = np.empty(len(X))
    for a in range(0, len(X), chunk):
        x = X[a:a + chunk]
        d2 = (x * x).sum(1)[:, None] + y2[None, :] - 2.0 * (x @ Y.T)
        j = d2.argmin(1)
        idx[a:a + chunk] = j
        dist[a:a + chunk] = np.sqrt(np.maximum(d2[np.arange(len(x)), j], 0.0))
    return idx, dist


def lo_hi_affine(X, Y, iters=60):
    """ICP: isotropic scale s + translation t na nag-map ng lo (X) sa hi (Y):  hi = lo*s + t."""
    best = None
    for f in (1.0, 0.93, 1.07):
        s = float(np.mean(Y.std(0) / np.maximum(X.std(0), 1e-9))) * f
        t = Y.mean(0) - X.mean(0) * s
        xm = X.mean(0)
        den = float(((X - xm) ** 2).sum())
        for _ in range(iters):
            j, _d = _nn(X * s + t, Y)
            Yn = Y[j]
            ym = Yn.mean(0)
            s2 = float(((X - xm) * (Yn - ym)).sum() / den)
            t2 = ym - xm * s2
            done = abs(s2 - s) < 1e-10 and np.abs(t2 - t).max() < 1e-8
            s, t = s2, t2
            if done:
                break
        _j, dist = _nn(X * s + t, Y)
        med = float(np.median(dist))
        if best is None or med < best[0]:
            best = (med, s, t)
        if med < 1.0:
            break
    return best[1], best[2], best[0]


def lomesh_v25(d0, d1, info, maps, rec_start, lo_n, hair_idx):
    """Bagong lo-mesh (v25). Returns dict {'ok', 'seg0_ranges', 'seg1_ranges'} o None (babalik sa lumang paraan)."""
    mip_end = maps['_portrait_mip_end']
    lo_tab = find_lo_table(d0, lo_n)
    if lo_tab is None:
        print("  lo-mesh v25: hindi mahanap ang lo submesh table.")
        return None
    lo_base = find_lo_idx_base(d1, mip_end, rec_start, lo_tab, lo_n)
    HI_old = np.asarray(info['old'][:, :3], dtype=np.float64)
    HI_new = np.asarray(info['lo_pos'][:, :3], dtype=np.float64)
    n_hi = len(HI_old)
    LO = read_lomesh_xyz(d1, rec_start, lo_n)
    hair_idx = np.zeros(0, dtype=int) if hair_idx is None else np.asarray(hair_idx, dtype=int)
    hi_is_hair = np.zeros(n_hi, bool)
    hi_is_hair[hair_idx] = True
    for r_ in (info.get('remodel') or []):        # buong hair slot (kasama ang hindi na-i-index pagkatapos ng remodel)
        hi_is_hair[r_['d_vs']:r_['d_vs'] + r_['d_vc']] = True
    lo_hair = {}                                   # hi hair submesh index -> lo table entry
    used = set()
    for r in (info.get('remodel') or []):
        c = [e for e in lo_tab if e[4] == r['d_vc'] and e[0] not in used]
        if c:
            lo_hair[r['hk']] = c[-1]
            used.add(c[-1][0])
    lo_is_hair = np.zeros(lo_n, bool)
    for e in lo_hair.values():
        lo_is_hair[e[3]:e[3] + e[4]] = True
    if not lo_hair:
        for e in lo_tab:
            if len(hair_idx) and e[4] == len(hair_idx):
                lo_is_hair[e[3]:e[3] + e[4]] = True
    raw = np.frombuffer(bytes(d1[rec_start:rec_start + 36 * lo_n]), np.uint8).reshape(lo_n, 36).copy()
    junk = ~raw.any(axis=1)                        # puro-zero na record: hindi ginagalaw

    # ---- 1) tamang alignment (ICP) - head lang ang ginagamit
    Xh = LO[~lo_is_hair & ~junk]
    Yh_ids = np.flatnonzero(~hi_is_hair)
    s, t, med = lo_hi_affine(Xh, HI_old[Yh_ids])
    if med > 3.0:
        print(f"  lo-mesh v25: hindi tumugma ang lo head sa HiHead (median {med:.1f}) - lumang paraan ang gagamitin.")
        return None
    j_all, dist_all = _nn(LO * s + t, HI_old)
    exact = (dist_all < 2.0) & ~junk
    print(f"  lo-mesh v25: ICP lo->hi scale {s:.4f}, translate {np.round(t, 1).tolist()}  (median error {med:.3f} units; "
          f"lumang std-align ay ~0.027*32767 = ~880)")
    for nm, sel in (("head", ~lo_is_hair & ~junk), ("hair", lo_is_hair & ~junk)):
        if sel.any():
            print(f"      {nm}: {int((exact & sel).sum())}/{int(sel.sum())} lo vertices ang may EKSAKTONG katumbas na hi vertex")

    # ---- 2) bagong posisyon: exact -> eksaktong posisyon ng bagong hi; iba -> displacement (k=4)
    lo_new = LO.copy()
    ex = np.flatnonzero(exact)
    lo_new[ex] = (HI_new[j_all[ex]] - t) / s
    ne = np.flatnonzero(~exact & ~junk)
    if len(ne):
        Q = LO[ne] * s + t
        d2 = (Q * Q).sum(1)[:, None] + (HI_old * HI_old).sum(1)[None, :] - 2.0 * (Q @ HI_old.T)
        order = np.argsort(d2, axis=1)[:, :4]
        disp_all = HI_new - HI_old
        for a, i in enumerate(ne):
            use = order[a]
            wgt = 1.0 / (np.maximum(d2[a, use], 0) + 1e-3)
            wgt /= wgt.sum()
            lo_new[i] = LO[i] + (wgt[:, None] * disp_all[use]).sum(0) / s
        print(f"      {len(ne)} lo vertices na walang eksaktong katumbas -> displacement mula sa 4 pinakamalapit na hi vertex")
    for k2, o in enumerate((0, 2, 4)):
        vals = np.clip(np.round(lo_new[:, k2]), -32768, 32767).astype('<i2')
        vals = np.where(junk, raw[:, o:o + 2].copy().view('<i2').reshape(-1), vals).astype('<i2')
        raw[:, o:o + 2] = vals.view(np.uint8).reshape(lo_n, 2)
    d1[rec_start:rec_start + 36 * lo_n] = raw.tobytes()

    res = {'ok': True, 'seg0_ranges': [], 'seg1_ranges': [], 'hair_done': False}
    rem = list(info.get('remodel') or [])
    if not rem:
        print("  lo-mesh v25: (reshape mode) ang lo hair ay sumusunod sa eksaktong hi hair vertex - kapareho ng himesh.")
        return res
    if not lo_hair:
        print("  BABALA lo-mesh v25: walang lo hair submesh na katugma ng hair ng HiHead - hindi na-remodel ang lo hair.")
        return res
    if lo_base is None:
        print("  BABALA lo-mesh v25: hindi ma-validate ang lo index buffer - hindi na-remodel ang lo hair "
              "(gamitin --hair-mask-alpha keep kung putol-putol ang buhok sa malayo).")
        return res

    # ---- 3) i-check kung tugma ang lo record layout sa hi stream A (bago isulat ang lo hair)
    LOr = np.frombuffer(bytes(d1[rec_start:rec_start + 36 * lo_n]), '<i2').reshape(lo_n, 18)

    # ---- 4) REMODEL ng lo hair
    for r in rem:
        e = lo_hair.get(r['hk'])
        if e is None:
            continue
        rec_off, lo_is, lo_ic, lo_vs, lo_vc, lo_tri = e
        sv = r['s_vc']
        # v28: i-check ang lo record layout sa mismong HAIR (orihinal na hi hair ng target, kahit may magkakaparehong posisyon)
        old_P_, old_A_ = r['old_P'], r['old_A']
        lp_ = LO[lo_vs:lo_vs + lo_vc] * s + t
        d2m_ = (lp_ * lp_).sum(1)[:, None] + (old_P_ * old_P_).sum(1)[None, :] - 2.0 * (lp_ @ old_P_.T)
        okc_ = d2m_ < 4.0
        uvm_ = (LOr[lo_vs:lo_vs + lo_vc, 12:14][:, None, :] == old_A_[:, 8:10][None, :, :]).all(2)
        frac = float((okc_ & uvm_).any(1)[okc_.any(1)].mean()) if okc_.any() else 0.0
        if frac < 0.8:
            print(f"  BABALA lo-mesh v25: hindi tugma ang lo hair record sa hi hair (UV tugma {frac:.2f}) - hindi na-remodel ang lo hair.")
            continue
        print(f"      lo hair record layout (UV) tugma sa hi hair: {frac:.3f}")
        if sv > lo_vc or len(r['src_local']) > lo_ic:
            print(f"  BABALA lo-mesh v25: hindi kasya ang hair ng 2K14 sa lo hair budget ({sv}/{lo_vc} verts, "
                  f"{len(r['src_local'])}/{lo_ic} idx) - hindi na-remodel ang lo hair.")
            res['ok'] = True
            continue
        P = r['newP'][:sv, :3].astype(np.float64)
        q = (P - t) / s
        # Ang lo-mesh ay 16-bit sa isang FIXED na cube (hi = lo*s + t). Ang mahabang braids ay maaaring lumampas sa
        # cube na iyon at kapag na-clip ay mapapatag/puputol ang dulo. Kaya SOFT-COMPRESS lang ang parte na lampas sa
        # 85% ng range (monotonic, hindi nagbabago ang loob ng range).
        a_lim, top_lim = 0.85 * 32767.0, 32700.0
        qc = q.copy()
        for ax in range(3):
            m = float(np.abs(q[:, ax]).max())
            if m > top_lim:
                sel = np.abs(q[:, ax]) > a_lim
                qc[sel, ax] = np.sign(q[sel, ax]) * (a_lim + (np.abs(q[sel, ax]) - a_lim) * (top_lim - a_lim) / (m - a_lim))
        squeezed = (qc != q).any(axis=1)
        if squeezed.any():
            print(f"      BABALA: {int(squeezed.sum())} lo hair vertices ang lampas sa 16-bit range ng lo-mesh (mahabang buhok/braids) "
                  f"-> soft-compress (para hindi maputol ang dulo)")
        lop = np.clip(np.round(qc), -32768, 32767)
        rows = np.zeros((lo_vc, 18), '<i2')
        rows[:sv, :3] = lop
        rows[sv:, :3] = lop[-1]
        rows[:, 3] = 32767
        A = r['newA'][:sv].copy()                         # kapareho na ng lo record layout (pagkatapos ng x,y,z,w)
        u_bw, c_bw = np.unique(LOr[lo_vs:lo_vs + lo_vc, 14:18], axis=0, return_counts=True)
        mode_bw = u_bw[c_bw.argmax()]                     # lo skeleton: kadalasan iisang bone (hal. 21, weight 255)
        rows[:sv, 4:] = A
        rows[sv:, 4:] = A[-1]
        rows[:, 14:18] = mode_bw
        d1[rec_start + 36 * lo_vs:rec_start + 36 * (lo_vs + lo_vc)] = rows.tobytes()
        new_idx = r['src_local'] + lo_vs
        full = _pad_strip(new_idx, lo_ic, lo_vs + lo_vc - 1).astype('<u2')
        d1[lo_base + 2 * lo_is:lo_base + 2 * (lo_is + lo_ic)] = full.tobytes()
        new_tris = len(strip_to_tris(full))
        if new_tris != lo_tri:
            cur = _u32(d0, rec_off + 52)
            if cur == (lo_tri << 16):
                struct.pack_into('<I', d0, rec_off + 52, new_tris << 16)
                res['seg0_ranges'].append((rec_off + 52, rec_off + 56))
            else:
                print(f"  BABALA: hindi inaasahan ang lo tri-count field ({cur:#x}); hindi ginalaw.")
        res['seg1_ranges'].append((lo_base + 2 * lo_is, lo_base + 2 * (lo_is + lo_ic)))
        res['hair_done'] = True
        # ---- verify (in-memory)
        LOn = read_lomesh_xyz(d1, rec_start, lo_n)[lo_vs:lo_vs + sv] * s + t
        err = float(np.abs(LOn - P)[~squeezed].max()) if (~squeezed).any() else 0.0
        Ln = np.frombuffer(bytes(d1[rec_start:rec_start + 36 * lo_n]), '<i2').reshape(lo_n, 18)[lo_vs:lo_vs + sv, 4:]
        a_ok = bool((Ln[:, :7] == A[:, :7]).all() and (Ln[:, 8:10] == A[:, 8:10]).all())
        strip_ok = new_tris == r['new_tris']
        good = err < 1.5 and a_ok and strip_ok
        res['ok'] = res['ok'] and good
        print(f"  lo-mesh HAIR REMODEL: lo submesh (vstart {lo_vs}) <- hair ng 2K14: {sv}/{lo_vc} verts, "
              f"{len(new_idx)}/{lo_ic} idx, {lo_tri} -> {new_tris} tris | max error vs himesh hair {err:.2f} units | "
              f"UV/normal/tangent/bones tugma: {a_ok} | tri-count tugma: {strip_ok} | na-compress: {int(squeezed.sum())}")
    return res


def convert_texture(src_raw, s_hdr, s0, s1, d1, args, dst_raw=None, d_hdr=None, maps_override=None):
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("Kailangan ng Pillow:  pip install pillow")
    if maps_override is not None:                          # v36: hd pass - mga mapa sa scratch buffer (mas malaki)
        maps, confident = maps_override, True
    else:
        maps, confident = locate_maps(bytes(d1))[:2]
    if not maps or not confident:
        raise SystemExit("Hindi confident ang auto-locate ng texture maps ng target (2K20). "
                         "Gamitin ang --no-texture o ipadala ang file para ma-check.")
    retone_mode = getattr(args, 'Retone', None)           # v19: None=default, 'AUTO'=bare --Retone, int=-10..10
    # v23: HIWALAY na kontrol - --head N (diffuse/mukha) at --material N (material maps). Kapag ibinigay,
    # ito ang gagamitin para sa bahaging iyon; kung hindi, ang --Retone (AUTO / N / walang retone) ang susundin.
    head_mode = args.head if getattr(args, 'head', None) is not None else retone_mode
    material_mode = args.material if getattr(args, 'material', None) is not None else retone_mode
    dst_diffuse_mu, dst_material_mu = None, None
    _rc = getattr(args, '_retone_cache', None)
    if _HD_PASS and _rc is not None:                        # v36: gamitin ang kulay ng ORIHINAL na target na nakuha sa pass 1
        dst_diffuse_mu, dst_material_mu = _rc
    elif head_mode == 'AUTO' or material_mode == 'AUTO':
        # kunin ang EKSAKTONG kulay ng default (BAGO pa ito mapalitan) - dito pa lang, bago
        # tumakbo ang kahit anong pagsusulat sa d1 sa ibaba.
        if head_mode == 'AUTO':
            if 'diffuse' in maps:
                o, w, h, fmt = maps['diffuse']
                orig_dif = _decode(bytes(d1[o:]), w, h, fmt)
                dst_diffuse_mu = skin_color_from_diffuse(orig_dif)
                print(f"  --Retone: eksaktong kulay ng ORIHINAL/default diffuse ng target (noo/pisngi): "
                      f"{np.round(dst_diffuse_mu, 1)}")
            else:
                print("  BABALA --Retone: walang 'diffuse' sa target - hindi ma-a-AUTO-retone ang bagong diffuse.")
        if material_mode == 'AUTO':
            if 'material' in maps:
                o, w, h, fmt = maps['material']
                orig_mat = _decode(bytes(d1[o:]), w, h, fmt)
                dst_material_mu = np.median(orig_mat.reshape(-1, 3).astype(np.float64), axis=0)
                print(f"  --Retone: eksaktong kulay ng ORIHINAL/default material ng target: "
                      f"{np.round(dst_material_mu, 1)}")
            else:
                print("  BABALA --Retone: walang 'material' sa target - hindi ma-a-AUTO-retone ang bagong material.")
    if not _HD_PASS:
        args._retone_cache = (dst_diffuse_mu, dst_material_mu)
    off, dw, dh, how, dfmt = locate_k14_diffuse(src_raw, s_hdr, s0, s1, args.k14_diffuse_off)
    print(f"  2K14 diffuse: {dw}x{dh} {dfmt} @ seg1+{off:#x}  (nakuha sa: {how})")
    src = decode_k14_rgb(s1[off:], dw, dh, dfmt)          # v22: ayon sa TUNAY na format (hindi laging DXT5)
    print(f"  (sanity) average color {np.round(src.reshape(-1, 3).mean(0), 1)}")
    src_orig = src.copy()      # v23: ORIHINAL (hindi na-retone) - dito kinukuha ang kulay ng buhok at ng material tone
    face_mu = None
    _bal = float(getattr(args, 'balance', 0.0) or 0.0)
    if _bal > 0 or float(getattr(args, 'detint', 0.0) or 0.0) > 0:
        face_mu = face_skin_robust(getattr(args, '_s0_mesh', s0), getattr(args, '_s1_mesh', s1), src_orig, decode_k14_alpha(s1[off:], dw, dh, dfmt))
        if face_mu is not None:
            print(f"  kulay ng balat ng MUKHA ng 2K14 (sinukat sa mismong mukha: pisngi/noo/ilong, walang balbas): {np.round(face_mu).astype(int).tolist()}"
                  f"   (lumang sukat sa nakapirming rehiyon: {np.round(skin_color_from_diffuse(src_orig)).astype(int).tolist()})")
        else:
            print("  BABALA: hindi nasukat ang kulay ng mukha sa mismong mesh - ang lumang nakapirming rehiyon ang gagamitin.")
    _balance = None
    if _bal > 0 and face_mu is not None:
        _balance = (face_mu * float(getattr(args, 'balance_ratio', 1.0)), min(_bal, 1.0))
    _sg = float(getattr(args, 'skin_gain', 1.0) or 1.0)
    _sg_mat = _sg if float(getattr(args, 'detint', 0.0) or 0.0) > 0 else 1.0
    if abs(_sg - 1.0) > 1e-6 and _sg_mat == 1.0:
        print("  BABALA: ang --skin-gain ay gumagana lang kasama ng --detint; hindi ito ginamit.")
    head_active = (head_mode == 'AUTO' and dst_diffuse_mu is not None) or \
                  (isinstance(head_mode, int) and head_mode != 0)
    if head_active:
        m_alpha = decode_k14_alpha(s1[off:], dw, dh, dfmt)
        hair_w, how_mask = hair_protect_mask(m_alpha, src.shape)
        src = retone_head_keep_hair(src, head_mode, dst_diffuse_mu, hair_w)
        what = ("itinugma sa default na kulay ng target" if head_mode == 'AUTO' else
                f"{head_mode} ({'mas maitim' if head_mode < 0 else 'mas maputi'}, magnitude {abs(head_mode)}/10)")
        print(f"  --Retone head: {what}; BUHOK HINDI KASAMA (mask mula sa {'alpha ng 2K14 diffuse' if how_mask == 'alpha' else 'HAIR_REGIONS'}, "
              f"{100.0 * (hair_w > 0.5).mean():.1f}% ng atlas ang iniwang orihinal)  "
              f"bagong average {np.round(src.reshape(-1, 3).mean(0), 1)}")
    # ---- v30: --detint S  (EKSPERIMENTAL) - gawing NEUTRAL ang balat ng bagong diffuse, tulad ng diffuse ng mga default na 2K20
    detint = float(getattr(args, 'detint', 0.0) or 0.0)
    if detint > 0:
        try:
            skin_now = face_mu if face_mu is not None else skin_color_from_diffuse(src)
            if args.detint_level is not None:
                level = float(args.detint_level)
                lv_how = "manual"
            else:
                mm_ = k14_material_median(src_raw, s_hdr, s0, s1)
                if mm_ is not None and _balance is not None:
                    mm_ = np.exp((1.0 - _balance[1]) * np.log(np.maximum(mm_, 4.0)) + _balance[1] * np.log(np.maximum(_balance[0], 4.0)))
                if mm_ is not None:
                    level = neutral_level_for_material(mm_, getattr(args, 'detint_ratio', None))
                    lv_how = f"auto mula sa liwanag ng material {np.round(mm_).astype(int).tolist()}"
                else:
                    level, lv_how = 200.0, "default (hindi nasukat ang material)"
            if abs(_sg - 1.0) > 1e-6:
                level = float(np.clip(level * _sg, 60.0, 252.0))
                lv_how += f", x{_sg:g} (--skin-gain)"
            print(f"  --detint antas ng neutral na balat: {level:.0f} ({lv_how})")
            gain = (level / np.maximum(skin_now, 1.0)) ** detint
            m_alpha2 = decode_k14_alpha(s1[off:], dw, dh, dfmt)
            hair_w2, _how2 = hair_protect_mask(m_alpha2, src.shape)
            new = np.clip(src.astype(np.float32) * gain[None, None, :].astype(np.float32), 0, 255)
            w2 = hair_w2[..., None]
            src = np.clip(np.round(new * (1.0 - w2) + src.astype(np.float32) * w2), 0, 255).astype(np.uint8)
            _after = face_skin_robust(getattr(args, '_s0_mesh', s0), getattr(args, '_s1_mesh', s1), src, m_alpha2)
            _after = _after if _after is not None else skin_color_from_diffuse(src)
            print(f"  --detint {detint:g}: ang balat ng bagong diffuse ay ginawang NEUTRAL (kulay ng balat ng mukha {np.round(skin_now).astype(int).tolist()} "
                  f"-> {np.round(_after).astype(int).tolist()}; gain {np.round(gain, 2).tolist()}); buhok/balbas/kilay ay hindi ginalaw. "
                  f"Ang tono ng balat ay dapat na manggaling na sa material/tint ng game (tulad ng mga default na 2K20).")
        except Exception as e:
            print(f"  BABALA --detint: {type(e).__name__}: {e} - hindi ginawa.")
    src_alpha = None
    if args.hair_alpha == 'copy':
        src_alpha = decode_k14_alpha(s1[off:], dw, dh, dfmt)
        if src_alpha is None:
            print(f"  (info) ang {dfmt} na diffuse ng 2K14 ay walang alpha - iniwan ang alpha ng target (--hair-alpha keep).")
        else:
            print(f"  2K14 hair alpha ({dfmt}): min {src_alpha.min()} max {src_alpha.max()} average {src_alpha.mean():.1f}  "
                  f"(may buhok/kilay/balbas sa {100.0 * (src_alpha < 128).mean():.1f}% ng atlas)")
            if src_alpha.max() == 0 or (dfmt == 'BGRA' and src_alpha.min() == src_alpha.max()):
                # v22: ang alpha na constant (lahat 0, o flat sa BGRA) ay walang impormasyon ng hugis ng buhok -
                # kapag kinopya ito, mabubura/masisira ang alpha ng target (kilay/buhok/balbas).
                print("  BABALA: walang silbing (flat) na alpha ang 2K14 diffuse na ito - iniwan ang alpha ng target.")
                src_alpha = None
            elif src_alpha.mean() < 5:
                print("  BABALA: halos zero ang buong alpha ng 2K14 - baka mali ang na-locate na texture. "
                      "Gamitin ang --hair-alpha keep kung ayaw mong kopyahin.")
    hair_mu = None
    if args.hair_tex not in ('off', 'src', 'dds'):
        if args.hair_color:
            hair_mu = np.array([float(x) for x in args.hair_color.split(',')][:3])
            print(f"  kulay ng buhok (manual): {hair_mu}")
        else:
            hair_mu = hair_color_from_diffuse(src_orig)          # v23: ORIHINAL na diffuse - hindi kasama ang buhok sa retone
            print(f"  kulay ng buhok (mula sa mga rehiyon ng buhok ng 2K14 diffuse, HINDI na-retone): {np.round(hair_mu, 1)}")
    skin_mu = None
    if args.material_tex == 'tone':
        if args.material_color:
            skin_mu = np.array([float(x) for x in args.material_color.split(',')][:3])
            print(f"  kulay ng balat (manual): {skin_mu}")
            if isinstance(material_mode, int) and material_mode != 0:
                print(f"  (info) --material {material_mode} ay hindi ginamit: manual na --material-color ang nangingibabaw.")
        elif material_mode == 'AUTO' and dst_material_mu is not None:
            skin_mu = dst_material_mu
            print("  --Retone: material (--material-tex tone) itatabi sa ORIHINAL na kulay ng target sa itaas.")
        else:
            # v23: mula sa ORIHINAL na diffuse (hindi apektado ng --head); ang --material N ang nagpapadilim/nagpapaputi
            skin_mu = skin_color_from_diffuse(src_orig)
            if isinstance(material_mode, int) and material_mode != 0:
                skin_mu = shade_shift(skin_mu, material_mode).astype(np.float64)
                print(f"  --Retone material {material_mode}: ({'mas maitim' if material_mode < 0 else 'mas maputi'}, "
                      f"magnitude {abs(material_mode)}/10)")
            print(f"  kulay ng balat (mula sa noo/pisngi ng 2K14 diffuse): {np.round(skin_mu, 1)}")
    if src.std() < 8:
        raise SystemExit("Mukhang mali ang na-locate na 2K14 texture (halos flat). Gamitin ang --k14-diffuse-off.")
    if args.brow_thin > 0 or args.brow_lighten > 0:
        # v18: i-scale ang px batay sa TUNAY na lapad ng diffuse (ang default 12 ay calibrated
        # "@2048" - kung SD ang source (hal. 512 lapad), 12px doon ay 4x mas matindi kaysa sa
        # inaasahan, kaya kailangang i-proporsyon).
        bt_scaled = max(1, round(args.brow_thin * src.shape[1] / 2048.0)) if args.brow_thin > 0 else 0
        thin_brows(src, bt_scaled, args.brow_lighten)
        print(f"  kilay: pinanipis ({args.brow_thin} px @2048 ~= {bt_scaled} px @{src.shape[1]}, "
              f"lighten {args.brow_lighten})")
    beard_alpha = src_alpha      # (v42) ang ORIHINAL na alpha ng 2K14 ang gamit sa beard-detail (hindi dapat ma-sharpen ang kilay na ginawan ng alpha)
    if getattr(args, 'brow_alpha', 'auto') == 'auto' and args.hair_alpha == 'copy':
        try:                     # (v42) ayusin ang alpha ng kilay (generic) - tingnan ang repair_brow_alpha()
            _base_a = None
            if src_alpha is None:
                _small = None
                if _HD_PASS and getattr(args, '_hd_alpha', None) is not None:
                    _small = np.asarray(args._hd_alpha, np.uint8)
                elif 'diffuse' in maps and maps['diffuse'][3] == 'etc2' and maps['diffuse'][1] == maps['diffuse'][2]:
                    _o, _w, _h, _f = maps['diffuse']
                    _small = decode_eac_alpha_image(bytes(d1[_o:_o + _w * _h]), _w, _h)
                if _small is not None:
                    _base_a = np.asarray(Image.fromarray(_small, 'L').resize((src.shape[1], src.shape[0]), Image.Resampling.BILINEAR), np.uint8)
            _new_a, _binfo = repair_brow_alpha(src, src_alpha, _base_a)
            if _new_a is not None:
                src_alpha = _new_a
                print("  kilay alpha (v42): " + "; ".join(
                    f"{sd}: pinta {pt * 100:.1f}% / alpha-kilay {('wala' if ac is None else f'{ac * 100:.1f}%')} -> "
                    f"{'GINAWAN ng alpha mula sa pinta' if dn else 'hindi ginalaw'}" for sd, _sk, pt, ac, dn in _binfo)
                    )
            elif any(pt >= 0.02 for _sd, _sk, pt, _ac, _dn in _binfo):
                print("  kilay alpha (v42): may hugis na ng kilay ang alpha - hindi ginalaw.")
        except Exception as e:
            print(f"  BABALA kilay alpha (v42): {type(e).__name__}: {e} - hindi na-apply.")
    brow_cov_full, _bgain = None, float(getattr(args, 'brow_alpha_gain', 3.2))
    if getattr(args, 'brow_alpha', 'auto') == 'auto' and _bgain > 0 and src_alpha is not None and args.hair_alpha == 'copy':
        try:                     # (v43) kunin ang coverage map ng kilay sa alpha para mapalakas sa bawat output size (tingnan ang brow_alpha_boost)
            brow_cov_full, _cinfo = brow_coverage_map(src_alpha)
            print("  kilay alpha (v43): " + "; ".join(
                f"{sd}: rows {a:.3f}-{b:.3f}, madilim {fr * 100:.1f}% -> {st}" for sd, fr, a, b, st in _cinfo)
                + (f"  [palalakasin sa bawat size, gain {_bgain:g}]" if brow_cov_full is not None else ""))
        except Exception as e:
            brow_cov_full = None
            print(f"  BABALA kilay alpha (v43): {type(e).__name__}: {e} - hindi na-apply.")
    brow_col = None                  # (v44) kulay ng guhit ng kilay mula sa ORIHINAL na 2K14 diffuse (hindi apektado ng thin/retone)
    _brgb = float(getattr(args, 'brow_rgb', 0.9))
    if brow_cov_full is not None and _brgb > 0:
        try:
            brow_col = brow_color_from_src(src_orig, brow_cov_full)
            if brow_col is not None:
                print(f"  kilay RGB (v44): kulay ng guhit ng kilay {np.round(brow_col).astype(int).tolist()} (lakas {_brgb:g})")
        except Exception as e:
            brow_col = None
            print(f"  BABALA kilay RGB (v44): {type(e).__name__}: {e} - hindi na-apply.")
    img = Image.fromarray(src, 'RGB')
    img_a = Image.fromarray(src_alpha, 'L') if src_alpha is not None else None
    layout = (0, 0, 0)
    if 'lod2_diffuse' in maps and 'diffuse' in maps:
        mode = str(args.lod2_layout).lower()
        if mode == 'aligned':
            layout = (0, 0, 0)
        elif mode == 'game':
            layout = GAME_LOD2_LAYOUT
        else:                                            # auto: kopyahin ang layout ng orihinal na target
            found, eb, e0 = detect_lod2_layout(d1, maps)
            print(f"  (info) orihinal na lod2 ng target: roll {found[0]}px, kaliwa pababa {found[1]}px, "
                  f"kanan pababa {found[2]}px  (error {eb:.1f} vs {e0:.1f} kung walang ayos)")
            layout = found if eb < 0.5 * e0 else GAME_LOD2_LAYOUT
            if layout is GAME_LOD2_LAYOUT:
                print("  (hindi malinaw ang layout ng target; gagamitin ang karaniwang layout ng laro)")
        r_, dl_, dr_ = layout
        if args.lod2_roll is not None:
            r_ = args.lod2_roll
        if args.lod2_dy_left is not None:
            dl_ = args.lod2_dy_left
        if args.lod2_dy_right is not None:
            dr_ = args.lod2_dy_right
        layout = (r_, dl_, dr_)
        print(f"  lod2 layout na gagamitin: roll {layout[0]}px, kaliwang kalahati pababa {layout[1]}px, "
              f"kanang kalahati pababa {layout[2]}px (sa 64px)")
    beard_gain = float(getattr(args, 'beard_detail', 0.0) or 0.0)
    beard_cov256 = beard_rgb256 = None
    if beard_gain > 0 and beard_alpha is None:
        print("  BABALA: --beard-detail nangangailangan ng --hair-alpha copy (alpha ng 2K14 ang tumutukoy kung nasaan "
              "ang balbas) - hindi na-apply.")
    elif beard_gain > 0:
        print(f"  balbas: ibinabalik ang detalye ng hibla (unsharp gain {beard_gain}) sa loob lang ng balbas")
    done, hi, hi_alpha = [], None, None
    for name, size in (('diffuse', 256), ('lo_diffuse', 128), ('lod2_diffuse', 64)):
        if name not in maps:
            print(f"  (skip) {name}: wala sa target")
            continue
        o, w, h, fmt = maps[name]
        if _HD_PASS:
            size = w
        if (w, h, fmt) != (size, size, 'etc2'):
            print(f"  (skip) {name}: hindi inaasahang format/size ({w}x{h} {fmt})")
            continue
        arr = np.asarray(img.resize((size, size), _hd_flt(img.size[0], size)), dtype=np.uint8)
        if beard_gain > 0 and beard_alpha is not None:
            cov = beard_coverage(beard_alpha, size)
            arr = beard_enhance(arr, cov, beard_gain, radius=(size / 256.0 if _HD_PASS else 1.0))
            if name == 'diffuse':
                beard_cov256, beard_rgb256 = cov, arr
        arr_a = None
        if img_a is not None:
            arr_a = np.asarray(img_a.resize((size, size), _hd_flt(img_a.size[0], size)), dtype=np.uint8)
        elif _HD_PASS and getattr(args, '_hd_alpha', None) is not None:      # v36: alpha ng pass 1 (upsampled) kapag walang alpha mula sa source
            arr_a = args._hd_alpha
            if arr_a.shape[0] != size:
                arr_a = np.asarray(Image.fromarray(arr_a, 'L').resize((size, size), Image.Resampling.BOX), dtype=np.uint8)
        if brow_cov_full is not None and img_a is not None and arr_a is not None:
            _a_before = arr_a
            arr_a, _c2 = brow_alpha_boost(arr_a, brow_cov_full, size, _bgain, return_cov=True)    # (v43) palakasin ang kilay sa alpha sa size na ito
            if brow_col is not None and _c2 is not None:
                arr = brow_rgb_boost(arr, _c2, brow_col, _brgb)                                   # (v44) RGB ng kilay = tugma sa alpha
            _y0, _y1 = int(0.30 * size), int(0.36 * size)
            print(f"  kilay alpha {name} {size}px: madilim na pixel (alpha<100) sa banda ng kilay {int((_a_before[_y0:_y1] < 100).sum())} -> {int((arr_a[_y0:_y1] < 100).sum())}")
        if name == 'lod2_diffuse':
            arr = apply_lod2_layout(arr, *layout)
            if arr_a is not None:
                arr_a = apply_lod2_layout(arr_a, *layout)
        enc = encode_etc2_image(arr, preserve_alpha_from=bytes(d1[o:o + w * h]), alpha=arr_a)
        d1[o:o + len(enc)] = enc
        dec = _decode(bytes(d1[o:]), w, h, fmt)
        msg = (f"  texture {name}: {size}x{size} na-encode  (encode error MAE "
               f"{np.abs(dec.astype(float) - arr.astype(float)).mean():.2f}")
        if arr_a is not None:
            dec_a = decode_eac_alpha_image(bytes(d1[o:o + w * h]), w, h)
            msg += f"; alpha MAE {np.abs(dec_a.astype(float) - arr_a.astype(float)).mean():.2f}"
            if name == 'diffuse':
                hi_alpha = dec_a
        print(msg + ")")
        if name == 'diffuse':
            hi = dec
        done.append(name)
    if args.portrait == 'extract' and hi is not None and dst_raw is not None:
        p_off, p_how = locate_portrait_resource(dst_raw, d_hdr, d1, args.portrait_off)
        if p_off is not None:
            p_done, p_end = convert_portrait_texture(hi, hi_alpha, d1, p_off)
            done += p_done
            maps['_portrait_range'] = (p_off, p_end)
            maps['_portrait_mip_end'] = p_end
        else:
            print("  BABALA: hindi nahanap ang portrait (bench/menu) resource - hindi ito na-update.")
    hair_alpha_full = None
    hair_rgba_full = None
    k14_hair = k14_info = None
    if args.hair_dds:                                         # v26: sariling .dds ng user (8.8.8.8 ARGB) ang gamit
        hair_rgba_full, dinfo = read_dds(args.hair_dds)
        hair_alpha_full = hair_rgba_full[..., 3]
        print(f"  hair/facial-hair .dds: {args.hair_dds}  ({dinfo})  alpha min {hair_alpha_full.min()} "
              f"max {hair_alpha_full.max()} average {hair_alpha_full.mean():.1f}")
        if hair_alpha_full.min() == hair_alpha_full.max():
            print("  BABALA: flat ang alpha ng .dds na ito - i-check kung na-save bilang 8.8.8.8 ARGB (may alpha channel).")
        if hair_rgba_full.shape[0] != hair_rgba_full.shape[1]:
            print("  BABALA: hindi parisukat ang .dds - hindi magagamit para sa hairmask (parisukat lang).")
    elif args.hair_mask_alpha == 'bgra' or args.hair_tex == 'src' or args.export_hair_dds is not None:
        k14_hair, k14_info = locate_k14_hair_bgra(src_raw, s_hdr, s0, s1)
        if k14_hair is None:
            print("  BABALA: walang hair/facial-hair texture (A8R8G8B8/DXT5, resource 51c65d83) sa 2K14 - hindi mapapalitan ang "
                  "alpha ng hairmask (iniwan ang alpha ng target).")
            if args.hair_tex == 'src' and hair_mu is None:
                # (v38) walang hair texture ang 2K14 pero 'src' ang napili (auto, dahil na-remodel ang hair): dati ay TAHIMIK
                # na hindi ginalaw ang hairmask ng target (kulay ng buhok ng target ang lalabas). Ngayon: i-retone ang RGB ng
                # hairmask sa kulay ng buhok mula sa 2K14 diffuse (parehong gawi ng --hair-tex tone). Alpha: iniwan ang sa target.
                try:
                    hair_mu = hair_color_from_diffuse(src_orig)
                    print(f"  (v38) fallback: --hair-tex tone - ang RGB ng hairmask/lo_hairmask ay nire-retone sa kulay ng buhok "
                          f"ng 2K14 diffuse {np.round(hair_mu, 1)}")
                except Exception as e:
                    hair_mu = None
                    print(f"  BABALA: hindi makuha ang kulay ng buhok ng 2K14 ({type(e).__name__}: {e}) - iniwan ang hairmask ng target.")
        else:
            if args.hair_mask_alpha == 'bgra':
                hair_alpha_full = k14_hair[..., 3]
            if args.hair_tex == 'src':
                hair_rgba_full = k14_hair
            fmt_txt = '8.8.8.8 ARGB 32bpp unsigned' if k14_info['fmt'] == 'BGRA' else f"{k14_info['fmt']} (compressed, na-decode)"
            print(f"  2K14 hair/facial-hair texture: {k14_info['w']}x{k14_info['h']} {fmt_txt} "
                  f"@seg1+{k14_info['off']:#x}  (resource {k14_info['name']})  alpha min {k14_hair[..., 3].min()} "
                  f"max {k14_hair[..., 3].max()} average {k14_hair[..., 3].mean():.1f}")
            if args.export_hair_dds is not None:
                import os
                dpath = args.export_hair_dds if args.export_hair_dds != 'AUTO' else os.path.splitext(args.out)[0] + '_hair.dds'
                nl = write_dds_argb8888(dpath, k14_hair, mips=True)
                print(f"  NASULAT ang .dds: {dpath}  ({k14_info['w']}x{k14_info['h']}, 8.8.8.8 ARGB 32bpp unsigned, {nl} mip levels, "
                      f"hindi flipped) - buksan sa Photoshop, i-edit, tapos gamitin ulit gamit ang --hair-dds")
    if hair_mu is not None or hair_alpha_full is not None or hair_rgba_full is not None:
        done += convert_hair_texture(hair_mu, d1, maps, alpha_full=hair_alpha_full, preview=args.preview,
                                     rgba_full=hair_rgba_full, remodeled=bool(getattr(args, '_remodeled', False)))
    if skin_mu is not None:
        done += convert_material_texture(skin_mu, d1, maps)
    elif args.material_tex == 'extract':
        done += extract_material_texture(src_raw, s_hdr, s0, s1, d1, maps, args.k14_material_off,
                                          args.k14_material_tile,
                                          retone_mu=(dst_material_mu if material_mode == 'AUTO' else None),
                                          shade_n=(material_mode if isinstance(material_mode, int) else 0),
                                          balance=_balance, skin_gain=_sg_mat)
    if args.normal_tex == 'diffuse':
        # 'src' = ang buong-resolution (2048x2048) na 2K14 diffuse, pagkatapos ng brow-thin kung
        # meron (parehong pinagmumulan ng diffuse mip chain sa itaas) - hindi 'hi' (256x256, post-
        # ETC2-decode) para may sapat na resolution ang multi-level Sobel pyramid (--normal-level).
        beard_rel = None
        if getattr(args, 'beard_normal', 0.0) and beard_cov256 is not None:
            beard_rel = (beard_cov256, beard_rgb256, float(args.beard_normal))
        done += normal_from_diffuse_and_write(src, d1, maps, args.normal_strength, args.normal_level,
                                               args.normal_blur_sharp, args.normal_filter, beard=beard_rel)
    elif args.normal_tex == 'extract':
        done += extract_normal_texture(src_raw, s_hdr, s0, s1, d1, maps, args.k14_normal_off,
                                        args.k14_normal_tile)
    if args.preview and hi is not None:
        Image.fromarray(hi).resize((512, 512), Image.Resampling.LANCZOS).save(args.preview)
        print(f"  preview: {args.preview}")
        if hi_alpha is not None:
            apath = args.preview.rsplit('.', 1)[0] + '_alpha.png'
            Image.fromarray(hi_alpha).resize((512, 512), Image.Resampling.LANCZOS).save(apath)
            print(f"  preview (alpha): {apath}")
    return done, maps


# ============================================================================
# main
# ============================================================================

# ============================================================================
# v35: OBJ -> 2K20 IFF  (--src-obj modified.obj --orig-obj original.obj --dst png2k20.IFF)
# ----------------------------------------------------------------------------
# Ang OBJ na galing sa EXTRACT-MESHx.PY ay NATIVE ang vertex order: ang bawat `v` ay ang vertex ng IFF (x,y,z = int16/1000) at
# ang faces ay nasa dalawang group (Head, Hair_Beard). Pagkatapos i-edit sa Blender (iba na ang vertex order, may scale, walang
# gamit na vertex ay tinatanggal), ang `original.obj` (ang export ng PAREHONG IFF bago i-edit) ang nagsasabi kung aling vertex
# ng modified.obj ay aling vertex ng IFF: pareho ang ORDER ng faces sa loob ng bawat group, kaya face-por-face ang pagtutugma
# (exact, hindi hula sa layo). Pagkatapos: (1) fit ng scale/translation ng Blender, (2) isulat ang bagong posisyon ng head AT hair
# (pati eyes/lashes/brows na kasama sa OBJ), (3) ang mga vertex na wala sa OBJ (headband, hindi ginagamit) ay sumusunod,
# (4) kuwentahin ulit ang normals ng mukha, (5) i-update ang lo-mesh (bench/malayuan) - kapareho ng convert script.
# Ang UV, bones, strips at texture ng IFF ay hindi ginagalaw (wala sa OBJ ang bones/weights).
# ============================================================================
def parse_obj_file(path):
    import re
    V, VT, VN = [], [], []
    groups = collections.OrderedDict()
    cur = '(none)'
    meta = {}
    for ln in open(path, encoding='utf-8', errors='ignore'):
        if ln.startswith('#'):
            m = re.search(r'vertices=(\d+)', ln)
            if m:
                meta['vertices'] = int(m.group(1))
            m = re.search(r'position_offset=(\d+)', ln)
            if m:
                meta['position_offset'] = int(m.group(1))
            continue
        p = ln.split()
        if not p:
            continue
        if p[0] == 'v':
            V.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt':
            VT.append([float(x) for x in p[1:3]])
        elif p[0] == 'vn':
            VN.append([float(x) for x in p[1:4]])
        elif p[0] in ('g', 'o'):
            cur = p[1] if len(p) > 1 else cur
            groups.setdefault(cur, [])
        elif p[0] == 'f':
            fc = []
            for tok in p[1:]:
                a = tok.split('/')
                vi = int(a[0])
                fc.append(vi - 1 if vi > 0 else len(V) + vi)
            groups.setdefault(cur, []).append(fc)
    return np.array(V, dtype=np.float64), groups, meta


def _norm_group_name(n):
    import re
    return re.sub(r'[._]\d+$', '', n).lower().replace('-', '_')


def obj_face_correspondence(Go, Gm):
    """Face-por-face na pagtutugma ng original.obj (Go) at modified.obj (Gm) sa loob ng bawat group.
    Returns (pairs{native: set(mod idx)}, matched_groups{orig group: mod group}, changed{orig group: (n_orig, n_mod)})."""
    gm_by = {_norm_group_name(k): k for k in Gm}
    pairs, matched, changed = {}, {}, {}
    for g, fo in Go.items():
        gm = gm_by.get(_norm_group_name(g))
        if gm is None:
            changed[g] = (len(fo), 0)
            continue
        fm = Gm[gm]
        if len(fo) != len(fm) or any(len(a) != len(b) for a, b in zip(fo, fm)):
            changed[g] = (len(fo), len(fm))
            continue
        for a, b in zip(fo, fm):
            for vo, vm in zip(a, b):
                pairs.setdefault(vo, set()).add(vm)
        matched[g] = gm
    if not matched and sum(len(f) for f in Go.values()) == sum(len(f) for f in Gm.values()):
        fo_all = [f for g in Go for f in Go[g]]
        fm_all = [f for g in Gm for f in Gm[g]]
        for a, b in zip(fo_all, fm_all):
            for vo, vm in zip(a, b):
                pairs.setdefault(vo, set()).add(vm)
        matched = {g: '(sama-sama)' for g in Go}
        changed = {}
    return pairs, matched, changed


_NICE_SCALES = [1000.0, 100.0, 10.0, 4.0, 2.5, 2.0, 1.0, 0.5, 0.4, 0.25, 0.1, 0.01, 0.001]


def _umeyama(X, Y):
    mx, my = X.mean(0), Y.mean(0)
    Xc, Yc = X - mx, Y - my
    C = Yc.T @ Xc / len(X)
    U, S, Vt = np.linalg.svd(C)
    D = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        D[2, 2] = -1
    R = U @ D @ Vt
    sc = float((S * np.diag(D)).sum() / max((Xc ** 2).sum() / len(X), 1e-12))
    return sc, R, my - sc * R @ mx


def fit_obj_transform(X, Y, mode='auto', scale=None):
    """modified (X) -> units ng original.obj (Y). Returns (s, R, t, info). Ang auto ay 'nagsi-snap' ng scale sa karaniwang
    import/export scale ng Blender (hal. 0.4 -> 2.5) kapag malapit (<1.5%), para HINDI mabura ang sinadyang pagpapalaki/pagliit ng ulo;
    ang translation ay median ng mga tugmang vertex."""
    if mode == 'none':
        return 1.0, np.eye(3), np.zeros(3), {'how': 'walang fit'}
    keep = np.ones(len(X), bool)
    for _ in range(8):
        sc, R, t = _umeyama(X[keep], Y[keep])
        res = np.linalg.norm(sc * (R @ X.T).T + t - Y, axis=1)
        thr = max(float(np.percentile(res[keep], 80)) * 2.0, 1e-3)
        keep = res < thr
    ang = float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))
    how = f"least-squares (scale {sc:.4f}, rotation {ang:.2f} deg)"
    if scale is not None:
        sc, R = float(scale), np.eye(3)
        how = f"scale {sc:g} (--obj-scale)"
    elif mode == 'auto' and ang < 1.5:
        nice = min(_NICE_SCALES, key=lambda v: abs(np.log(sc / v)))
        if abs(sc / nice - 1.0) < 0.015:
            sc, R = nice, np.eye(3)
            how = f"scale {nice:g} (na-snap mula sa {sc:.4f}; karaniwang scale ng Blender)"
    if scale is not None or R is np.eye(3) or (np.allclose(R, np.eye(3))):
        t = np.median((Y - sc * (R @ X.T).T)[keep], axis=0)
    res = np.linalg.norm(sc * (R @ X.T).T + t - Y, axis=1)
    return sc, R, t, {'how': how, 'inliers': int(keep.sum()), 'n': len(X), 'median_res': float(np.median(res))}


def obj_mode(args):
    print("OBJ -> 2K20 IFF (v35): isusulat ang head at hair ng OBJ sa 2K20 IFF.")
    if not args.orig_obj:
        raise SystemExit("Kailangan ang --orig-obj (ang original.obj na galing sa EXTRACT-MESHx.PY ng PAREHONG IFF bago i-edit sa Blender).")
    dst_raw = open(args.dst, 'rb').read()
    d_hdr, d_chunks, _ = read_container(dst_raw)
    d0, d1 = d_chunks[0]['data'], d_chunks[1]['data']
    d_tab = find_hi_table(d0)
    d_st = [sub_struct(d1, (t[1], t[2])) for t in d_tab]
    d_n = max(int(x['ids'].max()) for x in d_st) + 1
    d_pos = find_pos_array(d0, d_n)
    old = read_pos(d0, d_pos, d_n)

    Vo, Go, mo = parse_obj_file(args.orig_obj)
    Vm, Gm, mm = parse_obj_file(args.src_obj)
    print(f"  original.obj: {len(Vo)} vertices, groups {[(g, len(f)) for g, f in Go.items()]}")
    print(f"  modified.obj: {len(Vm)} vertices, groups {[(g, len(f)) for g, f in Gm.items()]}")
    if len(Vo) != d_n:
        raise SystemExit(f"HINDI TUGMA ang --dst at ang --orig-obj: ang IFF ay may {d_n} vertices pero ang original.obj ay {len(Vo)}. "
                         f"Ang --orig-obj ay dapat galing sa EXTRACT-MESHx.PY ng MISMONG --dst na IFF (bago i-edit sa Blender).")
    pairs, matched, changed = obj_face_correspondence(Go, Gm)
    if not pairs:
        raise SystemExit("Walang group/face na nagtugma sa pagitan ng original.obj at modified.obj (iba ang bilang ng faces). "
                         "I-export ang modified.obj nang hindi dinadagdagan/binabawasan ang faces ng Head at Hair_Beard.")
    o_idx = np.array(sorted(pairs))
    X = np.array([Vm[sorted(pairs[i])].mean(0) for i in o_idx])
    Y = Vo[o_idx]
    s_fit, R_fit, t_fit, finfo = fit_obj_transform(X, Y, args.obj_fit, args.obj_scale)
    print(f"  fit ng Blender -> OBJ ng IFF: {finfo['how']}; translate {np.round(t_fit, 3).tolist()}; "
          f"{finfo.get('inliers', '?')}/{finfo.get('n', '?')} vertices ang tugma (median error {finfo.get('median_res', 0):.4f} units)")
    if finfo.get('n') and finfo.get('inliers', 0) < 0.9 * finfo['n']:
        print("  BABALA: kulang sa 90% ang tugma - baka iba ang pagkakasunod ng faces/corners sa Blender export.")
    Xt = s_fit * (R_fit @ X.T).T + t_fit                 # bagong posisyon (units ng OBJ ng IFF)
    pos_in = {int(v): k for k, v in enumerate(o_idx)}
    disp_obj = Xt - Y
    # --- group offsets (bawat group ay maaaring may sariling transform sa Blender)
    gids = {}
    for g, fo in Go.items():
        gids[g] = np.array(sorted({pos_in[v] for f in fo for v in f if v in pos_in}), dtype=int)
    ref = 'Head' if 'Head' in gids else next(iter(gids))
    ref_med = np.median(disp_obj[gids[ref]], axis=0) if len(gids[ref]) else np.zeros(3)
    grp_off = {}
    for g, ii in gids.items():
        if len(ii) == 0:
            continue
        med = np.median(disp_obj[ii], axis=0)
        grp_off[g] = med
        rel = med - ref_med
        spread = float(np.median(np.linalg.norm(disp_obj[ii] - med, axis=1)))
        print(f"  group {g}: median na galaw {np.round(med, 3).tolist()} units (sa Head: {np.round(rel, 3).tolist()}, laki {np.linalg.norm(rel):.3f}); "
              f"karaniwang kalat ng mga vertex sa paligid nito {spread:.3f}")
    if args.obj_group_fit == 'translate':
        for g, ii in gids.items():
            if g != ref and len(ii):
                Xt[ii] -= (grp_off[g] - ref_med)
        disp_obj = Xt - Y
        print(f"  --obj-group-fit translate: inalis ang rigid na paglipat ng mga group laban sa '{ref}'.")
    else:
        big_rel = [g for g in grp_off if g != ref and np.linalg.norm(grp_off[g] - ref_med) > 0.15]
        if big_rel:
            print(f"  TANDAAN: ang group {big_rel} ay may rigid na paglipat laban sa Head (nakalista sa itaas). Sinunod ang OBJ nang eksakto. "
                  f"Kung hindi sinasadya (hal. nagalaw ang buong Hair_Beard object sa Blender), gamitin ang --obj-group-fit translate.")
    # --- mga 'spike' (isang vertex na lumayo nang husto kumpara sa group nito)
    spikes = []
    for g, ii in gids.items():
        dev = np.linalg.norm(disp_obj[ii] - grp_off[g] - (0 if args.obj_group_fit != 'translate' else 0), axis=1) if args.obj_group_fit != 'translate' \
            else np.linalg.norm(disp_obj[ii] - np.median(disp_obj[ii], axis=0), axis=1)
        lim = args.obj_max_move if args.obj_max_move is not None else 1.0
        for k in np.flatnonzero(dev > lim):
            spikes.append((int(o_idx[ii[k]]), g, float(dev[k]), int(ii[k])))
    if spikes:
        spikes.sort(key=lambda q: -q[2])
        print(f"  BABALA: {len(spikes)} vertex ang lumayo nang higit sa {1.0 if args.obj_max_move is None else args.obj_max_move:g} unit mula sa karaniwang galaw ng group nito "
              f"(maaaring aksidenteng 'spike' sa Blender): " + ", ".join(f"#{v}({g}, {dv:.2f})" for v, g, dv, _ in spikes[:10]))
        if args.obj_max_move is not None:
            for v, g, dv, k in spikes:
                Xt[k] = Y[k] + (np.median(disp_obj[gids[g]], axis=0) if args.obj_group_fit != 'translate' else np.median(disp_obj[gids[g]], axis=0))
            print(f"  --obj-max-move {args.obj_max_move:g}: ibinalik sa orihinal na posisyon (+group offset) ang {len(spikes)} vertex.")
        else:
            print("  (Walang binago. Gamitin ang --obj-max-move 1.0 para ibalik ang mga ito sa orihinal na posisyon.)")

    # units ng OBJ -> int16 ng IFF (ang extractor ay raw/1000)
    unit = float((old[o_idx, :3] * Y).sum() / max((Y * Y).sum(), 1e-9))
    unit_round = min([1.0, 10.0, 100.0, 1000.0, 10000.0], key=lambda v: abs(np.log(max(unit, 1e-6) / v)))
    if abs(unit / unit_round - 1.0) < 0.02:
        unit = unit_round
    match = float(np.mean(np.abs(old[o_idx, :3] - unit * Y).max(1) < 2.0))
    print(f"  units: int16 = OBJ x {unit:g}; {100 * match:.0f}% ng vertices ng IFF ay tugma sa original.obj")
    if match < 0.7:
        print("  *** BABALA: hindi mukhang pinanggalingan ng original.obj ang --dst (mababa ang tugma ng posisyon). "
              "Ang bagong posisyon ay galing pa rin sa OBJ, pero ang mga vertex na wala sa OBJ ay maaaring hindi tama.")

    out_pos = old.copy()
    covered = o_idx
    new_raw = np.clip(np.round(Xt * unit), -32767, 32767)
    out_pos[covered, :3] = new_raw
    # --- topology na nagbago sa isang group: nearest-vertex na fallback (hindi exact na remodel)
    for g, (n_o, n_m) in changed.items():
        gm = {_norm_group_name(k): k for k in Gm}.get(_norm_group_name(g))
        ids_g = np.unique(np.array([v for f in Go[g] for v in f]))
        ids_g = np.array([i for i in ids_g if i not in pairs])
        if gm is None or len(ids_g) == 0:
            print(f"  BABALA: ang group '{g}' ay nagbago ang faces ({n_o} -> {n_m}); hindi ito na-update.")
            continue
        mv = np.unique(np.array([v for f in Gm[gm] for v in f]))
        Pm = s_fit * (R_fit @ Vm[mv].T).T + t_fit
        d2 = ((Vo[ids_g][:, None, :] - Pm[None, :, :]) ** 2).sum(2)
        j = d2.argmin(1)
        out_pos[ids_g, :3] = np.clip(np.round(Pm[j] * unit), -32767, 32767)
        covered = np.union1d(covered, ids_g)
        print(f"  BABALA: nagbago ang topology ng group '{g}' (faces {n_o} -> {n_m}). Ginamit ang NEAREST-VERTEX na fallback "
              f"({len(ids_g)} vertices) - hindi ito eksaktong remodel; ang UV/bones/strips ng IFF ay hindi nagbabago.")
    # --- mga vertex na wala sa OBJ (headband, hindi ginagamit): sumusunod sa mga katabi
    unc = np.setdiff1d(np.arange(d_n), covered)
    if len(unc):
        disp = out_pos[covered, :3] - old[covered, :3]
        A = old[covered, :3]
        for a in range(0, len(unc), 256):
            u = unc[a:a + 256]
            d2 = ((old[u, :3][:, None, :] - A[None, :, :]) ** 2).sum(2)
            nn = np.argsort(d2, axis=1)[:, :6]
            w = 1.0 / (np.take_along_axis(d2, nn, 1) + 1.0)
            w /= w.sum(1, keepdims=True)
            out_pos[u, :3] = np.clip(np.round(old[u, :3] + (w[..., None] * disp[nn]).sum(1)), -32767, 32767)
        print(f"  {len(unc)} vertex ng IFF na WALA sa OBJ (headband/hindi ginagamit) ang sumunod sa galaw ng mga katabi.")
    dd = np.linalg.norm(out_pos[:, :3] - old[:, :3], axis=1)
    hair_ids = np.unique(d_st[-1]['ids'])
    print(f"  galaw (int16 units): buong mesh median {np.median(dd):.0f} max {dd.max():.0f} | hair submesh median {np.median(dd[hair_ids]):.0f} "
          f"max {dd[hair_ids].max():.0f} | head median {np.median(np.delete(dd, hair_ids)):.0f}")

    # --- normals ng mukha mula sa bagong hugis
    nrm_ranges = []
    body = [k for k in range(len(d_st) - 1) if len(d_st[k]['tris']) > 0]
    skin_k = max(body, key=lambda k: len(d_st[k]['ids']))
    if args.normals != 'keep':
        try:
            da_true = find_stream_a_geo(d0, d1, verbose=False) + 12
            rn = recompute_face_normals(d1, da_true, out_pos, d_st, skin_k, d_n)
            if rn is not None:
                nrm_ranges.append((da_true, da_true + 28 * d_n))
                print(f"  normals: {rn[0]} vertex ng mukha ang kinuwenta ulit (median na pagbabago {rn[1]:.1f} deg). --normals keep para hindi galawin.")
        except Exception as e:
            print(f"  BABALA normals: {type(e).__name__}: {e}")
    d0[d_pos:d_pos + d_n * 8] = np.clip(out_pos, -32768, 32767).astype('<i2').tobytes()
    d_chunks[0]['modified'] = True
    d_chunks[1]['modified'] = bool(nrm_ranges)
    info = {'d_pos': d_pos, 'd_n': d_n, 'old': old, 'lo_pos': out_pos.astype(np.float64), 'remodel': [],
            'seg0_ranges': [], 'seg1_ranges': list(nrm_ranges)}

    # --- lo-mesh (bench/malayuan)
    lo_ok, lo_range = True, None
    if args.lomesh == 'extract':
        try:
            p_off, _how = locate_portrait_resource(dst_raw, d_hdr, d1, args.portrait_off)
            w_, h_, tot = 512, 256, 0
            for _ in range(7):
                tot += w_ * h_
                w_ //= 2
                h_ //= 2
            mip_end = p_off + tot
            loc = locate_lomesh(d1, mip_end)
            if loc is None:
                print("  BABALA: hindi nahanap ang lo-mesh - hindi ito na-update.")
            else:
                rec_start, lo_n, _t = loc
                maps = {'_portrait_mip_end': mip_end}
                lo_res = lomesh_v25(d0, d1, info, maps, rec_start, lo_n, hair_ids)
                lo_range = (rec_start, rec_start + 36 * lo_n)
                if lo_res is not None:
                    lo_ok = bool(lo_res['ok'])
                    info['seg0_ranges'] += lo_res['seg0_ranges']
                    info['seg1_ranges'] += lo_res['seg1_ranges']
                d_chunks[1]['modified'] = True
                print(f"  lo-mesh (bench/malayuang 3D head+hair): {lo_n} vertices ang na-update.")
        except Exception as e:
            print(f"  BABALA lo-mesh: {type(e).__name__}: {e} - hindi na-update.")
    out = rebuild_container(dst_raw, d_hdr, d_chunks)
    _write_out(args.out, out)            # (v46) para may tint din ang obj mode
    print(f"Nasulat: {args.out} ({len(out)} bytes)")

    # ---- self-verification
    _, v_chunks, v_end = read_container(out)
    o_chunks = read_container(dst_raw)[1]
    ok_hdr = struct.unpack('>I', out[8:12])[0] == v_end
    a0 = np.frombuffer(bytes(o_chunks[0]['data']), np.uint8)
    b0 = np.frombuffer(bytes(v_chunks[0]['data']), np.uint8)
    diff0 = np.flatnonzero(a0 != b0)
    al0 = np.zeros(len(a0), bool)
    al0[d_pos:d_pos + d_n * 8] = True
    for lo_, hi2 in info['seg0_ranges']:
        al0[lo_:hi2] = True
    seg0_ok = bool(len(diff0) == 0 or al0[diff0].all())
    a1 = np.frombuffer(bytes(o_chunks[1]['data']), np.uint8)
    b1 = np.frombuffer(bytes(v_chunks[1]['data']), np.uint8)
    diff1 = np.flatnonzero(a1 != b1)
    al1 = np.zeros(len(a1), bool)
    for lo_, hi2 in info['seg1_ranges']:
        al1[lo_:hi2] = True
    if lo_range is not None:
        al1[lo_range[0]:lo_range[1]] = True
    seg1_ok = bool(len(diff1) == 0 or al1[diff1].all())
    got = read_pos(v_chunks[0]['data'], d_pos, d_n)
    err = np.abs(got[covered, :3] - np.clip(out_pos[covered, :3], -32768, 32767)).max()
    print("VERIFY:")
    print(f"  container parse OK, end-field tama: {ok_hdr}")
    print(f"  seg0: nagbago ang {len(diff0)} bytes, lahat sa loob ng position array/lo table: {seg0_ok}")
    print(f"  seg1: nagbago ang {len(diff1)} bytes, lahat sa normals/lo-mesh lang: {seg1_ok}")
    print(f"  posisyon ng {len(covered)} vertex ng IFF = bagong posisyon mula sa OBJ (max error {err:.1f} units): {bool(err <= 1.0)}")
    if not (ok_hdr and seg0_ok and seg1_ok and err <= 1.0 and lo_ok):
        raise SystemExit("VERIFY FAILED - huwag gamitin ang output.")
    return 0


# ============================================================================
# v36: AUTOMATIC UPRES  (512 diffuse/material/normal/hairmask, 256 detail)
# ----------------------------------------------------------------------------
# Ang layout at header formulas ay hinango sa TUNAY na high-res 2K20 iff (PNG1411.iff: 512-base, PNG7504.iff: 2048-base)
# at na-verify (19/19 entry ng tier table, V_t, laki ng pool, raw-size field) sa 256-base template, 512-base at 2048-base.
#
# Layout ng texture pool sa seg1 (nagsisimula sa seg1off ng diffuse):
#     [TAIL: bawat texture ay sariling chain: d, m, n, det, hair]  [IDX2: d,m,n]  [IDX1: d,m,n,det,hair]  [IDX0: top levels]
# Ang unang 3 level ng d/m/n at unang 2 level ng det/hair ay nasa level-major groups; ang iba pang maliliit na level ay nasa TAIL.
# Kaya ang pag-upres ay paglilipat ng lahat ng piraso + bagong tier table sa header (hindi simpleng dagdag sa dulo - nag-noise iyon).
#
# Ang BAGONG top levels ay galing sa MISMONG source ng 2K14 (2048 diffuse -> 512, 1024 hair -> 512/256, normal na ginawa sa
# 512, material 512) kapag posible (hd_texture_pass), kaya may totoong detalye; kung hindi, upsample mula sa 256 ang gamit.
# ============================================================================
_HD_PASS = False                       # True lang habang tumatakbo ang hd_texture_pass (mas malaking size ng mga mapa)
_UP_TEX_TYPE = bytes.fromhex('6990365c')
_UP_ORDER = ['diffuse', 'material', 'normal', 'detail', 'hairmask']
_UP_KIND = {'diffuse': 'etc2', 'material': 'etcrgb8', 'normal': 'rg88raw', 'detail': 'etcrgb8', 'hairmask': 'rgba8raw'}
_UP_CODE = {'diffuse': 0x10, 'material': 0x0f, 'normal': 0x07, 'detail': 0x0f, 'hairmask': 0x01}
_UP_NAME_BY_HASH = {'6a482dae': 'diffuse', '27a62111': 'material', '7ec1fc55': 'normal',
                    'e53c961f': 'detail', '51c65d83': 'hairmask'}
_UP_LM = {'diffuse': 3, 'material': 3, 'normal': 3, 'detail': 2, 'hairmask': 2}   # ilang level ang nasa level-major groups
_UP_OLD_DIMS = {'diffuse': 256, 'material': 256, 'normal': 256, 'detail': 128, 'hairmask': 128}
_UP_NEW_DIMS = {'diffuse': 512, 'material': 512, 'normal': 512, 'detail': 256, 'hairmask': 512}
_UP_TIER_ORDER = [(0x9f, 5), (0x82, 3), (0x81, 5), (0x80, 5)]
_UP_TIER_OFF = 0xa8
_UP_EST_TAIL64 = {'etc2': 5568, 'etcrgb8': 2784}


def _up_lvl_bytes(kind, w):
    if kind == 'etc2':
        return max(1, (w + 3) // 4) ** 2 * 16
    if kind == 'etcrgb8':
        return max(1, (w + 3) // 4) ** 2 * 8
    if kind == 'rg88raw':
        return w * w * 2
    return w * w * 4


def _up_levels(w):
    out = [w]
    while out[-1] > 1:
        out.append(out[-1] // 2)
    return out


def _up_chain(kind, w):
    return sum(_up_lvl_bytes(kind, x) for x in _up_levels(w))


def _up_layout(dims):
    """[(texture, px, offset_sa_pool, bytes)] ayon sa pagkakasunod sa file, at ang kabuuang laki ng pool."""
    out, pos = [], 0
    for t in _UP_ORDER:                                          # TAIL chains
        for px in _up_levels(dims[t])[_UP_LM[t]:]:
            n = _up_lvl_bytes(_UP_KIND[t], px)
            out.append((t, px, pos, n)); pos += n
    for idx in (2, 1, 0):                                        # level-major groups
        for t in _UP_ORDER:
            if idx < _UP_LM[t]:
                px = _up_levels(dims[t])[idx]; n = _up_lvl_bytes(_UP_KIND[t], px)
                out.append((t, px, pos, n)); pos += n
    return out, pos


def _up_virtual_offsets(v0, dims):
    V, pos = {}, v0
    for t in _UP_ORDER:
        V[t] = pos
        pos += (_up_chain(_UP_KIND[t], dims[t]) + 15) // 16 * 16
    last = _UP_ORDER[-1]
    return V, V[last] + _up_chain(_UP_KIND[last], dims[last])


def _up_size_9f(t, dims):
    k = _UP_KIND[t]
    lv = _up_levels(dims[t])[2 if t in ('diffuse', 'material', 'normal') else 1:]
    if k in ('etc2', 'etcrgb8'):
        return sum(_up_lvl_bytes(k, x) for x in lv if x >= 128) + _UP_EST_TAIL64[k]
    return sum(_up_lvl_bytes(k, x) for x in lv if x >= 2)


def _up_tier_entries(V, v0, dims):
    ents = [((4 * v0) << 8 | 0xbf, 0)]
    for code, cnt in _UP_TIER_ORDER:
        for i in range(cnt):
            t = _UP_ORDER[i]; k = _UP_KIND[t]; lv = _up_levels(dims[t])
            s0, s1, s2 = (_up_lvl_bytes(k, lv[j]) for j in range(3))
            if code == 0x80:
                A, B = 4 * s0, V[t]
            elif code == 0x81:
                A, B = s0, V[t] + s0
            elif code == 0x82:
                A, B = s1, V[t] + s0 + s1
            else:
                A, B = _up_size_9f(t, dims), V[t] + s0 + s1 + (s2 if i < 3 else 0)
            ents.append((A << 8 | code, B))
    return ents


def _up_read_pairs(hdr):
    return [struct.unpack_from('<QQ', hdr, _UP_TIER_OFF + 16 * i) for i in range(19)]


def _up_rs(a, w, h, how):
    from PIL import Image
    return np.asarray(Image.fromarray(np.ascontiguousarray(a, dtype=np.float32), mode='F').resize((w, h), how),
                      dtype=np.float32)


def _up_up2x(img, iters=4):
    from PIL import Image
    H, W, Cn = img.shape
    out = np.empty((2 * H, 2 * W, Cn), np.float32)
    for c in range(Cn):
        t = img[:, :, c].astype(np.float32)
        cur = np.clip(_up_rs(t, 2 * W, 2 * H, Image.LANCZOS), 0, 255)
        for _ in range(iters):
            err = t - cur.reshape(H, 2, W, 2).mean((1, 3))
            cur = np.clip(cur + _up_rs(err, 2 * W, 2 * H, Image.BICUBIC), 0, 255)
        out[:, :, c] = cur
    return out


def _up_down2x(img):
    H, W = img.shape[:2]
    return img.reshape(H // 2, 2, W // 2, 2, -1).mean((1, 3))


def _up_u8(a):
    return np.clip(np.rint(a), 0, 255).astype(np.uint8)


class _UpPlanes:
    """Float na representasyon ng isang level (para sa upsample/downsample/encode)."""
    def __init__(self, kind, arr):
        self.kind, self.a = kind, arr

    @staticmethod
    def from_bytes(kind, raw, w):
        if kind == 'etc2':
            rgb = np.asarray(_decode(raw, w, w, 'etc2'))[:, :, :3].astype(np.float32)
            al = decode_eac_alpha_image(raw, w, w).astype(np.float32)
            return _UpPlanes(kind, np.dstack([rgb, al[:, :, None] if al.ndim == 2 else al]))
        if kind == 'etcrgb8':
            return _UpPlanes(kind, np.asarray(_decode(raw, w, w, 'etcrgb8'))[:, :, :3].astype(np.float32))
        if kind == 'rg88raw':
            return _UpPlanes(kind, np.asarray(_decode(raw, w, w, 'rg88raw'))[:, :, :2].astype(np.float32))
        return _UpPlanes(kind, np.asarray(_decode(raw, w, w, 'rgba8raw')).astype(np.float32)[:, :, :4])

    def up(self, iters=4):
        a, k = self.a, self.kind
        if k == 'rg88raw':                       # panatilihin |xy| <= 1
            v = _up_up2x(a, iters) / 255.0 * 2 - 1
            v = v / np.maximum(np.sqrt((v ** 2).sum(2, keepdims=True)), 1.0)
            return _UpPlanes(k, ((v + 1) * 0.5 * 255.0).astype(np.float32))
        if k == 'rgba8raw':                      # premultiplied para walang dark halo sa gilid ng hair
            al = a[:, :, 3:4]; pm = a[:, :, :3] * al / 255.0
            up_pm, up_al, up_rgb = _up_up2x(pm, iters), _up_up2x(al, iters), _up_up2x(a[:, :, :3], iters)
            rgb = np.where(up_al > 2.0, up_pm * 255.0 / np.maximum(up_al, 1.0), up_rgb)
            return _UpPlanes(k, np.concatenate([np.clip(rgb, 0, 255), up_al], 2).astype(np.float32))
        return _UpPlanes(k, _up_up2x(a, iters))

    def down(self):
        a, k = self.a, self.kind
        if k == 'rgba8raw':                      # premultiplied box-down (walang dark halo)
            al = _up_down2x(a[:, :, 3:4]); pm = _up_down2x(a[:, :, :3] * a[:, :, 3:4] / 255.0)
            rgb = np.where(al > 0.5, pm * 255.0 / np.maximum(al, 0.5), _up_down2x(a[:, :, :3]))
            return _UpPlanes(k, np.concatenate([np.clip(rgb, 0, 255), al], 2).astype(np.float32))
        return _UpPlanes(k, _up_down2x(a))

    def encode(self):
        a, k = _up_u8(self.a), self.kind
        if k in ('etc2', 'etcrgb8') and (a.shape[0] < 4 or a.shape[1] < 4):      # 2x2 at 1x1: isang 4x4 block (edge pad)
            a = np.pad(a, ((0, 4 - a.shape[0]), (0, 4 - a.shape[1]), (0, 0)), mode='edge')
        if k == 'etc2':
            return encode_etc2_image(a[:, :, :3], alpha=a[:, :, 3])
        if k == 'etcrgb8':
            return encode_etcrgb8_image(a)
        return a.tobytes()


def _up_write_dims(s0, o, nw):
    """w/h sa +0xc8/+0xca; size-bits sa u16 @ +0xc6: ((log2(w)+1) << 6) | low6   (128->0x202, 512->0x282, 2048->0x302)."""
    s0[o + 0xc8:o + 0xca] = struct.pack('<H', nw)
    s0[o + 0xca:o + 0xcc] = struct.pack('<H', nw)
    old = struct.unpack_from('<H', s0, o + 0xc6)[0]
    s0[o + 0xc6:o + 0xc8] = struct.pack('<H', ((int(np.log2(nw)) + 1) << 6) | (old & 0x3f))


def _up_read_tex(raw):
    hs, chunks, end = read_container(raw)
    if len(chunks) != 2:
        raise RuntimeError(f"{len(chunks)} chunks (inaasahan: 2)")
    s0 = chunks[0]['data']
    ents = [e for e in parse_resource_table(raw, hs) if e['type'] == _UP_TEX_TYPE and e['seg1off'] > 0]
    ents.sort(key=lambda e: e['seg1off'])
    if [_UP_NAME_BY_HASH.get(e['name'].hex()) for e in ents] != _UP_ORDER:
        raise RuntimeError("hindi ang inaasahang 5 texture (diffuse, material, normal, detail, hairmask)")
    E = dict(zip(_UP_ORDER, ents))
    dims = {t: struct.unpack_from('<H', s0, E[t]['desc'] + 0xc8)[0] for t in _UP_ORDER}
    for t in _UP_ORDER:
        code = struct.unpack_from('<I', s0, E[t]['desc'] + 0x10)[0]
        h = struct.unpack_from('<H', s0, E[t]['desc'] + 0xca)[0]
        if code != _UP_CODE[t] or h != dims[t]:
            raise RuntimeError(f"{t}: hindi inaasahang descriptor (code={code:#x}, {dims[t]}x{h})")
    return hs, chunks, end, E, dims


def upres_check(raw, log=print):
    """I-verify ang header (tier table, V_t, raw-size field) at na magkakatugma ang lahat ng mip level."""
    hs, chunks, end, E, dims = _up_read_tex(raw)
    s1 = bytes(chunks[1]['data']); V = {t: E[t]['seg1off'] for t in _UP_ORDER}; v0 = V['diffuse']
    ok_t = _up_tier_entries(V, v0, dims) == _up_read_pairs(raw[:hs])
    vv, vend = _up_virtual_offsets(v0, dims)
    lay, tot = _up_layout(dims)
    ok_h = (vv == V and tot == len(s1) - v0 and struct.unpack_from('<Q', raw, 120)[0] == vend)
    pos = {(t, px): (off, n) for t, px, off, n in lay}
    worst = 0.0; rows = []
    for t in _UP_ORDER:
        k = _UP_KIND[t]; lv = _up_levels(dims[t]); errs = []
        for i in range(len(lv) - 1):
            w = lv[i]
            if w < 8:
                break
            a = _UpPlanes.from_bytes(k, s1[v0 + pos[(t, w)][0]:v0 + pos[(t, w)][0] + pos[(t, w)][1]], w).a
            b = _UpPlanes.from_bytes(k, s1[v0 + pos[(t, w // 2)][0]:v0 + pos[(t, w // 2)][0] + pos[(t, w // 2)][1]], w // 2).a
            kk = min(a.shape[2], b.shape[2], 3)
            errs.append(round(float(np.abs(_up_down2x(a[:, :, :kk]) - b[:, :, :kk]).mean()), 1))
        worst = max(worst, max(errs)); rows.append((t, dims[t], errs))
    for t, d_, errs in rows:
        log(f"    {t:9s} {d_:4d}px  level->susunod na error: {errs}")
    log(f"    header: tier table {'OK' if ok_t else 'MALI'}, offsets/laki {'OK' if ok_h else 'MALI'}")
    return bool(ok_t and ok_h and worst < 40)


def upres_apply(raw, new_dims, external=None, iters=4, log=print, refresh_tails=False):
    """Gawing mas mataas ang resolution ng 2K20 .iff (bytes) - ibinabalik ang bagong bytes.
    external: {(texture, px): encoded bytes} - mga bagong level na galing sa totoong source (hindi upsample)."""
    external = external or {}
    hs, chunks, end, E, old_dims = _up_read_tex(raw)
    s0, s1 = chunks[0]['data'], chunks[1]['data']; old_len = len(s1)
    for t in _UP_ORDER:
        r = new_dims[t] / old_dims[t]
        if r < 1 or r != int(r) or int(r) & (int(r) - 1):
            raise RuntimeError(f"{t}: ang {old_dims[t]} -> {new_dims[t]} ay hindi pagtaas na power of 2")
    v0 = E['diffuse']['seg1off']
    V_old, vend_old = _up_virtual_offsets(v0, old_dims)
    old_lay, old_pool = _up_layout(old_dims)
    if (v0 + old_pool != old_len or {t: E[t]['seg1off'] for t in _UP_ORDER} != V_old
            or struct.unpack_from('<Q', raw, 120)[0] != vend_old):
        raise RuntimeError("hindi tugma ang layout ng file sa inaasahan (hindi 256-base na 2K20 template?)")
    old = {(t, px): bytes(s1[v0 + off:v0 + off + n]) for t, px, off, n in old_lay}
    if refresh_tails:
        # Ang ConvertX ay sumusulat ng lod2 (64px) 128 bytes na MAAGA sa tunay na posisyon nito (kaya may "lod2 layout" na roll/dy
        # bilang kabayaran) - kaya may maliit na dumi sa dulo ng 64px level at sa dulo ng tail group, at ang 32px pababa ay
        # LUMANG data pa ng template. Buuin ulit ang lahat ng level na mas maliit sa 128px (d/m/n) / 64px (hair) mula sa MALINIS
        # na level sa itaas nila, para tugma ang buong mip chain sa bagong mukha (kahit malayo ang camera / lod2).
        for t in ('diffuse', 'material', 'normal', 'hairmask'):
            k = _UP_KIND[t]
            base_px = 64 if t == 'hairmask' else 128
            pl = _UpPlanes.from_bytes(k, old[(t, base_px)], base_px); px = base_px
            while px > 1:
                pl = pl.down(); px //= 2
                blob = pl.encode()
                if len(blob) != _up_lvl_bytes(k, px) or (t, px) not in old:
                    raise RuntimeError(f"{t} {px}px: hindi tugma ang tail piece")
                old[(t, px)] = blob
        log("    mga level na mas maliit (d/m/n: 64px pababa, hair: 32px pababa): binuo ulit mula sa malinis na level sa itaas")
    new = {}
    for t in _UP_ORDER:
        if new_dims[t] == old_dims[t]:
            continue
        k, target = _UP_KIND[t], new_dims[t]
        need = []; px = old_dims[t]
        while px < target:
            px *= 2; need.append(px)
        how = {}
        for px in need:                                         # 1) mga level na galing sa totoong source
            if (t, px) in external:
                new[(t, px)] = external[(t, px)]; how[px] = 'source'
        for px in reversed(need):                               # 2) ang nasa pagitan: hango (box-down) sa level sa itaas na galing sa source
            if (t, px) not in new and (t, 2 * px) in new:
                new[(t, px)] = _UpPlanes.from_bytes(k, new[(t, 2 * px)], 2 * px).down().encode(); how[px] = 'hango sa source'
        for px in need:                                         # 3) ang natitira: upsample mula sa pinakamalapit na mas mababang level
            if (t, px) not in new:
                base = new.get((t, px // 2)) or old[(t, px // 2)]
                new[(t, px)] = _UpPlanes.from_bytes(k, base, px // 2).up(iters).encode(); how[px] = 'upsample'
        for px in need:
            if len(new[(t, px)]) != _up_lvl_bytes(k, px):
                raise RuntimeError(f"{t} {px}px: maling laki ng piraso ({len(new[(t, px)])})")
            log(f"    {t:9s} {px}x{px}  ({how[px]})")
    new_lay, new_pool = _up_layout(new_dims)
    pool = bytearray()
    for t, px, off, n in new_lay:
        src = new.get((t, px)) or old.get((t, px))
        if src is None or len(src) != n or off != len(pool):
            raise RuntimeError(f"walang source para sa {t} {px}px")
        pool += src
    chunks[1]['data'] = bytearray(s1[:v0]) + pool; chunks[1]['modified'] = True
    for t in _UP_ORDER:
        if new_dims[t] != old_dims[t]:
            _up_write_dims(s0, E[t]['desc'], new_dims[t])
    chunks[0]['modified'] = True
    hdr = bytearray(raw)
    V_new, vend_new = _up_virtual_offsets(v0, new_dims)
    for t in _UP_ORDER:
        struct.pack_into('<Q', hdr, E[t]['hdr_off'] + 24, V_new[t])
    for i, (A, B) in enumerate(_up_tier_entries(V_new, v0, new_dims)):
        struct.pack_into('<QQ', hdr, _UP_TIER_OFF + 16 * i, A, B)
    struct.pack_into('<Q', hdr, 120, vend_new)
    out = rebuild_container(bytes(hdr), hs, chunks)
    _h2, ch2, _e2 = read_container(out)
    if bytes(ch2[1]['data'][:v0]) != bytes(s1[:v0]):
        raise RuntimeError("nagbago ang bahagi ng seg1 bago ang texture pool")
    return out


def _up_resample_bytes(kind, raw, w0, target, iters=4):
    """Upsample ng isang naka-encode na mapa (w0 -> target) para i-prefill ang scratch ng hd pass."""
    pl = _UpPlanes.from_bytes(kind, raw, w0); px = w0
    while px < target:
        pl = pl.up(iters); px *= 2
    return pl.encode()


def hd_texture_pass(src_raw, s_hdr, s0, s1, d1, maps, args, new_dims, log=print):
    """Patakbuhin ulit ang MGA WRITER NG TEXTURE (diffuse, material, normal, hairmask) sa mas malalaking mapa (scratch buffer)
    gamit ang PAREHONG opsyon at ang MISMONG source ng 2K14, para ang bagong top levels ay may totoong detalye.
    Returns {(texture, px): bytes} para sa upres_apply."""
    global _HD_PASS
    import copy, io, contextlib
    old_dims = _UP_OLD_DIMS
    spec = []                                             # (map name, texture, px)
    for t, nm in (('diffuse', 'diffuse'), ('material', 'material'), ('normal', 'normal'), ('hairmask', 'hairmask')):
        N = new_dims[t]
        if N > old_dims[t] and nm in maps:
            spec.append((nm, t, N))
            if N // 2 > old_dims[t]:                       # higit sa 2x ang pagtaas: isama ang susunod na level ('lo_' na pangalan)
                spec.append(('lo_' + nm, t, N // 2))       # (ang mas mababang level pa ay upsample na lang)
    if not spec:
        return {}
    fmt_of = {'diffuse': 'etc2', 'material': 'etcrgb8', 'normal': 'rg88raw', 'hairmask': 'rgba8raw',
              'lo_diffuse': 'etc2', 'lo_material': 'etcrgb8', 'lo_normal': 'rg88raw', 'lo_hairmask': 'rgba8raw'}
    fake, regions, pos = {}, [], 0
    for nm, t, N in spec:
        n = _up_lvl_bytes(fmt_of[nm], N)
        fake[nm] = (pos, N, N, fmt_of[nm]); regions.append((nm, t, N, pos, n)); pos += n
    scratch = bytearray(pos)
    prefilled = set()
    for nm, t, N, o, n in regions:                        # prefill: upsample ng resulta ng pass 1 - kailangan lang kapag binabasa ng writer ang 'cur'
        base = nm[3:] if nm.startswith('lo_') else nm
        po, pw, ph, pf = maps[base]
        raw_b = bytes(d1[po:po + _up_lvl_bytes(pf, pw)])
        if nm in ('hairmask', 'lo_hairmask') or (base == 'material' and getattr(args, 'material_tex', 'extract') == 'tone'):
            scratch[o:o + n] = _up_resample_bytes(pf, raw_b, pw, N)       # raw ang hair (mabilis); tone lang ang material
            prefilled.add(nm)
        elif nm == 'diffuse':                                              # alpha lang ang kailangan (kung walang alpha ang source)
            pl = _UpPlanes.from_bytes(pf, raw_b, pw); px_ = pw
            al = pl.a[:, :, 3:4]
            while px_ < N:
                al = _up_up2x(al, 4); px_ *= 2
            args._hd_alpha = _up_u8(al[:, :, 0])

    args_hd = copy.copy(args)
    args_hd.preview = None
    args_hd.export_hair_dds = None
    buf = io.StringIO()
    _HD_PASS = True
    try:
        with contextlib.redirect_stdout(buf):
            convert_texture(src_raw, s_hdr, s0, s1, scratch, args_hd, dst_raw=None, d_hdr=None, maps_override=fake)
    finally:
        _HD_PASS = False
    pieces = {}
    for nm, t, N, o, n in regions:
        blob = bytes(scratch[o:o + n])
        if nm not in prefilled and not any(blob):         # hindi isinulat ng writer -> upsample na lang (fallback ng upres_apply)
            log(f"    {t:9s} {N}x{N}: hindi isinulat ng pass 2 -> upsample mula sa 256")
            continue
        pieces[(t, N)] = blob
        base = nm[3:] if nm.startswith('lo_') else nm
        po, pw, ph, pf = maps[base]
        a = _UpPlanes.from_bytes(pf, bytes(d1[po:po + _up_lvl_bytes(pf, pw)]), pw).a
        b = _UpPlanes.from_bytes(pf, pieces[(t, N)], N).a
        f = N // pw
        kk = min(a.shape[2], b.shape[2], 3)
        bb = b[:, :, :kk].reshape(pw, f, pw, f, kk).mean((1, 3))
        log(f"    {t:9s} {N}x{N} mula sa source: pagkakaiba vs {pw}px ng pass 1 = {np.abs(bb - a[:, :, :kk]).mean():.2f} (MAE)")
    return pieces


def _resolve_input(path, what):
    """(v37) Hanapin ang input file kahit walang extension o iba ang laki ng letra: 'png2k14' -> 'Png2k14.iff'."""
    if os.path.isfile(path):
        return path
    d0 = os.path.dirname(path) or '.'
    dirs = [d0]
    if not os.path.isabs(path) and not os.path.dirname(path):      # relative na pangalan lang: hanapin din sa folder ng script
        sd = os.path.dirname(os.path.abspath(__file__))
        if sd not in dirs:
            dirs.append(sd)
    base = os.path.basename(path)
    names = [base]
    if not base.lower().endswith('.iff'):
        names += [base + '.iff', base + '.IFF']
    for d in dirs:
        for nm in names:                                           # eksaktong pangalan (may/walang extension)
            c = os.path.join(d, nm)
            if os.path.isfile(c):
                return c
        want = {n.lower() for n in names}
        try:
            for f in sorted(os.listdir(d)):                        # hindi pinapansin ang laki ng letra
                if f.lower() in want and os.path.isfile(os.path.join(d, f)):
                    return os.path.join(d, f)
        except OSError:
            pass
    try:
        found = sorted(f for f in os.listdir(d0) if f.lower().endswith('.iff'))
    except OSError:
        found = []
    raise SystemExit(f"--{what}: hindi mahanap ang '{path}' (sinubukan din ang .iff / .IFF at kahit anong laki ng letra).\n"
                     f"  Mga .iff sa '{d0}': {', '.join(found) if found else '(wala)'}")


# ============================================================================
# v46: TINT ENGINE - awtomatikong itinatakda ang FX tint ng DIFFUSE at MATERIAL ng 2K20 na output
# ----------------------------------------------------------------------------
# Sa bawat 240-byte texture descriptor sa seg0 ng 2K20 .iff, sa +0x40, may dalawang vec4 ng float32 (32 bytes):
#     +0x40 TINT (R,G,B,A) - ipinaparami ng game sa texture      +0x50 INVERSE (1/R,1/G,1/B,1/A)
# Ang DIFFUSE (6a482dae) at MATERIAL (27a62111) lang ang may tint sa mga default na 2K20 (ang iba ay (1,1,1,1)). Dahil ang diffuse
# ng 2K14 ay may TOTOONG kulay, nagdodoble ang tint ng template. Ito ang gawa ng remove_tint.py, ngayon ay AUTOMATIC na sa convert:
# ang 32 bytes lang ng diffuse at material descriptor ang binabago (default 0.7 0.7 0.7 0.7; --tint para palitan, --no-tint para
# patayin). Ginagawa sa _write_out() - kaya ang in-memory na output na ginagamit ng VERIFY/upres ay hindi nagagalaw, at lahat ng
# isinusulat na IFF (HD, SD, 256-base, --keep-256, hair GROW, obj mode) ay pare-parehong may tint. Hindi kailanman nagiging
# dahilan para pumalpak ang convert: kapag may problema, isusulat ang output na walang binago at may BABALA.
# ============================================================================
_TINT_DEFAULT = (0.7, 0.7, 0.7, 0.7)
_TINT_ACTIVE = None                     # (R,G,B,A) na isusulat; None = huwag galawin ang tint ng template (itinatakda ng main())
_TINT_T_TEX = bytes.fromhex('6990365c')        # type ng texture resource
_TINT_T_BUF = bytes.fromhex('5d9b6ce2')        # type ng mesh/buffer resource
_TINT_NAMES = {'6a482dae': 'diffuse', '27a62111': 'material', '7ec1fc55': 'normal', 'e53c961f': 'detail', '51c65d83': 'hairmask'}
_TINT_TARGETS = ('diffuse', 'material')
_TINT_DESC = 240                        # laki ng texture descriptor
_TINT_OFF = 0x40                        # TINT + INVERSE = 8 float32 = 32 bytes
_TINT_LEN = 32


def _tint_f32(vals):
    return struct.unpack('<%df' % len(vals), struct.pack('<%df' % len(vals), *vals))


def _tint_expand(vals):
    """1 numero -> (v,v,v,1.0) | 3 -> (r,g,b,1.0) | 4 -> (r,g,b,a)."""
    if len(vals) == 1:
        return (vals[0], vals[0], vals[0], 1.0)
    if len(vals) == 3:
        return (vals[0], vals[1], vals[2], 1.0)
    return tuple(vals)


def _tint_fmt4(v):
    return '(' + ', '.join(f'{x:.4f}' for x in v[:4]) + ')'


def _tint_check(vals):
    """Ibinabalik ang mensahe ng error (str) o None kung tanggap."""
    if len(vals) not in (1, 3, 4):
        return (f"--tint: kailangan ng 1, 3, o 4 na numero (nakuha: {len(vals)}). Kung ang sobra ay ang 512 (HD_RES), "
                f"ilagay ang 512 BAGO ang --tint (hal. --src X --dst Y 512 --tint 0.7 0.7 0.7 0.7).")
    for x in vals:
        if not (x == x) or x in (float('inf'), float('-inf')) or x <= 0.0 or x > 100.0:
            return f"--tint: hindi tanggap ang {x:g} (dapat > 0 at <= 100)."
    return None


def _tint_parse_table(hdr, seg0_len):
    """(name_hash, type_hex, a_offset_sa_seg0) at layout ('2K20' o '2K14'). HINDI umaasa sa fixed na laki ng entry: hinahanap ang
    bawat entry ng kilalang type (texture/buffer) kahit saan sa table - may mga file na may DAGDAG na resource (FX parameter block,
    type a51598b6, mas maikli ang entry) sa gitna ng table."""
    hits = [i for i in (hdr.find(_TINT_T_TEX), hdr.find(_TINT_T_BUF)) if i >= 4]
    if not hits:
        raise ValueError("walang resource table sa header")
    first = min(hits) - 4
    pos = sorted({m.start() for t in (_TINT_T_TEX, _TINT_T_BUF) for m in re.finditer(re.escape(t), hdr) if m.start() >= first + 4})
    for layout, fmt, need in (('2K20', '<QQQ', 28), ('2K14', '<III', 16)):
        ents, ok = [], True
        for p in pos:
            if p + need > len(hdr):
                ok = False
                break
            flag, a, _b = struct.unpack_from(fmt, hdr, p + 4)
            tex = hdr[p:p + 4] == _TINT_T_TEX
            if flag > 0xFF or a > seg0_len or a % 16 != 0 or (tex and a + _TINT_DESC > seg0_len):
                ok = False
                break
            ents.append((hdr[p - 4:p].hex(), hdr[p:p + 4].hex(), a))
        if ok and len(ents) >= 2:
            return ents, layout
    raise ValueError("hindi mabasa ang resource table")


def _tint_scan_pairs(seg0):
    """(tint, 1/tint) na pares (16-byte aligned, A=1.0, RGB < 1, eksaktong reciprocal) saanman sa seg0 - pangalawang proteksyon."""
    out = []
    for off in range(0, len(seg0) - 31, 16):
        v = struct.unpack_from('<8f', seg0, off)
        if v[3] != 1.0 or v[7] != 1.0 or not all(x == x and abs(x) != float('inf') for x in v):
            continue
        if all(0.02 <= x <= 0.999 for x in v[:3]) and all(abs(v[i] * v[4 + i] - 1.0) < 0.005 for i in range(3)):
            out.append(off)
    return out


def _tint_classify(t, inv):
    """'neutral' | 'tint' | 'unknown' (hindi pamilyar ang laman - hindi gagalawin)."""
    allv = list(t) + list(inv)
    if not all(x == x and abs(x) != float('inf') for x in allv):
        return 'unknown'
    if not (0.0 < t[3] <= 100.0) or not (0.0 <= inv[3] <= 1000.0):
        return 'unknown'
    if any(not (0.0 < x <= 100.0) for x in t[:3]) or any(not (0.0 <= x <= 1000.0) for x in inv[:3]):
        return 'unknown'
    t_neutral = all(x == 1.0 for x in t)
    inv_active = any(x != 1.0 for x in inv[:3]) and any(x != 0.0 for x in inv[:3])
    return 'neutral' if (t_neutral and not inv_active) else 'tint'


def tint_apply_bytes(data, tint):
    """(v46) Itakda ang TINT (R,G,B,A) ng diffuse at material sa 2K20 na .iff (bytes). INVERSE = 1/tint (gaya ng orihinal na data).
    Ibinabalik ang (bagong_bytes, mensahe). HINDI nagtataas ng error: kapag may problema, ibabalik ang orihinal na data at BABALA."""
    try:
        hs, chunks, _end = read_container(data)
        seg0 = chunks[0]['data']
        old0 = bytes(seg0)
        old1 = bytes(chunks[1]['data'])
        table, layout = _tint_parse_table(bytes(data[:hs]), len(seg0))
        if layout != '2K20':
            return data, "TINT (v46): 2K14 layout ang output - walang tint engine; walang binago."
        t4 = _tint_f32(_tint_expand(tint))
        inv4 = _tint_f32(tuple(1.0 / x for x in t4))
        want8 = list(t4) + list(inv4)
        edits, notes, covered = [], [], set()
        for name, typ, a in table:
            if typ != _TINT_T_TEX.hex():
                continue
            covered.add(a + _TINT_OFF)
            label = _TINT_NAMES.get(name, name)
            if label not in _TINT_TARGETS:
                continue
            cur = list(struct.unpack_from('<8f', seg0, a + _TINT_OFF))
            if _tint_classify(cur[:4], cur[4:]) == 'unknown':
                notes.append(f"BABALA: hindi ginalaw ang {label} - hindi pamilyar ang laman ng tint block (+0x40)")
                continue
            if cur != want8:
                edits.append((label, a))
        stray = [o for o in _tint_scan_pairs(seg0) if o not in covered]
        if stray:
            notes.append("BABALA: may (tint, 1/tint) na pares sa seg0 sa labas ng diffuse/material descriptor ("
                         + ', '.join(f'seg0+{o:#x}' for o in stray) + ") - hindi ginalaw")
        if not edits:
            msg = "TINT (v46): pareho na ang tint ng diffuse/material (o walang nakitang diffuse/material descriptor) - walang binago."
            return data, '; '.join([msg] + notes)
        for _lbl, a in edits:
            struct.pack_into('<8f', seg0, a + _TINT_OFF, *want8)
        chunks[0]['modified'] = True
        out = rebuild_container(data, hs, chunks)
        # ---- VERIFY (sa memory) bago tanggapin
        hs2, ch2, end2 = read_container(out)
        problems = []
        if hs2 != hs or struct.unpack_from('>I', out, 8)[0] != end2:
            problems.append("header/end field")
        if bytes(ch2[1]['data']) != old1:
            problems.append("nagbago ang seg1")
        allowed = set()
        for _lbl, a in edits:
            allowed.update(range(a + _TINT_OFF, a + _TINT_OFF + _TINT_LEN))
        new0 = bytes(ch2[0]['data'])
        if len(new0) != len(old0) or any(i not in allowed for i in (i for i in range(len(old0)) if old0[i] != new0[i])):
            problems.append("may nabagong byte sa labas ng tint block")
        for _lbl, a in edits:
            if list(struct.unpack_from('<8f', new0, a + _TINT_OFF)) != want8:
                problems.append(f"hindi tumugma ang isinulat na tint ng {_lbl}")
        if problems:
            return data, f"BABALA tint (v46): pumalpak ang verify ({'; '.join(problems)}) - isinulat ang output na WALANG tint na binago."
        msg = (f"TINT (v46): {', '.join(l for l, _ in edits)} -> tint {_tint_fmt4(t4)} | inverse {_tint_fmt4(inv4)} "
               f"(seg1 at lahat ng ibang byte ng seg0 ay hindi nagbago)")
        return out, '; '.join([msg] + notes)
    except (Exception, SystemExit) as e:
        return data, f"BABALA tint (v46): {type(e).__name__}: {e} - isinulat ang output na WALANG tint na binago."


def _tint_configure(tint, off):
    """Itakda ang tint na gagamitin ng _write_out(). off=True -> huwag galawin ang tint ng template."""
    global _TINT_ACTIVE
    _TINT_ACTIVE = None if off else tuple(_TINT_DEFAULT if tint is None else _tint_expand(tint))


def _write_out(path, data):
    """(v37) Isulat ang file; gagawin ang folder (RESULTS/HD, RESULTS/SD) kung wala pa.
    (v46) Kung may _TINT_ACTIVE, itatakda muna ang tint ng diffuse/material ng output (tingnan ang TINT ENGINE sa itaas)."""
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    if _TINT_ACTIVE is not None:
        data, _msg = tint_apply_bytes(data, _TINT_ACTIVE)
        print(f"  {_msg}  [{os.path.basename(path)}]")
    with open(path, 'wb') as f:
        f.write(data)


def main(argv=None):
    ap = argparse.ArgumentParser(description="2K14 cyberface .iff -> 2K20 .iff (shape + diffuse), generic")
    ap.add_argument('--src', default=None, help="2K14 .iff (para sa 2K14 -> 2K20)")
    ap.add_argument('--src-obj', default=None, metavar='MODIFIED.OBJ',
                    help="(v35) OBJ (galing sa EXTRACT-MESHx.PY at in-edit sa Blender) na isusulat sa --dst na 2K20 IFF: ire-remodel ang head at hair. "
                         "Kailangan ang --orig-obj. Walang gagawing texture.")
    ap.add_argument('--orig-obj', default=None, metavar='ORIGINAL.OBJ',
                    help="(v35) ang OBJ na na-export ng EXTRACT-MESHx.PY mula sa PAREHONG --dst bago i-edit (para malaman kung aling vertex ang alin)")
    ap.add_argument('--obj-fit', choices=['auto', 'none'], default='auto',
                    help="(v35) auto = alamin ang scale/translation ng Blender (na-snap sa karaniwang scale); none = huwag mag-fit")
    ap.add_argument('--obj-group-fit', choices=['none', 'translate'], default='none',
                    help="(v35) none (DEFAULT) = sundin nang eksakto ang OBJ, pati ang pagkakaiba ng posisyon ng Hair_Beard sa Head. "
                         "translate = alisin ang RIGID na paglipat (translation) ng bawat group kumpara sa Head (kapag aksidenteng nagalaw "
                         "ang buong Hair_Beard object sa Blender); ang mga indibidwal na edit ng vertex ay nananatili.")
    ap.add_argument('--obj-max-move', type=float, default=None, metavar='U',
                    help="(v35) kapag may vertex na lumampas sa U (units ng OBJ) ang galaw mula sa orihinal (pagkatapos ng group offset), "
                         "ibalik ito sa orihinal na posisyon (+group offset). Para sa mga aksidenteng 'spike' sa Blender. Default: huwag galawin, babala lang.")
    ap.add_argument('--obj-scale', type=float, default=None, metavar='S',
                    help="(v35) pilitin ang scale mula modified.obj papunta sa units ng original.obj (hal. 2.5 kapag 0.4 ang import scale ng Blender)")
    ap.add_argument('res', nargs='?', type=int, default=512, metavar='HD_RES',
                    help="(v37) HD resolution: 512 o 1024 (default 512). 256 = SD lang. Awtomatikong gumagawa ng HD AT SD: "
                         "RESULTS/HD/<src>HD.iff at RESULTS/SD/<src>SD.iff (SD: lahat 256, kasama ang hairmask).")
    ap.add_argument('--dst', required=True, help="2K20 .iff (target/template)")
    ap.add_argument('--out', default=None,
                    help="(opsyonal, lumang mode) isang output file lang. Kung wala, HD+SD ang gagawin sa RESULTS/")
    ap.add_argument('--no-shape', action='store_true', help="texture lang")
    ap.add_argument('--no-texture', action='store_true', help="shape lang")
    ap.add_argument('--thr', type=float, default=0.05,
                    help="max 'residual' (fraction): gaano kalayo ang galaw ng submesh sa galaw ng katabing balat para "
                         "ituring na tunay na katumbas (default 0.05). Hindi na ito batay sa layo ng hugis ng mukha.")
    ap.add_argument('--align', choices=['none', 'y', 'xyz'], default='none',
                    help="default none = eksaktong 2K14 coordinates (tama para sa 2K14->2K20)")
    ap.add_argument('--hair', choices=['auto', 'off', 'force'], default='auto',
                    help="hair reshape: auto (default) = i-fit ang hair submesh sa hugis ng hair ng 2K14; "
                         "off = huwag; force = laktawan ang safety check")
    ap.add_argument('--hair-sub', default=None,
                    help="submesh index ng hair sa target (default: huling submesh). Puwede ring "
                         "listahan na pinaghiwalay ng kuwit (hal. '12,9') kung may hiwalay na submesh "
                         "ang balbas/bigote (facial hair) na gusto mo ring i-fit tulad ng ulong buhok - "
                         "hindi ito otomatikong nakikilala, kaya kailangang ituro ang index (tingnan ang "
                         "listahan ng submesh na naka-print bago ito i-set).")
    ap.add_argument('--src-hair-sub', default=None,
                    help="katumbas na listahan ng submesh index sa 2K14 (dapat pareho ang bilang ng item "
                         "sa --hair-sub, at magkatugma ang pagkasunod-sunod)")
    ap.add_argument('--hair-tex', choices=['tone', 'off', 'src', 'dds'], default=None,
                    help="tone (default) = i-retone ang hairmask sa kulay ng buhok ng 2K14; off = huwag galawin; "
                         "(v26) src = gamitin ang RGB+ALPHA ng hair/facial-hair texture ng 2K14 mismo (tulad ng 2K14, walang retone); "
                         "dds = RGB+ALPHA mula sa --hair-dds (awtomatiko kapag may --hair-dds)")
    ap.add_argument('--hair-dds', default=None, metavar='FILE.dds',
                    help="(v26) sariling .dds para sa hair/facial-hair texture (8.8.8.8 ARGB 32bpp unsigned, may/walang mip maps, "
                         "hindi flipped - tulad ng settings sa NVIDIA dds plugin). Ang RGB at ALPHA nito ang isusulat sa hairmask/"
                         "lo_hairmask ng 2K20 (lossless box-down). Kailangang 2K14 UV layout ang .dds (ang UV ng na-remodel na hair).")
    ap.add_argument('--export-hair-dds', nargs='?', const='AUTO', default=None, metavar='FILE.dds',
                    help="(v26) isulat ang hair/facial-hair texture ng 2K14 bilang .dds (8.8.8.8 ARGB 32bpp unsigned + mip maps) "
                         "para ma-edit sa Photoshop; default na pangalan: <out>_hair.dds")
    ap.add_argument('--hair-alpha', choices=['copy', 'keep'], default='copy',
                    help="copy (default) = kopyahin ang ALPHA channel ng 2K14 diffuse (hair/kilay/bigote/balbas) "
                         "papunta sa alpha ng diffuse ng 2K20 (hi/lo/lod2); keep = iwan ang alpha ng target")
    ap.add_argument('--hair-mode', choices=['remodel', 'reshape'], default='remodel',
                    help="(v24) remodel (DEFAULT) = PALITAN ang hair mesh ng target (position, UV/normal/tangent, index) "
                         "ng eksaktong hair mesh ng 2K14, in-place; kapag hindi kasya, awtomatikong reshape. "
                         "reshape = dating gawi (hinihila lang ang hair ng target sa hugis ng 2K14, ang topology ng "
                         "target ang nananatili).")
    ap.add_argument('--no-repair-hairtex', action='store_true',
                    help="(v49) Patayin ang pag-ayos ng sirang hair/beard texture ng 2K14. Dati (v48) ang sirang texture = awtomatikong --hair-mode reshape. "
                         "DEFAULT ngayon: i-REMODEL pa rin ang hair at ayusin ang sirang bahagi ng atlas (solid na kulay ng buhok sa nawalang bahagi).")
    ap.add_argument('--use-damaged-hairtex', action='store_true',
                    help="(v48) Kung SIRA (nawala ang bahagi) ang hair/beard texture ng 2K14 (51c65d83) dahil sa sirang .iff, "
                         "awtomatikong gagamitin ang --hair-mode reshape (ang sariling hair texture + UV ng target) para hindi "
                         "mawala ang buhok. Gamitin ito para pilitin pa ring gamitin ang textured na may zero-filled na butas (remodel).")
    ap.add_argument('--detint', type=float, default=0.0, metavar='S',
                    help="(v30, EKSPERIMENTAL) 0 = off (DEFAULT). Ang diffuse ng mga default na 2K20 ay NEUTRAL/maputla sa balat at "
                         "ang tono ay galing sa material/tint ng game; ang diffuse ng 2K14 ay may TOTOONG kulay, kaya nagdodoble ang tint "
                         "(mas maitim/mas pula ang lumalabas). Ginagawang neutral ng --detint ang balat ng bagong diffuse (0..1: lakas; "
                         "1 = ganap). Buhok/balbas/kilay ay hindi ginagalaw. Subukan ang 1 at 0.5 sa game at sabihin kung alin ang tama.")
    ap.add_argument('--hair-overflow', choices=['auto', 'off'], default='auto',
                    help="(v33) auto (DEFAULT) = kapag kulang ang budget ng hair submesh at may nakikitang triangle na matatanggal, ilagay ang mga iyon "
                         "sa mga hindi ginagamit na brow/lash-card submesh ng target (parehong hair atlas) para HINDI mawala ang buhok; off = dating gawi")
    ap.add_argument('--skin-gain', type=float, default=1.0, metavar='G',
                    help="(v32) gamitin kasama ng --detint. Pinaparami ang liwanag ng balat ng MUKHA (neutral na antas) at ng BRASO/KATAWAN "
                         "(material) NANG SABAY para magkatugma pa rin. 1.0 = walang pagbabago (DEFAULT); 1.3 = mas maliwanag nang kaunti; "
                         "1.6 = mas maliwanag (light brown sa maitim na player); <1 = mas maitim.")
    ap.add_argument('--balance', type=float, default=0.0, metavar='S',
                    help="(v31) 0 = off (DEFAULT). Itugma ang kulay ng MATERIAL (braso/katawan) sa kulay ng balat ng MUKHA ng 2K14 "
                         "(sinukat sa mismong mukha). 1 = ganap na tugma, 0.5 = kalahati. Para sa kaso na mas maitim ang braso kaysa sa mukha.")
    ap.add_argument('--balance-ratio', type=float, default=1.0, metavar='R',
                    help="(v31) pinong ayos ng --balance: ang target ng braso = kulay ng mukha x R. R>1 = mas maputi ang braso, R<1 = mas maitim. Default 1.0")
    ap.add_argument('--detint-ratio', type=float, default=None, metavar='R',
                    help="(v31) kapag auto ang --detint-level: antas = liwanag ng material x R (kapag walang R, ginagamit ang formula "
                         "na nakuha sa 7 default na 2K20). Mas mataas = mas maputi ang neutral na mukha.")
    ap.add_argument('--detint-level', type=int, default=None, metavar='N',
                    help="(v30/v31) ang antas (0-255) na pupuntahan ng balat kapag --detint 1. Default: AUTO ayon sa liwanag ng material ng 2K14 "
                         "(mas mababa para sa maiitim na player). Ibigay ang numero para i-override.")
    ap.add_argument('--brow-alpha', choices=['auto', 'off'], default='auto',
                    help="(v42) auto (DEFAULT) = kung PINTA lang ang kilay sa 2K14 diffuse at walang hugis ng kilay ang alpha nito (flat 255), gumawa ng "
                         "alpha ng kilay mula sa dilim ng pinta para hindi mawala/maputol ang kilay sa 2K20; off = eksaktong kopya ng alpha (dati).")
    ap.add_argument('--brow-rgb', type=float, default=0.9, metavar='S',
                    help="(v44) lakas (0..1) ng pagdidiin ng RGB ng diffuse sa banda ng kilay papunta sa tunay na kulay ng kilay ng 2K14, gamit ang "
                         "PAREHONG coverage ng alpha ng kilay (alpha 0 = walang tint sa game, kaya dapat maitim din ang RGB doon). Default 0.9; 0 = patayin (v43 na gawi).")
    ap.add_argument('--brow-alpha-gain', type=float, default=3.2, metavar='G',
                    help="(v43) lakas ng pagpapatingkad ng alpha ng kilay sa bawat output size (default 3.2 @256; awtomatikong mas malakas sa mas maliit "
                         "na mapa). Ang manipis na kilay ng 2K14 ay naglalaho kapag BOX-downsample; itinataas nito ang kapal/dilim para umabot sa template. "
                         "Mas mataas = mas makapal/maitim na kilay; 0 = patayin (v42 na gawi).")
    ap.add_argument('--hair-merge', choices=['auto', 'off'], default='auto',
                    help="(v41) auto (DEFAULT) = kapag mas maraming submesh ang 2K14 kaysa sa target (hati-hati ang hair, hal. 14 vs 13), "
                         "pagsamahin ang lahat ng sobrang submesh sa hair slot bilang ISANG hair; off = dating gawi (huling submesh lang).")
    ap.add_argument('--hair-grow', choices=['auto', 'off', 'force'], default='auto',
                    help="(v40) auto (DEFAULT) = kapag HINDI kasya ang hair ng 2K14 sa hair slot ng target at >=3%% ng nakikitang buhok ang "
                         "mawawala sa pag-fit (hal. HD braids na 17K triangles vs 2K triangles ng default 2K20), isulat ang BUONG hair ng 2K14 "
                         "sa bago at mas malaking vertex/index buffers (dulo ng seg0/seg1, inilipat ang texture pool) sa halip na tanggalin ang "
                         "halos lahat ng triangle; off = dating gawi (compact/fit lang); force = palaging i-grow ang hair.")
    ap.add_argument('--hair-fit', choices=['auto', 'off'], default='auto',
                    help="(v27) auto (DEFAULT) = kapag mas malaki ang hair ng 2K14 kaysa sa vertex/index budget ng target, "
                         "tanggalin ang mga triangle na pinakamaliit ang epekto (nakatago/transparent) para kumasya at "
                         "MA-REMODEL pa rin (2K14 UV + alpha); off = dating gawi (babalik sa reshape kapag hindi kasya)")
    ap.add_argument('--hair-mask-alpha', choices=['bgra', 'keep'], default=None,
                    help="(v20/v21) keep (DEFAULT mula v21) = iwan ang alpha ng hairmask/lo_hairmask ng 2K20 (default "
                         "ng target); bgra = kunin ang ALPHA nito mula sa 8.8.8.8 ARGB 32bpp (unsigned) na texture "
                         "ng 2K14 (resource 51c65d83, 1024x1024), lossless - opt-in lang, kasi kadalasang ibang UV "
                         "layout ang hair ng 2K20 kaysa 2K14")
    ap.add_argument('--beard-detail', type=float, default=1.0,
                    help="(v21) lakas ng pagbabalik ng detalye ng hibla ng balbas sa diffuse (unsharp gain, sa loob "
                         "lang ng balbas ayon sa alpha ng 2K14). 0 = off (dating BOX-lang na resize, mukhang clay); "
                         "default 1.0; 0.6..2.0 ang makatwiran")
    ap.add_argument('--beard-normal', type=float, default=1.0,
                    help="(v21) lakas ng relief ng hibla na idinadagdag sa normal map sa loob ng balbas "
                         "(--normal-tex diffuse lang). 0 = off; default 1.0 (banayad, may limit ang tilt); 0.5..2.0 ang makatwiran")
    ap.add_argument('--hair-color', help="manual na kulay ng buhok R,G,B (0-255) para sa hairmask, hal. 38,28,24")
    ap.add_argument('--hair-iters', type=int, default=60, help="bilang ng iteration ng fit (default 60)")
    ap.add_argument('--hair-stiffness', type=int, default=40,
                    help="lakas ng smoothing sa simula ng fit; mas mataas = mas 'matigas' ang hugis (default 40)")
    ap.add_argument('--hair-samples', type=int, default=40000, help="bilang ng sample points sa 2K14 hair surface")
    ap.add_argument('--material-tex', choices=['extract', 'tone', 'off'], default='extract',
                    help="extract (default, v13) = kunin MISMO ang material texture ng 2K14 (resource 27a62111, "
                         "auto-hahanapin sa resource table); kung hindi parisukat ang nahanap (karaniwang atlas na "
                         "may magkatabing tiles), AUTO-CROP muna sa isang parisukat na tile (walang warp/stretch) "
                         "bago i-resize pababa sa 256/128/64 - tingnan ang --k14-material-tile; "
                         "tone = i-retone na lang ang eksistng material ng target sa bagong kulay ng balat "
                         "(walang literal na kopya mula sa 2K14); off = huwag galawin")
    ap.add_argument('--material-color', help="manual na target na kulay R,G,B (0-255) para sa material (--material-tex tone lang), hal. 190,150,120")
    ap.add_argument('--k14-material-off', type=lambda x: int(x, 0),
                    help="opsyonal: manual na offset (sa seg1) ng material resource ng 2K14; "
                         "otomatikong hinahanap (resource 27a62111) kung hindi ibinigay")
    ap.add_argument('--k14-material-tile', type=int, default=0,
                    help="kapag hindi parisukat ang nahanap na 2K14 material resource (atlas na may magkatabing "
                         "parisukat na tiles, hal. 4096x2048 = 2 tiles), kung aling tile (0-based) ang gagamitin "
                         "(default 0 = una/kaliwa). Tingnan ang linya na '(auto-resize)' sa output para malaman "
                         "kung ilan ang tiles na nahanap.")
    ap.add_argument('--Retone', nargs='?', const='AUTO', default=None,
                    help="(v19) Wala/hindi ibinigay (default) = walang retone, normal na pag-convert. "
                         "--Retone (walang value) = AUTO: kunin ang EKSAKTONG kulay ng ORIHINAL/default "
                         "na diffuse AT material ng target (2K20) bago pa ito mapalitan, at i-apply ito "
                         "(relative gain, pinapanatili ang anino/liwanag/detalye) sa bagong diffuse/"
                         "material na mula sa 2K14. --Retone 0 = kapareho ng default/walang laman. "
                         "--Retone -1..-10 = direktang PAITIMIN ang tono (hindi batay sa default), mas "
                         "malaki ang bilang = mas matindi. --Retone 1..10 = direktang PAPUTIIN, mas "
                         "malaki ang bilang = mas matindi.")
    ap.add_argument('--head', type=int, default=None, metavar='N',
                    help="(v23, gamitin kasama ng --Retone) HIWALAY na tono ng DIFFUSE (mukha/balat), -10..10: "
                         "negatibo = mas maitim, positibo = mas maputi, 0 = walang retone sa diffuse. "
                         "Kapag ibinigay, ito ang nangingibabaw sa --Retone para sa diffuse. HINDI kasama ang buhok "
                         "(buhok/braids/kilay/balbas ay nananatili sa orihinal na kulay ng 2K14).")
    ap.add_argument('--material', type=int, default=None, metavar='N',
                    help="(v23, gamitin kasama ng --Retone) HIWALAY na tono ng MATERIAL maps (material/lo_material/"
                         "lod2_material), -10..10: negatibo = mas maitim, positibo = mas maputi, 0 = walang retone "
                         "sa material. Kapag ibinigay, ito ang nangingibabaw sa --Retone para sa material. "
                         "Halimbawa: --Retone --head 5 --material -5")
    ap.add_argument('--normal-tex', choices=['diffuse', 'extract', 'off'], default='diffuse',
                    help="diffuse (BAGONG DEFAULT, v16) = i-GENERATE ang normal map mula sa 2K14 "
                         "diffuse (Sobel height-to-normal, multi-level - tingnan ang --normal-strength/"
                         "-level/-blur-sharp/-filter); "
                         "extract (dating default, v15) = kunin ang normal map ng 2K14 (resource "
                         "7ec1fc55, G=X/Alpha=Y) papunta sa normal/lo_normal/lod2_normal ng 2K20; "
                         "off = huwag galawin ang normal ng target")
    ap.add_argument('--normal-strength', type=float, default=3,
                    help="(--normal-tex diffuse lang) multiplier ng gradient bago i-normalize sa unit "
                         "vector - mas mataas = mas matarik/malalim ang bump (default 8, v17; 4..14 "
                         "ang makatwirang range)")
    ap.add_argument('--normal-level', type=int, default=3,
                    help="(--normal-tex diffuse lang) bilang ng ADDITIONAL na antas ng image pyramid "
                         "na isasama sa Sobel gradient, 0-9 (default 9; 0 = isang antas/full-res lang)")
    ap.add_argument('--normal-blur-sharp', type=float, default=0.0,
                    help="(--normal-tex diffuse lang) pre-filter sa height bago kunin ang gradient: "
                         "negatibo = box blur (radius = |value| px), positibo = unsharp-mask sharpen, "
                         "0 = walang ginagawa (default 0)")
    ap.add_argument('--normal-filter', choices=['sobel'], default='sobel',
                    help="(--normal-tex diffuse lang) filter para sa gradient; Sobel lang ang "
                         "suportado sa ngayon (default sobel)")
    ap.add_argument('--k14-normal-off', type=lambda x: int(x, 0),
                    help="opsyonal (--normal-tex extract lang): manual na offset (sa seg1) ng normal "
                         "resource ng 2K14; otomatikong hinahanap (resource 7ec1fc55) kung hindi ibinigay")
    ap.add_argument('--k14-normal-tile', type=int, default=0,
                    help="opsyonal (--normal-tex extract lang): kapag hindi parisukat ang nahanap na "
                         "2K14 normal resource, kung aling tile (0-based) ang gagamitin (default 0)")
    ap.add_argument('--blend-hops', type=int, default=6, help="seam blend sa ibabang bahagi (leeg) ng balat (0=off)")
    ap.add_argument('--neck-frac', type=float, default=0.12, help="ibabang bahagi ng balat na itinuturing na leeg")
    ap.add_argument('--follow-r0', type=float, default=0.02, help="sumusunod nang buo sa loob ng layong ito")
    ap.add_argument('--follow-r1', type=float, default=0.08, help="hindi na sumusunod lampas sa layong ito")
    ap.add_argument('--brow-thin', type=int, default=None,
                    help="pagnipis ng painted na kilay (px @2048, 0=off). DEFAULT: 12, pero 0 kapag itinago ang brow cards (v29)")
    ap.add_argument('--brow-lighten', type=float, default=None,
                    help="pagpapagaan ng kilay (0..1). DEFAULT: 0.1, pero 0 kapag itinago ang brow cards (v29)")
    ap.add_argument('--brow-cards', choices=['auto', 'hide', 'keep'], default='auto',
                    help="(v29) auto (DEFAULT) = kapag na-remodel ang hair at collapsed ang brow cards sa 2K14, itago ang brow cards "
                         "ng target at gamitin ang PINTA na kilay ng 2K14; keep = panatilihin ang brow cards (at brow-thin) tulad ng dati; "
                         "hide = itago palagi")
    ap.add_argument('--normals', choices=['auto', 'keep'], default='auto',
                    help="(v29) auto (DEFAULT) = kuwentahin ulit ang vertex normals ng mukha mula sa bagong hugis; keep = lumang normals")
    ap.add_argument('--lod2-layout', default='auto', choices=['auto', 'game', 'aligned'],
                    help="auto (default) = kopyahin ang layout ng lod2 ng orihinal na target; "
                         "game = roll 32px + kaliwang kalahati pababa 4px (karaniwan sa 2K20); "
                         "aligned = kapareho ng hi/lo (walang roll)")
    ap.add_argument('--lod2-roll', type=int, help="manual: roll sa px (64px ang lapad)")
    ap.add_argument('--lod2-dy-left', type=int, help="manual: ibaba ng kaliwang kalahati (px)")
    ap.add_argument('--lod2-dy-right', type=int, help="manual: ibaba ng kanang kalahati (px)")
    ap.add_argument('--k14-diffuse-off', type=lambda x: int(x, 0), help="manual offset ng 2K14 diffuse sa seg1")
    ap.add_argument('--src-pos', type=lambda x: int(x, 0), help="manual offset ng 2K14 position array")
    ap.add_argument('--dst-pos', type=lambda x: int(x, 0), help="manual offset ng target position array")
    ap.add_argument('--portrait', choices=['extract', 'off'], default='extract',
                    help="extract (default, v14) = muling buuin ang BENCH/MENU PORTRAIT resource (buong mip "
                         "chain, 512x256 hanggang 8x4, 2 magkatabing kopya bawat antas ng bagong mukha) - ito "
                         "ang dating akala'y 'LoHead mesh' na dahilan kung bakit bumabalik sa dating mukha ang "
                         "player kapag naka-bench/zoomed-out ang camera; off = huwag galawin (dating gawi)")
    ap.add_argument('--lomesh', choices=['extract', 'off'], default='extract',
                    help="extract (default, v14b, mula V3) = i-deform ang Lo-mesh (tunay na 3D head+hair "
                         "mesh sa loob ng portrait resource, ~1455 verts, ginagamit sa bench/menu) gamit ang "
                         "parehong displacement field ng HiHead shape transfer; off = huwag galawin")
    ap.add_argument('--portrait-off', type=lambda x: int(x, 0),
                    help="opsyonal: manual na offset (sa seg1 ng target) ng portrait resource; "
                         "otomatikong hinahanap sa resource table kung hindi ibinigay")
    ap.add_argument('--skin-proj', choices=['auto', 'uv', 'nearest', 'off'], default='auto',
                    help="(v51/v52) kapag IBA ang topology ng balat ng 2K14 kaysa sa target: auto (default) = UV-space match (v52), at kapag hindi "
                         "tugma ang UV ay nearest-point projection (v51); uv = UV lang; nearest = v51 lang; off = dating gawi (error 'Walang katumbas ang balat')")
    ap.add_argument('--skin-proj-max', type=float, default=0.035, metavar='F',
                    help="(v51) pinakamalayong distansya (fraction ng laki ng model) para i-project ang isang vertex ng balat; "
                         "ang mas malayo ay susunod na lang sa katabi (default 0.035)")
    ap.add_argument('--skin-proj-smooth', type=int, default=8, metavar='N',
                    help="(v51) bilang ng iteration ng pagpapakinis ng displacement ng balat (iba ang topology); 0 = hilaw na projection (may gusot)")
    ap.add_argument('--preview', help="PNG preview ng na-convert na diffuse")
    ap.add_argument('--upres', dest='upres', action='store_true', default=True,
                    help="(v36, DEFAULT) AUTOMATIC na gawing HIGH-RES ang output kapag may na-convert na texture: diffuse/material/normal 512, "
                         "detail 256, hairmask 512 (ang bagong top levels ay galing sa MISMONG source ng 2K14 - 2048 diffuse, 1024 hair - kaya "
                         "may totoong detalye). Kailangang 256-base na 2K20 template (--dst).")
    ap.add_argument('--no-upres', dest='upres', action='store_false',
                    help="(v36) huwag i-upres; ang output ay 256/128/64 tulad ng dati (v35 pababa)")
    ap.add_argument('--upres-dim', action='append', default=[], metavar='MAP=PX',
                    help="(v36) ibang target na resolution ng isang texture (power of 2), hal. --upres-dim hairmask=256 --upres-dim diffuse=1024. "
                         "MAP: diffuse|material|normal|detail|hairmask. Default: 512/512/512/256/512.")
    ap.add_argument('--keep-256', action='store_true',
                    help="(v36) i-save din ang bersyong HINDI upres (256-base) bilang <out>_256.iff")
    ap.add_argument('--tint', nargs='+', type=float, default=None, metavar='V',
                    help="(v46) FX tint ng DIFFUSE at MATERIAL ng output: 1 numero (R=G=B), 3 (R G B), o 4 (R G B A). DEFAULT: 0.7 0.7 0.7 0.7 "
                         "(AUTOMATIC, parehong epekto ng remove_tint.py --tint 0.7 0.7 0.7 0.7). Ang INVERSE ay awtomatikong 1/tint. "
                         "1 1 1 1 = walang tint. Ilagay ang 512 (HD_RES) BAGO ang --tint.")
    ap.add_argument('--no-tint', action='store_true',
                    help="(v46) huwag galawin ang tint ng template (dating gawi ng v45 pababa)")
    args = ap.parse_args(argv)
    if args.tint is not None:
        _terr = _tint_check(args.tint)
        if _terr:
            ap.error(_terr)
    _tint_configure(args.tint, args.no_tint)             # (v46) AUTOMATIC na tint sa lahat ng isusulat na IFF
    if _TINT_ACTIVE is not None:
        _ti = _tint_f32(_TINT_ACTIVE)
        print(f"TINT (v46): diffuse + material ng output = {_tint_fmt4(_ti)} | inverse {_tint_fmt4(_tint_f32(tuple(1.0 / x for x in _ti)))}"
              f"  (--tint R G B A para palitan, --no-tint para patayin)")
    if args.src_obj:
        if not args.out:
            raise SystemExit("--src-obj: kailangan ang --out (output .iff).")
        return obj_mode(args)
    if not args.src:
        raise SystemExit("Kailangan ang --src (2K14 .iff) o ang --src-obj (OBJ).")
    # ---- v37: simpleng command -> HD + SD na output
    #   python ConvertX19.py --src png2k14 --dst png2k20.IFF 512
    #   -> RESULTS/HD/png2k14HD.iff  (diffuse/material/normal/hairmask = 512, detail 256)
    #   -> RESULTS/SD/png2k14SD.iff  (lahat 256, kasama ang hairmask)
    _legacy = args.out is not None                      # may --out = lumang mode (isang file lang)
    _src_name = os.path.splitext(os.path.basename(args.src.rstrip('/\\')))[0]   # pangalan ng --src ang pangalan ng output
    args.src = _resolve_input(args.src, 'src')
    args.dst = _resolve_input(args.dst, 'dst')
    _targets = []                                       # [(label, path, dims|None)]
    if not _legacy:
        if args.res not in (256, 512, 1024):
            raise SystemExit(f"HD_RES: {args.res} - gamitin ang 512 o 1024 (HD), o 256 (SD lang).")
        if not args.upres or args.keep_256:
            raise SystemExit("--no-upres / --keep-256 ay para sa lumang mode (--out). Sa HD+SD mode, hindi ito kailangan.")
        _res_dir = 'RESULTS'
        if args.res != 256:
            _hd_dims = {'diffuse': args.res, 'material': args.res, 'normal': args.res,
                        'detail': _UP_NEW_DIMS['detail'], 'hairmask': args.res}
            _targets.append(('HD', os.path.join(_res_dir, 'HD', _src_name + 'HD.iff'), _hd_dims))
        _targets.append(('SD', os.path.join(_res_dir, 'SD', _src_name + 'SD.iff'), {t: 256 for t in _UP_ORDER}))
        args.out = _targets[0][1]                       # pangalan lang para sa mga derived na file (hal. --export-hair-dds)
    if args.no_shape and args.no_texture:
        raise SystemExit("Walang gagawin (--no-shape at --no-texture).")
    if args.Retone is not None and args.Retone != 'AUTO':
        try:
            args.Retone = int(args.Retone)
        except ValueError:
            raise SystemExit(f"--Retone: hindi numero ang ibinigay na value ({args.Retone!r}). "
                              "Gamitin ang -10..10, 0, o iwanang walang value para sa AUTO.")
        if not (-10 <= args.Retone <= 10):
            raise SystemExit("--Retone: ang numerong value ay dapat sa pagitan ng -10 at 10 "
                              "(o iwanang walang value para sa AUTO).")
    for _nm in ('head', 'material'):
        _v = getattr(args, _nm)
        if _v is not None and not (-10 <= _v <= 10):
            raise SystemExit(f"--{_nm}: ang value ay dapat sa pagitan ng -10 at 10 (natanggap: {_v}).")
    print("cyberface_shape_convert v52 (UV-SPACE SKIN MATCH: tamang mukha/mata kahit iba ang topology) / v51 (IBANG TOPOLOGY NG BALAT: surface projection + mesh descriptor na hindi umaasa sa locality) / v50 (AUTO-DETECT NG LAYOUT NG 2K14: ORIHINAL/walang Red MC at Red MC - parehong tama ang texture) / v46 (AUTO TINT 0.7: --tint/--no-tint) / v45 (MALAKING-HAIR 2K14: descriptor/index-locality + UNCOMPRESSED container) / v44 (BROW RGB fix: tugma na ang RGB at alpha ng kilay sa diffuse) / v43 (BROW ALPHA STRENGTH fix: hindi na naglalaho ang kilay sa downsample) / v42 (BROW ALPHA fix) / v41 (hair MERGE + malaking triangle-list hair) / v40 (HAIR GROW: buong braids ng 2K14, lumalaki ang hair slot) / v38 (2K14 COMPAT: tolerant zlib + mesh-base detect + kalbo detect) / v36 (AUTO UPRES 512: diffuse/material/normal/hairmask 512, detail 256 - totoong detalye mula sa 2K14 source) / v34 (UNIQUE-COVERAGE hair fit: halos walang nawawalang nakikitang buhok) / v33 (HAIR OVERFLOW: walang nawawalang buhok kahit kulang ang budget) / v32 (--skin-gain: palitan ang liwanag ng balat ng mukha AT braso nang sabay) / v31 (--balance: itugma ang braso/material sa mukha; auto na --detint-level; tamang sukat ng kulay ng mukha) / v30 (--detint: neutral na diffuse, para sa tint ng game) / v29 (KILAY + BIBIG: --brow-cards, --normals) / v28 (STREAM-ALIGN FIX + mismong hair texture ng 2K14) / v27 (HAIR BUDGET FIT: kasya sa target kahit malaki ang hair ng 2K14) / v26 (facial-hair compact + .dds) / v25+lomesh  (LO-MESH FIX v25 + HAIR REMODEL v24 + --Retone --head/--material hiwalay, walang buhok v23 + format-aware 2K14 texture v22 + realistic na balbas v21 + hair alpha 8.8.8.8 ARGB v20 + --Retone v19 + "
          "normal-from-diffuse v17 + lo-mesh 3D deform mula V3/v14e)")

    src_raw = open(args.src, 'rb').read()
    dst_raw = open(args.dst, 'rb').read()
    s_hdr, s_chunks, _ = read_container(src_raw, salvage=True)      # (v48) subukang isalba kung sira ang compressed data ng 2K14
    d_hdr, d_chunks, _ = read_container(dst_raw)
    _K14_DAMAGED[:] = list(s_chunks[1].get('damaged') or []) if len(s_chunks) > 1 else []
    _K14_DAMAGED_TEX.clear()
    _K14_DAMAGE_FILTER[0] = not args.use_damaged_hairtex
    _K14_REPAIR_HAIR[0] = (not args.no_repair_hairtex) and (not args.use_damaged_hairtex)      # (v49)
    _K14_REPAIRED_TEX.clear()
    if _K14_DAMAGED:
        _sk_dmg = []
        list_k14_textures(src_raw, s_hdr, s_chunks[0]['data'], len(s_chunks[1]['data']), skipped=_sk_dmg, seg1=s_chunks[1]['data'])
        _bad_tex = [x for x in _sk_dmg if ': SIRA' in x]
        _lo_d, _hi_d = min(a for a, _, _k in _K14_DAMAGED), max(b for _, b, _k in _K14_DAMAGED)
        print(f"  *** SIRANG SOURCE (v48): ang seg1 ng 2K14 ay may nawala/apektadong bahagi sa offset {_lo_d:#x}-{_hi_d:#x}. "
              + ("Mga texture na sira: " + "; ".join(_bad_tex) if _bad_tex else "Walang texture na tumatama dito."))
        if K14_HAIRTEX_NAME in _K14_REPAIRED_TEX:
            print("  *** (v49) SIRA ang hair/beard texture ng 2K14 (51c65d83) PERO HINDI na magre-reshape: REMODEL pa rin ang hair mesh at "
                  "AAYUSIN ang sirang bahagi ng atlas (tingnan ang 'AYOS' sa ibaba). --no-repair-hairtex = dating gawi (reshape).")
        if K14_HAIRTEX_NAME in _K14_DAMAGED_TEX and args.hair_mode == 'remodel':
            args.hair_mode = 'reshape'
            print("  *** SIRA ang hair/beard texture ng 2K14 (51c65d83): hindi puwedeng gamitin ang UV/atlas nito (butas na transparent sa "
                  "gitna ng buhok at balbas) - ginamit ang --hair-mode reshape (ang hair texture + UV ng target ang gagamitin; ang hugis at "
                  "kulay ng buhok ay mula sa 2K14). --use-damaged-hairtex para pilitin ang remodel.")
    if len(d_chunks) != 2 or len(s_chunks) != 2:
        print(f"BABALA: {len(s_chunks)} / {len(d_chunks)} chunks (inaasahan: 2). Gagamitin ang unang dalawa.")
    s0, s1 = s_chunks[0]['data'], s_chunks[1]['data']
    d0, d1 = d_chunks[0]['data'], d_chunks[1]['data']
    # (v38) ang mesh logic ng 2K14 ay umaasa na ang index buffer ay nasa simula ng seg1 - hindi ito totoo sa lahat ng
    # 2K14 file (iba ang order ng resource). s1m = seg1 simula sa tunay na index buffer; ang texture code ay patuloy
    # na gumagamit ng buong s1 (absolute offset mula sa resource table).
    s_mesh_base = 0 if args.no_shape else find_k14_mesh_base(src_raw, s_hdr, s0, s1)
    s1m = s1 if s_mesh_base == 0 else bytearray(s1[s_mesh_base:])
    s0m = s0
    if not args.no_shape:        # (v39) MikelBrown-type: triangle-list hair + inilipat na vertex data -> normalized na view
        try:
            _nm = normalize_k14_mesh(src_raw, s_hdr, s0, s1, mesh_base=s_mesh_base)
        except (Exception, SystemExit) as e:
            print(f"  BABALA (v39): hindi na-normalize ang 2K14 mesh ({type(e).__name__}: {e}) - dating gawi ang gagamitin.")
            _nm = None
        if _nm is not None:
            s0m, s1m = _nm[0], _nm[1]
    if (not args.no_shape) and getattr(args, 'hair_merge', 'auto') == 'auto' and args.src_hair_sub is None:
        try:                     # (v41) higit na submesh ang 2K14 kaysa sa target = hati-hati ang hair -> pagsamahin
            _mg = merge_k14_trailing_hair(s0m, s1m, len(find_hi_chain(d0)))
        except (Exception, SystemExit) as e:
            print(f"  BABALA (v41): hindi napagsama ang hair submesh ng 2K14 ({type(e).__name__}: {e}) - dating gawi ang gagamitin.")
            _mg = None
        if _mg is not None:
            s0m, s1m = _mg[0], _mg[1]
    args._s1_mesh = s1m          # (v38) para sa texture code na kailangan din ng mesh (face_skin_robust)
    try:                         # (v49) para sa UV footprint ng hair kapag aayusin ang sirang hair texture
        _sk_rep = _parse_idx_list(args.src_hair_sub)[0] if args.src_hair_sub is not None else len(find_hi_chain(s0m)) - 1
        _K14_REPAIR_CTX.clear()
        _K14_REPAIR_CTX.update({'s0m': s0m, 's1m': s1m, 'sk': _sk_rep})
    except (Exception, SystemExit):
        _K14_REPAIR_CTX.clear()
    args._s0_mesh = s0m

    def _k14_alpha_fn():
        try:
            rgba_, _inf = locate_k14_hair_bgra(src_raw, s_hdr, s0, s1)
            return None if rgba_ is None else rgba_[..., 3]
        except (Exception, SystemExit):      # (v38)
            return None
    args._k14_alpha_fn = _k14_alpha_fn
    args._lo_ic = lo_hair_idx_capacity(d0, d1, dst_raw, d_hdr)

    info = None
    if not args.no_shape:
        info = transfer_shape(s0m, s1m, d0, d1, args)
        d_chunks[0]['modified'] = True
        if info.get('seg1_modified'):
            d_chunks[1]['modified'] = True
    if info is not None and args.hair_mode == 'remodel' and args.hair != 'off' and not info.get('remodel') and not info.get('hair_collapsed'):
        print("  *** BABALA: HINDI na-REMODEL ang hair (reshape lang ang nangyari) - kaya HINDI gagamit ng bagong hair UV/alpha. "
              "Tingnan ang 'hair REMODEL' na linya sa itaas para sa dahilan.")
    if args.hair_tex is None:
        args.hair_tex = 'dds' if args.hair_dds else ('src' if (info is not None and info.get('remodel')) else 'tone')
        if args.hair_tex == 'src':
            print("hair-tex: src (auto) - ang MISMONG hair texture ng 2K14 (RGB + ALPHA) ang isusulat sa hairmask/lo_hairmask")
    if args.hair_dds and args.hair_tex in ('tone', 'off'):
        print("  BABALA: may --hair-dds pero --hair-tex ay '%s' - RGB ng .dds ay hindi gagamitin (alpha lang)." % args.hair_tex)
    _hid = bool(info is not None and info.get('brow_hidden'))
    if args.brow_thin is None:
        args.brow_thin = 0 if _hid else 12
    if args.brow_lighten is None:
        args.brow_lighten = 0.0 if _hid else 0.1
    if args.hair_mask_alpha is None:      # v24: 2K14 UV na ang hair kapag na-remodel -> 2K14 din ang hairmask alpha
        args.hair_mask_alpha = 'bgra' if (info is not None and info.get('remodel')) else 'keep'
        print(f"hair-mask-alpha: {args.hair_mask_alpha} (auto)")
    if (args.hair_dds or args.hair_tex == 'src') and info is not None and not info.get('remodel'):
        print("  BABALA: hindi na-remodel ang hair mesh (reshape lang) pero 2K14/.dds na UV layout ang gagamiting texture - "
              "maaaring hindi tumugma ang hibla sa mesh ng target. Tingnan ang 'hair REMODEL' na linya sa itaas.")
    args._remodeled = bool(info is not None and info.get('remodel'))
    _lo_mask_bak = None
    if info is not None and info.get('remodel') and not args.no_texture:
        try:
            _m0 = locate_maps(bytes(d1))[0]
            if 'lo_hairmask' in _m0:
                _o0, _w0, _h0, _f0 = _m0['lo_hairmask']
                _lo_mask_bak = (_o0, bytes(d1[_o0:_o0 + _w0 * _h0 * 4]))
        except Exception:
            _lo_mask_bak = None
    maps = None
    if not args.no_texture:
        print("texture:")
        done, maps = convert_texture(src_raw, s_hdr, s0, s1, d1, args, dst_raw=dst_raw, d_hdr=d_hdr)
        if not done:
            raise SystemExit("Walang na-convert na texture.")
        d_chunks[1]['modified'] = True

    lo_ok = True
    lo_hair_done = False
    if (info is not None and maps is not None and '_portrait_mip_end' in maps
            and args.lomesh == 'extract'):
        loc = locate_lomesh(d1, maps['_portrait_mip_end'])
        if loc is not None:
            rec_start, lo_n, lo_tris = loc
            hi_old = info['old']
            hi_new = info['lo_pos'] if info.get('lo_pos') is not None else read_pos(d0, info['d_pos'], info['d_n'])
            hair_idx = None
            try:
                d_recs_final = find_hi_chain(d0)
                hk_list = _parse_idx_list(args.hair_sub) if args.hair_sub is not None else [len(d_recs_final) - 1]
                d_st_final = [sub_struct(d1, r) for r in d_recs_final]
                hair_idx = np.unique(np.concatenate(
                    [d_st_final[k]['ids'] for k in hk_list if 0 <= k < len(d_st_final)])).astype(int)
            except Exception as e:
                print(f"  (hindi nakuha ang hair submesh index ng HiHead para sa lo-mesh hair-bias: {e})")
            lo_res = None
            try:
                lo_res = lomesh_v25(d0, d1, info, maps, rec_start, lo_n, hair_idx)
            except Exception as e:
                print(f"  BABALA lo-mesh v25: {type(e).__name__}: {e} -> lumang paraan ang gagamitin.")
            maps['_lomesh_range'] = (rec_start, rec_start + 36 * lo_n)
            lo_hair_done = bool(lo_res is not None and lo_res.get('hair_done'))
            if lo_res is not None:
                lo_ok = bool(lo_res['ok'])
                info['seg0_ranges'] = list(info.get('seg0_ranges', [])) + lo_res['seg0_ranges']
                info['seg1_ranges'] = list(info.get('seg1_ranges', [])) + lo_res['seg1_ranges']
                d_chunks[0]['modified'] = True
                d_chunks[1]['modified'] = True
                print(f"  lo-mesh (bench/malayuang 3D head+hair, v25): {lo_n} vertices @ seg1+{rec_start:#x}")
            else:
                _, _, avg_disp = transfer_lomesh_shape(d1, rec_start, lo_n, hi_old, hi_new,
                                                        lo_tris=lo_tris, hair_idx=hair_idx)
                print(f"  lo-mesh (bench 3D head+hair, v14b, mula V3): {lo_n} vertices @ seg1+{rec_start:#x}, "
                      f"na-deform gamit ang HiHead displacement field (avg {avg_disp:.1f} SNORM units)")
        else:
            print("  BABALA: hindi nahanap ang lo-mesh (bench 3D head+hair) - hindi ito na-update.")

    if _lo_mask_bak is not None and not lo_hair_done:
        d1[_lo_mask_bak[0]:_lo_mask_bak[0] + len(_lo_mask_bak[1])] = _lo_mask_bak[1]
        print("  BABALA: hindi na-remodel ang lo-mesh hair -> ibinalik ang ORIGINAL na lo_hairmask (para hindi masira ang "
              "bench/malayuang view: lumang UV ang lo hair kaya lumang alpha rin dapat).")
    out = rebuild_container(dst_raw, d_hdr, d_chunks)
    if _legacy:
        _write_out(args.out, out)
        print(f"Nasulat: {args.out} ({len(out)} bytes)")

    # ---- self-verification
    _, v_chunks, v_end = read_container(out)
    o_chunks = read_container(dst_raw)[1]
    ok_hdr = struct.unpack('>I', out[8:12])[0] == v_end
    a = np.frombuffer(bytes(o_chunks[0]['data']), np.uint8)
    b = np.frombuffer(bytes(v_chunks[0]['data']), np.uint8)
    diff = np.flatnonzero(a != b)
    if info is None:
        only_pos = len(diff) == 0
    else:
        allowed0 = np.zeros(len(a), bool)
        allowed0[info['d_pos']:info['d_pos'] + info['d_n'] * 8] = True
        for lo_, hi2 in info.get('seg0_ranges', []):
            allowed0[lo_:hi2] = True
        only_pos = bool(len(diff) == 0 or allowed0[diff].all())
    a1 = np.frombuffer(bytes(o_chunks[1]['data']), np.uint8)
    b1 = np.frombuffer(bytes(v_chunks[1]['data']), np.uint8)
    diff1 = np.flatnonzero(a1 != b1)
    allowed = np.zeros(len(a1), bool)
    if info is not None:
        for lo_, hi2 in info.get('seg1_ranges', []):
            allowed[lo_:hi2] = True
    if maps is None:
        tex_ok = bool(len(diff1) == 0 or allowed[diff1].all())
    else:
        _BPP = {'rgba8raw': 4, 'rg88raw': 2}
        for n in ('diffuse', 'lo_diffuse', 'lod2_diffuse', 'hairmask', 'lo_hairmask',
                  'material', 'lo_material', 'lod2_material',
                  'normal', 'lo_normal', 'lod2_normal'):
            if n in maps:
                o, w, h, fm = maps[n]
                allowed[o:o + w * h * _BPP.get(fm, 1)] = True
        if '_portrait_range' in maps:
            po, pe = maps['_portrait_range']
            allowed[po:pe] = True
        if '_lomesh_range' in maps:
            lo_s, lo_e = maps['_lomesh_range']
            allowed[lo_s:lo_e] = True
        tex_ok = bool(len(diff1) == 0 or allowed[diff1].all())
    print("VERIFY:")
    print(f"  container parse OK, end-field tama: {ok_hdr}")
    print(f"  seg0: nagbago ang {len(diff)} bytes, lahat sa loob ng position array: {only_pos}")
    print(f"  seg1: nagbago ang {len(diff1)} bytes, lahat sa loob ng diffuse maps: {tex_ok}")
    if info is not None:
        newP = read_pos(v_chunks[0]['data'], info['d_pos'], info['d_n'])
        pd_, ps_ = info['pd'], info['ps']
        tgt = info['pd_tgt'] if info.get('pd_tgt') is not None else info['PS'][ps_, :3] + info['t']     # (v51)
        print(f"  layo sa eksaktong 2K14 shape (mga tugmang vertex): "
              f"{np.linalg.norm(info['old'][pd_, :3] - tgt, axis=1).mean() / SNORM:.4f} -> "
              f"{np.linalg.norm(newP[pd_, :3] - tgt, axis=1).mean() / SNORM:.4f}")
    rm_ok = True
    if info is not None and info.get('remodel'):
        for r in info['remodel'] + list(info.get('brow_remodel') or []):
            rm_ok = verify_hair_remodel(v_chunks[0]['data'], v_chunks[1]['data'], s1m, info['PS'], info, r) and rm_ok
    if not (ok_hdr and only_pos and tex_ok and rm_ok and lo_ok):
        raise SystemExit("VERIFY FAILED - huwag gamitin ang output.")

    # ---- v40: HAIR GROW (pagkatapos pumasa ang VERIFY; bago ang upres, kaya sabay na lilipat ang texture pool)
    if info is not None and info.get('hair_grow') is not None:
        print("hair GROW:")
        try:
            out = hair_grow_apply(out, info['hair_grow'], log=print)
            if _legacy:
                _write_out(args.out, out)
                print(f"Nasulat (may hair GROW): {args.out} ({len(out)} bytes)")
        except (Exception, SystemExit) as e:
            print(f"  BABALA hair GROW: {type(e).__name__}: {e}\n  -> HINDI na-grow; ang compact/fit na hair ang gagamitin (gaya ng --hair-grow off).")

    # ---- v36/v37: AUTOMATIC UPRES (pagkatapos pumasa ang VERIFY ng 256-base na output)
    # HD+SD mode: isang convert lang, tapos dalawang beses ang upres (HD = args.res, SD = lahat 256).
    _can_up = bool(args.upres and maps is not None and not args.no_texture)
    if _legacy and _can_up:
        _targets = [('OUT', args.out, dict(_UP_NEW_DIMS))]
    def _apply_dim_overrides(dims):
        dims = dict(dims)
        for _r in args.upres_dim:
            _k, _, _v = _r.partition('=')
            if _k not in dims or not _v.isdigit() or int(_v) & (int(_v) - 1):
                raise SystemExit(f"--upres-dim {_r}: pangalan ay isa sa {list(dims)}; ang px ay power of 2.")
            dims[_k] = int(_v)
        return dims
    if _targets and not _can_up and not _legacy:
        print("  BABALA: walang na-convert na texture (--no-texture) kaya hindi magagawang HD/SD - "
              "ang 256-base na output ang isusulat sa dalawa.")
        for _lb, _pth, _dm in _targets:
            _write_out(_pth, out)
            print(f"Nasulat ({_lb}): {_pth} ({len(out)} bytes)")
    elif _can_up:
        for _lb, _pth, _dm in _targets:
            new_dims = _apply_dim_overrides(_dm) if _lb in ('HD', 'OUT') else dict(_dm)
            print(f"UPRES [{_lb}]: {dict((k, v) for k, v in new_dims.items())}")
            try:
                if _legacy and args.keep_256:
                    p256 = os.path.splitext(_pth)[0] + '_256.iff'
                    _write_out(p256, out)
                    print(f"  (--keep-256) nasulat ang bersyong 256-base: {p256}")
                print("  hd texture pass (pareho ng opsyon, mas malaking mapa mula sa source):")
                pieces = {}
                args._hd_alpha = None
                try:
                    pieces = hd_texture_pass(src_raw, s_hdr, s0, s1, d1, maps, args, new_dims, log=print)
                except Exception as e:
                    print(f"  BABALA hd pass: {type(e).__name__}: {e} -> upsample na lang mula sa 256 ang gagamitin.")
                print("  layout + header:")
                hd_out = upres_apply(out, new_dims, external=pieces, log=print, refresh_tails=True)
                print("  verify ng upres na file:")
                if not upres_check(hd_out, log=print):
                    raise RuntimeError("hindi pumasa ang verify ng upres na file")
                _write_out(_pth, hd_out)
                print(f"Nasulat ({_lb}): {_pth} ({len(hd_out)} bytes)  [{'/'.join(str(new_dims[t]) for t in _UP_ORDER)}]")
            except Exception as e:
                _write_out(_pth, out)
                print(f"  BABALA UPRES [{_lb}]: {type(e).__name__}: {e}\n  -> HINDI na-upres; ang output ({_pth}) ay 256-base (gaya ng --no-upres). "
                      "Ang bahaging ito ay hindi nakaapekto sa convert.")


if __name__ == '__main__':
    main()
