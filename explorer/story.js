'use strict';
/* Story: readings (for the romaji) and English summaries. The Japanese texts come from the chosen ROM. */
(function (root) {
  const Y = {}; `一度 ichido|一応 ichiou|一戦役 ichi-sen'eki|一撃 ichigeki|一時的 ichijiteki|一時 ichiji|一歩 ippo|一瞬 isshun|一語 ichigo|一路 ichiro|一進一退 isshin-ittai|一部隊 ichi-butai|上が aga|上げ age|上陸 jouriku|下令 kagerei|下さ kudasa|下 shita|不信任動議 fushinnin dougi|不利 furi|不可侵条約 fukashin jouyaku|不可欠 fukaketsu|不可能 fukanou|不足 busoku|与え atae|両翼 ryouyoku|中央軍集団 chuuou-gunshuudan|中東 chuutou|中止 chuushi|中流 chuuryuu|中 naka|主体 shutai|主作戦 shu-sakusen|主力 shuryoku|主導権 shudouken|主攻勢 shu-kousei|主要 shuyou|乗車 jousha|乗る noru|予備 yobi|予定 yotei|予想 yosou|事態 jitai|事情 jijou|事 koto|二正面 ni-shoumen|二分 nibun|二度と nidoto|亡命 boumei|人類 jinrui|人間 ningen|人 nin|今こそ ima koso|今後 kongo|仏国境 futsu-kokkyou|仏政府 futsu-seifu|仏領 futsuryou|仏 futsu|他 hoka|代表団 daihyoudan|以上 ijou|以前 izen|以後 igo|以来 irai|任務 ninmu|伊第 I-dai|伊軍 I-gun|伊 I|休戦条約 kyuusen jouyaku|休戦 kyuusen|休む yasumu|休養 kyuuyou|会合 kaigou|会敵 kaiteki|会談 kaidan|位置 ichi|住民 juumin|体制 taisei|何重 nanjuu|何ひとつ nani hitotsu|何の nan no|何と nan to|作戦 sakusen|作る tsukuru|作り tsukuri|使用 shiyou|侵入 shinnyuu|侵攻 shinkou|保持 hoji|保護国 hogokoku|促す unagasu|倒す taosu|停止 teishi|側面的 sokumenteki|側 gawa|備え sonae|優勢 yuusei|元帥 gensui|先 saki|入った haitta|入れ ire|入城 nyuujou|全く mattaku|全て subete|全兵力 zen-heiryoku|全力 zenryoku|全土 zendo|全戦争 zen-sensou|全戦線 zen-sensen|全戦闘部隊 zen-sentou-butai|全滅 zenmetsu|全軍 zengun|全部隊 zen-butai|全隊 zentai|共に tomo ni|兵員 hei'in|兵力 heiryoku|兵隊 heitai|内 uchi|再び futatabi|再占領 sai-senryou|再度 saido|再攻勢 sai-kousei|再編成 sai-hensei|再開 saikai|再集結 sai-shuuketsu|冬期 touki|冬 fuyu|凍死 toushi|処刑 shokei|処理 shori|出撃 shutsugeki|出会い deai|出航 shukkou|出さ dasa|出し dashi|出た deta|分かれ wakare|分割 bunkatsu|分散 bunsan|列車上 ressha-jou|列車 ressha|初めと hajime to|初めは hajime wa|初戦 shosen|初の hatsu no|判断 handan|到着 touchaku|到達 toutatsu|到来 tourai|制し seishi|制圧 seiatsu|制海権 seikaiken|制空権 seikuuken|制限 seigen|前年 zennen|前線 zensen|前進 zenshin|前面 zenmen|前 mae|力 chikara|加え kuwae|助け tasuke|努め tsutome|動き ugoki|勝利 shouri|勝敗 shouhai|勢力 seiryoku|包囲 houi|化す kasu|化し kashi|化 ka|北仏 hokufutsu|北上 hokujou|北方軍集団 hoppou-gunshuudan|北方 hoppou|北部 hokubu|北 kita|半島 hantou|協力 kyouryoku|南仏 nanfutsu|南下 nanka|南北 nanboku|南方軍集団 nanpou-gunshuudan|南方 nanpou|南進 nanshin|南部 nanbu|南 minami|単なる tannaru|単独 tandoku|占領地 senryouchi|占領 senryou|危機 kiki|危険性 kikensei|危険無し kiken nashi|危険 kiken|危難 kinan|参戦 sansen|及び oyobi|及ん oyon|反同盟派 han-doumei-ha|反抗 hankou|反撃 hangeki|反攻 hankou|反英派 han'ei-ha|収め osame|取り tori|受け uke|可能性 kanousei|可能 kanou|司令部 shireibu|各地 kakuchi|合わ awa|同じ onaji|同国 doukoku|同地 douchi|同島 doutou|同時 douji|同盟国 doumeikoku|同盟軍 doumeigun|同盟 doumei|同軍 dougun|向か muka|向け muke|周囲 shuui|周辺 shuuhen|味わ ajiwa|命じ meiji|命令 meirei|喪失 soushitsu|回し mawashi|国境沿い kokkyou-zoi|国境 kokkyou|国家 kokka|国歌 kokka|国民総動員令 kokumin sou-douin-rei|国民 kokumin|国王 kokuou|国防軍 kokubougun|国 kuni|圧倒的 attouteki|圧力 atsuryoku|地上 chijou|地中海域 chichuukai-iki|地中海 chichuukai|地区 chiku|地域 chiiki|地形 chikei|地方 chihou|地歩 chiho|地獄 jigoku|地 chi|基づ motozu|場合 baai|場 ba|増える fueru|増すば masu ba|増大 zoudai|増援 zouen|増派 zouha|壊滅 kaimetsu|変化 henka|変更 henkou|多く ooku|多大 tadai|多数 tasuu|多方面 ta-houmen|大佐 taisa|大勝利 dai-shouri|大周り oomawari|大地 daichi|大戦果 dai-senka|大戦 taisen|大損害 dai-songai|大規模 daikibo|大陸 tairiku|大き ooki|天候 tenkou|失う ushinau|失する shissuru|失った ushinatta|失敗 shippai|奇襲 kishuu|奪取 dasshu|奪回 dakkai|始ま hajima|始め hajime|嵐 arashi|守りきれ mamorikire|守り mamori|守る mamoru|守備 shubi|守備隊 shubitai|安全 anzen|安定 antei|完全 kanzen|実力 jitsuryoku|実行 jikkou|宣戦布告 sensen fukoku|宣戦 sensen|宣言 sengen|寄与 kiyo|対日 tai-Nichi|対ソ tai-So|対抗 taikou|対戦車砲 taisenshahou|対 tai|将兵 shouhei|将来 shourai|将軍 shougun|小数 shousuu|少し sukoshi|展開 tenkai|山中 sanchuu|山脈 sanmyaku|島 shima|崩し kuzushi|崩壊 houkai|川沿い kawa-zoi|川 kawa|工業 kougyou|左翼 sayoku|巨大 kyodai|差 sa|市民 shimin|市街戦 shigaisen|市街 shigai|布告 fukoku|希望 kibou|師団 shidan|平原 heigen|平和的 heiwateki|年 nen|広い hiroi|広が hiroga|広大 koudai|度 do|延期 enki|建設 kensetsu|引続き hikitsuzuki|引き hiki|弱体化 jakutaika|弱小 jakushou|強いら shiira|強力 kyouryoku|強化 kyouka|強大 kyoudai|強襲 kyoushuu|当分 toubun|当初 tousho|当面 toumen|形勢 keisei|形 katachi|影響下 eikyouka|影響力 eikyouryoku|影響 eikyou|役目 yakume|彼ら karera|待ち machi|待って matte|後方 kouhou|後続 kouzoku|後退路 koutairo|後退 koutai|後 nochi|従い shitagai|従って shitagatte|得た eta|得つつ etsutsu|得ない enai|得なく enaku|必要 hitsuyou|忍ぶ shinobu|快進撃 kaishingeki|急い isoi|急襲 kyuushuu|恐れ osore|恩恵 onkei|悪く waruku|悪い warui|情勢 jousei|情報 jouhou|意味 imi|成功 seikou|成立 seiritsu|戦い tatakai|戦う tatakau|戦って tatakatte|戦争 sensou|戦力 senryoku|戦場 senjou|戦意 sen'i|戦況 senkyou|戦略的 senryakuteki|戦略 senryaku|戦線 sensen|戦車 sensha|戦術 senjutsu|戦闘 sentou|戻さ modosa|戻し modoshi|戻り modori|手をふさ te o fusa|手段 shudan|払って haratte|投入 tounyuu|抗戦 kousen|抜く nuku|抜け nuke|抵抗 teikou|押し oshi|拠点 kyoten|持た mota|持つ motsu|挟撃 kyougeki|捕捉 hosoku|掃 sou|提供 teikyou|握った nigitta|握る nigiru|援助 enjo|援軍 engun|損失 sonshitsu|損害 songai|撃滅 gekimetsu|撃破 gekiha|撃退 gekitai|撤収 tesshuu|撤退 tettai|支援 shien|支配下 shihaika|攻勢 kousei|攻撃 kougeki|攻略 kouryaku|放棄 houki|放送 housou|政府 seifu|政権 seiken|政治的 seijiteki|救出 kyuushutsu|敗北 haiboku|敗戦 haisen|敗走 haisou|敗退 haitai|数部隊 suu-butai|敵上陸 teki-jouriku|敵 teki|新しい atarashii|新たな arata na|新たに arata ni|新国家 shin-kokka|新政権 shin-seiken|新首相 shin-shushou|新鋭 shin'ei|方面 houmen|方向 houkou|族 zoku|日本大本営 Nihon daihon'ei|日本 Nihon|日間 nichikan|日 nichi|旧式 kyuushiki|早々 sousou|早い hayai|早く hayaku|早晩 souban|早期 souki|時間 jikan|時期 jiki|時点 jiten|時 toki|更に sara ni|最も motto mo|最初 saisho|最後 saigo|最終 saishuu|最重要 saijuuyou|最強 saikyou|最高司令部 saikou-shireibu|月 gatsu|有力 yuuryoku|期待 kitai|期 ki|末 sue|本体 hontai|本作戦 hon-sakusen|本国 hongoku|本土死守防衛 hondo shishu bouei|本土 hondo|本年度 hon-nendo|本日 honjitsu|条件 jouken|来援 raien|東西 touzai|東進 toushin|東部 toubu|東 higashi|果たし hatashi|果て hate|森 mori|極め kiwame|権力 kenryoku|橋 hashi|機会 kikai|機動戦 kidousen|機動部隊 kidou-butai|機甲部隊 kikou-butai|次々 tsugitsugi|次上陸 ji-jouriku|次攻勢 ji-kousei|次攻撃 ji-kougeki|次の tsugi no|止ま toma|止め tome|歩 ho|死守 shishu|残る nokoru|残存 zanzon|毎日 mainichi|求め motome|汗 ase|決して kesshite|決した kesshita|決定的 ketteiteki|決定 kettei|決意 ketsui|決戦 kessen|決死 kesshi|決行日 kekkoubi|河畔 kahan|油田 yuden|沿岸 engan|泥 dei|活躍 katsuyaku|派遣軍 hakengun|流れ nagare|流域 ryuuiki|海岸道路 kaigan douro|海岸線 kaigansen|海岸 kaigan|海峡 kaikyou|海戦 kaisen|海路 kairo|海軍 kaigun|海 umi|涙 namida|渡り watari|渡河点 tokaten|渡河 toka|温存 onzon|湾岸 wangan|湖畔 kohan|準備 junbi|演説 enzetsu|潰さ tsubusa|激し hageshi|激戦 gekisen|炭田 tanden|無かっ nakatta_|無い nai|無くし nakushi|無くな nakuna|無事 buji|無期 muki|無条件 mujouken|無理 muri|爆撃 bakugeki|特に toku ni|牽制 kensei|犠牲 gisei|状態 joutai|状況 joukyou|独伊日 Doku-I-Nichi|独伊 Doku-I|独ソ Doku-So|独軍 Doku-gun|独立 dokuritsu|独 Doku|猛烈 mouretsu|猛 mou|率い hikii|現れ araware|現在 genzai|理由 riyuu|生命線 seimeisen|産油 san'yu|産業 sangyou|発令 hatsurei|発生 hassei|発表 happyou|盆地 bonchi|目指 mezasu_|目標 mokuhyou|目的 mokuteki|目立 medatsu_|直し naoshi|直す naosu|直ちに tadachi ni|直接 chokusetsu|直後 chokugo|石油 sekiyu|砲火 houka|砲爆撃 houbakugeki|破り yaburi|破る yaburu|破れ yabure|破壊 hakai|破砕 hasai|確か tashika|確保 kakuho|確立 kakuritsu|確約 kakuyaku|確認 kakunin|私 watashi|秋 aki|移し utsushi|移った utsutta|移り utsuri|移る utsuru|移動 idou|空から sora kara|空挺 kuutei|空港 kuukou|空爆 kuubaku|空軍力 kuugunryoku|空軍 kuugun|突き tsuki|突入 totsunyuu|突出部 tosshutsubu|突出 tosshutsu|突撃 totsugeki|突然 totsuzen|突破 toppa|突進 tosshin|立ち tachi|立て tate|第一次 dai-ichiji|第一 dai-ichi|第 dai|築い kizui|築き kizuki|米英 Bei-Ei|米軍 Bei-gun|米 Bei|粉砕 funsai|精神的 seishinteki|精鋭 seiei|納得 nattoku|終えた oeta|終った owatta|終って owatte|終り owari|終わり owari|終了 shuuryou|結局 kekkyoku|結果 kekka|終結 shuuketsu|組織的 soshikiteki|組織 soshiki|絶対 zettai|続い tsuzui|続く tsuzuku|続け tsuzuke|続出 zokushutsu|続行 zokkou|総力 souryoku|総崩れ soukuzure|総統暗殺 soutou ansatsu|総統訓令 soutou kunrei|総統 soutou|線 sen|縮小 shukushou|繰り kuri|考え kangae|者 mono|脅威 kyoui|脱出 dasshutsu|脱落 datsuraku|自ら mizukara|自力 jiriki|至る itaru|至急 shikyuu|航空 koukuu|航路 kouro|艦砲 kanpou|艦隊 kantai|苦しい kurushii|苦役 kueki|苦戦 kusen|英仏両 Ei-Futsu ryou|英仏軍 Ei-Futsu-gun|英仏 Ei-Futsu|英国 Eikoku|英本土 Ei-hondo|英連邦 Ei-renpou|英遠征軍 Ei-enseigun|英軍 Ei-gun|英ソ Ei-So|英 Ei|落ち ochi|落とす otosu|血 chi|行方 yukue|行動 koudou|行う okonau|行く iku|行った okonatta|行わ okonawa|街 machi|被害 higai|装備 soubi|装甲集団 soukou-shuudan|装甲軍 soukougun|装甲部隊 soukou-butai|補給 hokyuu|襲来 shuurai|西方 seihou|西部 seibu|西 nishi|要塞 yousai|要求 youkyuu|解任 kainin|解体 kaitai|解放軍 kaihougun|解放 kaihou|解決 kaiketsu|言える ieru|計画 keikaku|訓令 kunrei|訓練 kunren|許さ yurusa|許す yurusu|許可 kyoka|誕生 tanjou|調印 chouin|諸君 shokun|諸国 shokoku|講和 kouwa|護送 gosou|船団 sendan|貴下 kika|越え koe|路 ro|軍事力 gunjiryoku|軍事的 gunjiteki|軍団 gundan|軍集団 gunshuudan|軍 gun|転じ tenji|転出 tenshutsu|転属 tenzoku|転戦 tensen|転進 tenshin|迅速 jinsoku|迎え mukae|迎撃 geigeki|近い chikai|返し kaeshi|迫って sematte|迫る semaru|追いつめ oitsume|追って otte|追撃 tsuigeki|退けら shirizokera|退ける shirizokeru|退陣 taijin|送り okuri|逃れ nogare|逆上陸 gyaku-jouriku|逆に gyaku ni|通過 tsuuka|通り doori|速度 sokudo|速 soku|連合国 rengoukoku|連合軍 rengougun|連日 renjitsu|連絡線 renrakusen|連軍 ren-gun|連 ren|逮捕 taiho|進む susumu|進み susumi|進め susume|進ん susun|進出 shinshutsu|進撃 shingeki|進行 shinkou|進軍 shingun|遂行 suikou|遅れ okure|遅滞 chitai|運河 unga|過ぎ sugi|道沿い michi-zoi|道路 douro|道 michi|達し tasshi|達成 tassei|遠く tooku|適した tekishita|遮断 shadan|避難 hinan|避け sake|郊外 kougai|部隊 butai|都市 toshi|重ね kasane|重要 juuyou|野原 nohara|鉄道 tetsudou|開戦 kaisen|開始 kaishi|間もなく mamonaku|間に ma ni|間 aida|関わ kakawa|闘争 tousou|防ぎ fusegi|防勢 bousei|防御 bougyo|防衛 bouei|阻ま habama|阻止 soshi|降下 kouka|降伏 koufuku|限界 genkai|限り kagiri|陣地 jinchi|除いて nozoite|陥落 kanraku|陸海空軍 riku-kai-kuugun|陸空軍 riku-kuugun|集まっ atsumat_|集中 shuuchuu|集結 shuuketsu|離脱 ridatsu|離れ hanare|難しい muzukashii|難航 nankou|電撃戦 dengekisen|頑強 gankyou|領内 ryounai|領 ryou|飛ばし tobashi|飛行場 hikoujou|飛行機 hikouki|首相 shushou|首都 shuto|馬 uma|駅一帯 eki ittai|駐留 chuuryuu|騎兵 kihei|高い takai|高める takameru|黒海 kokkai|傾い katamui|奇 ki|指揮下 shikika|赤軍 sekigun|申し moushi|歳 sai|召集 shoushuu|短い mijikai|怪し ayashi|数 suu|国際 kokusai|資源 shigen|地帯 chitai|規模 kibo|大 dai|小 shou|号 gou|的 teki|寝返り negaeri|手 te|北アフリカ kita-Afurika|東アフリカ higashi-Afurika|直前 chokuzen|戦果 senka|主攻 shukou|制海 seikai|会 kai|所 tokoro|統治 touchi|能力 nouryoku|基地 kichi|親衛 shin'ei|航空部隊 koukuu-butai|線路 senro|回行動 kai-koudou|不 fu|本 hon|目 me|度々 tabitabi|ソ連軍 Soren-gun|ソ連 Soren|中断 chuudan|設立 setsuritsu|点 ten|網 mou|沿い zoi|隊 tai|上 ue|退却 taikyaku|冬期反攻 touki hankou|新国家設立 shin-kokka setsuritsu|湾 wan|第1次 dai-ichiji|総動員令 sou-douin-rei|政治的可能性 seijiteki kanousei|工業地帯 kougyou chitai|一部 ichibu|悪化 akka|英仏両政府 Ei-Futsu ryou-seifu|無かっ nakat|兵器 heiki|補給線 hokyuusen|補給路 hokyuuro|東部戦線 toubu sensen|西部戦線 seibu sensen|避難 hinan|派遣 haken|側へ gawa e|戦 sen|退 tai|遣 ken|絶対に zettai ni`
    .split('|').forEach(x => { const i = x.indexOf(' '); Y[x.slice(0, i)] = x.slice(i + 1); });
  Object.assign(Y, { '無かっ': 'nakat', '集まっ': 'atsumat', '目指': 'meza', '目立': 'meda' });
  const HAN = /[\u4e00-\u9fff々]/, HIRA = /[\u3041-\u309f]/, KATA = /[\u30a0-\u30ffー・]/, PART = { は: 'wa', を: 'o', へ: 'e', には: 'ni wa', では: 'de wa', とは: 'to wa', への: 'e no', へと: 'e to', までは: 'made wa', からは: 'kara wa', よりは: 'yori wa' };
  const FIX = [[/\bni(totte|yotte|yori|yoru|oite|okeru|aru|ari|atta|wa)\b/g, 'ni $1'], [/\bnioitemo\b/g, 'ni oite mo'], [/\b(kore|sore|suru|koto|ware)(koto)?(o|ha|ni|ga)\b/g, (m, a, b, c) => a + (b ? ' koto ' : ' ') + (c === 'ha' ? 'wa' : c)], [/\bwareware(ha|o|ni)/g, (m, a) => 'wareware ' + (a === 'ha' ? 'wa' : a) + ' '], [/\bwarewa ?re(?=ha|o|ni)/g, 'wareware'], [/\bsudeni/g, 'sude ni '], [/\bnodekinai\b/g, 'no dekinai'], [/\bgatsuki\b/g, 'ga tsuki'], [/\bkarasemaru\b/g, 'kara semaru'], [/\bkasegitoshite\b/g, 'kasegi to shite'], [/\btoshite\b/g, 'to shite'], [/\bnitai\b/g, 'ni tai'], [/\bhe no\b/g, 'e no'], [/ +/g, ' ']];
  let miss = null;
  function read(s) {                                    // longest match, then kana; particles are set apart
    const out = [], R = t => root.AD.romaji([...t].map(c => HIRA.test(c) ? String.fromCharCode(c.charCodeAt(0) + 0x60) : c).join('')), K = t => t.replace(/(もはや|こうして|そうして|このため|そのため|わが|われわれ|ぶつか|かかり|かかっ|たどりつ|のであった|のである|であった|であろう|である|ものの|もの|ため|とする|ある|あった|あり|なった|なって|なり|なる|なく|これ|それ|この|その|として|まで|だけ|ような|ように|すで|とも)/g, ' $1').trim().split(' ').map(x => PART[x] ?? R(x)).join(' '); let i = 0;
    while (i < s.length) {
      const c = s[i];
      if (HAN.test(c) || c === 'ソ' && s[i + 1] === '連') {
        let n = Math.min(9, s.length - i); while (n && !Y[s.slice(i, i + n)]) n--;
        if (!n) { miss && miss.add(c); out.push(c); i++; continue; }
        let r = Y[s.slice(i, i + n)]; if (n === 1) r = /[0-9]/.test(s[i - 1] ?? '') ? { 時: 'ji', 日: 'nichi', 月: 'gatsu', 人: 'nin' }[s[i]] ?? r : { 日: 'hi', 人: 'hito', 月: 'tsuki' }[s[i]] ?? r; const last = s[i + n - 1]; i += n; let k = i; while (k < s.length && HIRA.test(s[k])) k++;
        let h = s.slice(i, k); i = k; if (!h) { out.push(r); continue; }
        if (HAN.test(last)) { const m = /^(され|さな|さえ|し|す|せ)/.test(h) ? 1 : 0; if (/[a-z]t$/.test(r) || m && !/^(さえ|しか)/.test(h)) { out.push(r + (/t$/.test(r) ? '' : ' ') + R(h)); continue; } if (/^(mukae|sasa|okonawa|kakawa|muka|muke|uke|aga|age|nuke|hajima|hajime|toma|meza|meda|kizui|kizuki|isoi|nogare|araware|tachi|tate|tsuzui|tsuzuke|kudasa|dasa|dashi|utsushi|kangae|katamui|habama|motozu|nakushi|nakuna|hiroga|shiira|mota|yurusa|sake|susun|tasuke|motome|okure|tasshi|osame|kuwae|sugi|hikii|sonae|modosa|modoshi|modori|hatashi|oyon|awa|ajiwa|meiji|tenji|fusegi|kasane|koe|hate|kiwame|oitsume|shirizokera|okuri|naoshi|tsubusa|hageshi|mawashi|kaeshi|tobashi|tsuzuki|tori|sho|atae|te o fusa|tsukuri)$/.test(r)) { out.push(r + R(h)); continue; } }
        else if (/^(った|って|ない|なか|る|れ|り|ら|た|て|き|く|け|べ|ま|ん|い|っ)/.test(h)) { out.push(r + R(h)); continue; }
        out.push(r, K(h)); continue;
      }
      const cls = HIRA.test(c) ? HIRA : KATA.test(c) ? KATA : null;
      if (cls) { let k = i; while (k < s.length && cls.test(s[k]) && !(s[k] === 'ソ' && s[k + 1] === '連')) k++; const h = s.slice(i, k); out.push(cls === KATA ? R(h).replace(/^./, x => x.toUpperCase()) : K(h)); i = k; continue; }
      if (/[、。,.」]/.test(c)) { out.push((out.pop() ?? '') + ({ '、': ',', '。': '.' }[c] ?? c)); i++; continue; }
      let k = i; while (k < s.length && !HAN.test(s[k]) && !HIRA.test(s[k]) && !KATA.test(s[k]) && !/[、。]/.test(s[k])) k++; out.push(s.slice(i, k).trim()); i = k;
    }
    return FIX.reduce((t, [a, b]) => t.replace(a, b), out.filter(Boolean).join(' ').replace(/ +/g, ' '));
  }
  const SUMMARIES = {
    mission: [
      "Directive No. 1, “Case White”. Diplomacy is exhausted: Poland will be attacked on 1 September 1939 at 4:45.",
      "Armour able to stand up to German tanks is reported. Take its base, Piotrków, and secure a river crossing; the bridges will be hard fought.",
      "Advance on Radom, south of Warsaw, to prepare the encirclement. The forest slows things down: concentrate the forces.",
      "The Poles counter-attack on the Vistula and the 8th Army may be destroyed. Suspend the attack on Warsaw and encircle them with the 4th Army.",
      "Warsaw is surrounded but well defended; a first assault failed against the antitank guns. Enter the city with air support.",
      "Occupy Denmark quickly, to protect the rear of the Norwegian operation.",
      "“Weserübung”. The British are said to be preparing a landing in Norway, from where they would threaten the Baltic and Berlin. Get there first.",
      "Directive No. 6, “Case Yellow”. If London and Paris refuse to stop the war, go on the offensive in the west without waiting.",
      "“Case Red”. Break the Somme line and take Paris. France has no reserves left, and Italy is about to enter the war.",
      "“Case Red”. Break the Maginot Line to catch Paris in a pincer with Bock, coming from the north. Italy advances in the south of France.",
      "Before any landing in England, the sky must be mastered: destroy the British air force.",
      "Directive No. 16, “Seelöwe”. Land on the south coast of England; everything will depend on the air force.",
      "Directive No. 25, “Marita”. A coup has turned Belgrade around: crush Yugoslavia. Barbarossa will be delayed.",
      "Directive No. 25, “Marita”. Crush Yugoslavia and enter Greece at the same time. Barbarossa will be delayed.",
      "Directive No. 21, “Barbarossa”, Army Group North. Start from East Prussia, destroy the forces in the Baltic states and take Leningrad. Overall goal: the Volga-Arkhangelsk line.",
      "Directive No. 21, “Barbarossa”, Army Group Centre. Start from the Warsaw area and destroy the forces in Belarus.",
      "Directive No. 21, “Barbarossa”, Army Group South. Attack from Lublin towards Kiev and destroy the enemy in the Dnieper basin.",
      "“Taifun”. Last battle of the year before Moscow. The text trumpets that the enemy is already destroyed. Guderian is the ally.",
      "“Taifun”. The same order, seen from the other panzer group: this time Hoepner is the ally.",
      "Before winter, the priority is not Moscow but Crimea, the Donets and the oil of the Caucasus. Final objective: Rostov.",
      "Directive No. 41, “Blau”. After the thaw, clear Kerch and bring down Sevastopol.",
      "Directive No. 41, “Blau”. All the effort in the south: beat the enemy before the Don, then take the oil and roads of the Caucasus.",
      "“Wintergewitter”. The Soviet operation Uranus surrounds Paulus’s 6th Army at Stalingrad. Relieve it and hold the front.",
      "The Soviets follow up with operation Saturn: the Italian 8th Army collapses. Losing Rostov would doom the 1st Panzer Army. Stop them.",
      "“Zitadelle”. First offensive of the year: take the Kursk salient, quickly and completely.",
      "Directive No. 22. Italy is faltering in Libya, and its collapse would be costly for morale and strategy: go and support it.",
      "The British offensive Crusader has pushed the army back to El Agheila. A convoy has reached Tripoli: Rommel counter-attacks.",
      "The British have weakened themselves in Greece and East Africa. Cross the Egyptian border and take the Suez Canal.",
      "A coup has brought Rashid Ali to power in Iraq. Support him, for the oil, and attack towards Armenia to relieve Barbarossa.",
      "The British have fallen back to the station of El Alamein, 100 km from the Nile. Mussolini has arrived with the horse meant for his entry into Cairo.",
      "Take the oil fields, Kirkuk first, and cut the Iran road that supplies the USSR, in support of “Blau”.",
      "Directive No. 41, “Blau”, seen from Turkey: take the oil of the Caucasus with the army of Africa and push the USSR out of the war.",
      "Operation Torch: the Allies land at Casablanca, Oran and Algiers. Vichy opens the airfields of Tunisia: deploy there urgently.",
      "Operation Husky: the Allies land in Sicily. Throw them back if possible, otherwise save the troops.",
      "Italy will probably surrender. Hold the capital and mass forces between Naples and Salerno, where the landing threatens.",
      "Operation Shingle: landing at Anzio, behind the Gustav Line. If it succeeds, the line is lost.",
      "The USSR is almost beaten. Take Kuibyshev, where its government sits, and destroy the factories of the Urals, even in midwinter.",
      "The order opens with the line of Verlaine broadcast by the BBC. Operation Overlord: the Allies land in Normandy. Every force must come out and throw them back.",
      "“Lüttich”. Patton’s 3rd Army has passed Avranches and is heading south. Crush it, otherwise the whole front in France collapses.",
      "Operation Market Garden: the Allies jump on the Rhine bridges. Keep the one at Arnhem and stop XXX Corps.",
      "“Watch on the Rhine”. Cross the Meuse and rush to Antwerp to cut the British off from their depots.",
      "Hitler sends his Warsaw reserves to relieve Budapest. The garrison would like to break out; he wants to retake the city.",
      "No orders, but a telegram from Tokyo: “We pray for the good fortune of you all. The Empire of Greater Japan.”",
      "Copy of order No. 13 (Greece). The game never displays it: this scenario is the ending."
      ],
    scene: [
      "Headquarters taken, all the units surrender.",
      "The Polish cavalry is beaten and the tanks rush south of Warsaw. On 3 September, London and Paris declare war.",
      "The Polish cavalry is beaten; river crossings are needed now. On 3 September, London and Paris declare war.",
      "Close ranks and resume the operation.",
      "The quick river crossing prevents a new line at Piotrków. The enemy falls back to the Vistula, the march on Warsaw begins.",
      "Same success at Piotrków, but the tanks leave to help the encirclement south of Warsaw.",
      "Seven Polish divisions destroyed at Radom, the Vistula crossed: here are the suburbs of Warsaw.",
      "Seven divisions destroyed at Radom, but on the left the 8th Army faces a strong counter-attack on the Vistula.",
      "The crisis turns to advantage: the Poles are surrounded and few escape. On 17 September, the USSR enters from the east.",
      "Bombed, Warsaw surrenders after hard street fighting; the anthem falls silent on the radio. Germany and the USSR share the country.",
      "Copenhagen falls almost without resistance. Earlier than planned, the unit leaves for Norway.",
      "Copenhagen falls almost without resistance. After a rest, departure for the west.",
      "Norway is conquered, the king leaves for England. Churchill succeeds Chamberlain and gives the speech of blood and tears.",
      "A very hard campaign in Norway, which the Allies leave because of the western front. The same speech by Churchill.",
      "Netherlands and Belgium beaten, the British cornered at Dunkirk. The unit moves to face the Maginot Line.",
      "Dunkirk falls, but too late: the Allies have re-embarked. Churchill promises to fight on the beaches.",
      "Armistice at Compiègne, Pétain at the head of the government. The unit goes back to train in Germany. De Gaulle: a battle lost, not the war.",
      "Armistice at Compiègne. The unit is stationed in the north of France. De Gaulle’s speech; the USSR occupies the Baltic states.",
      "Armistice at Compiègne. The air force moves to the fields of northern France and Belgium, facing England.",
      "Armistice at Compiègne. The unit takes the train to East Prussia.",
      "The Maginot Line is only broken after the surrender; Bock entered Paris first. The government settles in Vichy.",
      "The air battle is won and the industrial cities are paralysed. The landing will take place in September.",
      "The cities are ravaged, but the season is over: the landing is postponed, and the troops believe it cancelled.",
      "The sky is not conquered, the landing is postponed indefinitely. Churchill pays tribute to his pilots.",
      "England is beaten; the king and the government carry on the fight from Canada. The Royal Navy remains.",
      "England is beaten, but its government prepares a return from Iceland, and the coast remains poorly guarded.",
      "The landing fails and Hitler stops it: the first defeat since the start of the war.",
      "Yugoslavia signs the armistice and is divided; Croatia becomes independent. The unit goes back north.",
      "Belgrade falls, stopping only to refuel. The unit continues to Greece to help Kleist.",
      "Greece falls, the Allies move to Crete then Egypt. The unit leaves for Lublin, in Poland.",
      "Greece falls and the unit stays there. Will it join Rommel in Africa, or Iraq?",
      "The Baltic states are reached, but Russia is immense and supplies are threatened. Churchill promises his help. Next goal: Moscow.",
      "Brest then Smolensk fall, but the unit must go down to help Kleist at Kiev instead of rushing to Moscow. Then back towards Moscow.",
      "The Stalin Line is reached, Kiev surrounded, Odessa taken. The unit crosses the Dnieper on its way to the Caucasus.",
      "Moscow is taken despite Zhukov. No rest: on to the Urals! On 7 December, Pearl Harbor.",
      "Moscow is taken, but in ruins. The winter counter-attack begins and the unit falls back despite the order to hold. Pearl Harbor.",
      "The attack on Moscow is stopped. Retreat at −40° without winter clothing, one man in ten dies of cold. Pearl Harbor.",
      "Rostov is stormed, then Hitler halts the unit and sends it to the centre.",
      "Rostov is taken, then abandoned three days later under the winter counter-attack. Pearl Harbor.",
      "Sevastopol, the strongest Soviet citadel, surrenders step by step. Japan loses the battle of Midway.",
      "Sevastopol falls, but too late to join the attack towards the Volga and the Caucasus. Midway.",
      "Baku, Astrakhan, the Volga and the Iran road are taken: the USSR is no longer a threat. The unit goes to recover in the north of France.",
      "Baku and Astrakhan are taken, but winter returns and the Volga front is in danger.",
      "The forces, split between north and south, are not enough: the offensive stops and the Volga front is in danger.",
      "The encirclement of Stalingrad is broken and the 6th Army relieved, but Hitler forbids it to fall back.",
      "Relief is approaching, but the 6th Army does not attempt its breakout. The front cracks in the west, the operation is abandoned.",
      "The Hungarian army is swept away, but the defence holds. The 1st Panzer Army escapes, the front stabilises, except at Kursk.",
      "The 1st Panzer Army is surrounded and destroyed, the front recedes. The unit goes to recover in the north of France.",
      "Kursk is taken and the salient crushed, but the enemy attacks elsewhere: the victory only bought time.",
      "Kursk is taken after Prokhorovka, but the Allies land in Sicily and the unit rushes there.",
      "So close to the goal at Prokhorovka, everything stops: the Allies land in Sicily and the unit rushes there.",
      "The British are driven back to the Egyptian border. Hitler promises reinforcements and orders the entry into Egypt.",
      "The Egyptian border is reached, but supplies do not follow. Iraq and Syria go over to the Allies.",
      "Gazala then Tobruk fall. In London, Churchill survives a motion of no confidence by 476 votes to 25.",
      "Alexandria and Suez are taken; the British, caught from behind from Syria, cross into Jordan.",
      "The Mediterranean fleet blocks the coast road. Mussolini gives up, the unit returns to the border. Iraq and Syria are lost.",
      "The reinforcements from India are beaten, and the unit enters the USSR from the south.",
      "Iraq is held and the USSR reached, but supplies are cut and Egypt lost: retreat to Cyrenaica.",
      "Too many fronts, too few supplies: everything collapses, retreat to Cyrenaica. Iran is occupied by the Allies.",
      "El Alamein is forced, Alexandria, Cairo and Suez are taken. The unit continues towards the oil fields.",
      "Suez is taken, then Egypt must be abandoned again. The text borrows Churchill’s phrase about before and after El Alamein.",
      "Two attacks fail at El Alamein, then the British go on the offensive: the war changes sides.",
      "The oil fields and the Persian Gulf are taken, the Iran road is cut, and the unit enters the USSR from the south.",
      "Indian and Soviet reinforcements, Egypt retaken behind their backs: retreat to Cyrenaica.",
      "The Caucasus is taken, Moscow and the Urals fall, the USSR signs the peace. The war in Europe ends in a German victory.",
      "The oil of the Caucasus is taken, but the Allies retake Egypt and Iraq, and Turkey gives up: withdrawal to the north.",
      "The attack on the Caucasus drags on, the Allies retake Egypt and Iraq, and Turkey gives up: withdrawal to the north.",
      "Tunisia is held and the landings repelled, the 8th Army is beaten. The unit is sent to the USSR.",
      "Success at first, but without mastery of the sea the troops must evacuate to Sicily. Casablanca conference.",
      "Caught between two armies, the unit evacuates Tunisia for Sicily. Casablanca conference.",
      "The landing in Sicily is thrown back into the sea. The unit leaves for the north of France.",
      "The first landing is repelled, a second follows with no reinforcements to stop it: evacuation. Mussolini is arrested.",
      "Sicily is evacuated in good order. Mussolini is arrested.",
      "Rome is held and Salerno repelled, but Messina is not cut off. Republic of Salò, Tehran conference. Departure for France.",
      "Salerno is repelled, but a landing at Taranto forces a withdrawal to the Gustav Line.",
      "The attack on Salerno is stopped for lack of a safe way out: withdrawal to the Gustav Line.",
      "Anzio is repelled and Naples retaken, when the order comes: the enemy has landed in France. Leningrad is liberated.",
      "The counter-attack at Anzio fails under air attack, the Gustav Line is broken. The unit leaves for France.",
      "Kuibyshev is taken and the Urals crossed, but the Soviet government is in Irkutsk and will never surrender. The unit recovers.",
      "The Urals have barely been reached when the counter-offensive aims at Moscow from north and south. All the ground gained is lost again.",
      "The advance bogs down, the counter-offensive arrives, Moscow itself is abandoned.",
      "An Allied artificial port is taken under the fire of the fleet, but that only buys time. The attempt of 20 July fails.",
      "Air force and fleet block any advance; all that remains is to contain. The attempt of 20 July fails.",
      "Falaise turns into a disaster, then the unit retakes France. It leaves to hold the collapsed east. Mobilisation from 17 to 60 years old.",
      "Falaise turns into a disaster, France is lost. Romania, Bulgaria and Finland leave the war. Mobilisation from 17 to 60 years old.",
      "The bridges are retaken and XXX Corps stopped: the Allies give up.",
      "The paratroopers held long enough, the Rhine is crossed. All that remains is to defend Germany.",
      "Bastogne is taken and the Meuse crossed, but Antwerp was out of reach: a victory that made no sense.",
      "Even the Meuse is out of reach. The salient cannot be held, the unit must fall back.",
      "Budapest is reached, at the price of the collapse of the eastern front.",
      "The attack on Budapest stops; it will resume in the south, without hope.",
      "The front holds for a while, then everything gives way. The unit covers the flight of civilians to the west until its end. Germany surrenders unconditionally.",
      "Germany surrenders unconditionally."
      ]
  };
  /* the two endings: [title, how to get there, photo, summary, romaji]; the dates of the normal ending are read in pairs from the ROM */
  const ENDS = [['Normal ending', 'Reach scenario 43, “Island Cp”: it is not a battle, it is the end.', 'The Soviet flag over the ruins of Berlin.',
    'A photo, ten dates, then a quotation signed Winston Churchill: Germany is cut in two, reduced to military occupation zones, and the only thing to be said of this tragedy is that it will not last for ever.',
    'Doitsu wa jijitsu bunkatsu sareta ga, shikashi sore wa tan ni imawashii gunji senryou chiku ni wakareta ni suginai. Kono higeki ni tsuite wa, sore wa tada eizoku suru mono de wa nai to iieru dake de aru. W. S. Chaachiru'],
  ['Hidden ending', 'Three decisive victories (England, Caucasus, French Africa), or a single one in Turkey.', 'Prisoners of a concentration camp.',
    'Germany has won the war in Europe and rules from the Pyrenees to the Urals. The game does not congratulate the player: such an empire could not last the thousand years promised by Hitler, and what will not fade, even in a thousand years, is the crimes of the Nazis.',
    'Yooroppa ni okeru sensou wa owari, Doitsu wa Pirenee kara Uraru ni itaru koudai na ryoudo o shihai shite ita. Hitoraa wa kokumin ni sennen teikoku no kensetsu o yakusoku shita. Daga, konna teikoku ga sennen mo tsuzuku wake ga nakatta. Nachi no okonatta kazukazu no tsumi koso, sennen-go made kieru koto wa nai no de aru.']];
  const DATES = [['Potsdam Declaration', 'Potsudamu sengen'], ['Surrender of Japan', 'Nihon koufuku'], ['Nuremberg trials', 'Nyurunberuku saiban'], ['The civil war worsens in China', 'Chuugoku, naisen gekika'], ['Tokyo trials', 'Toukyou saiban'], ['Indochina War', 'Indoshina sensou'], ['Palestine War', 'Paresuchina sensou'], ['Berlin blockade', 'Berurin fuusa'], ['Birth of the FRG', 'Doitsu renpou kyouwakoku seiritsu'], ['Birth of the GDR', 'Doitsu minshu kyouwakoku seiritsu']];
  /* the credits, 18 cards; the spelling mistakes are original. tests/test_endings.js checks every letter against the ROM */
  const CREDITS = ['@ Total Planner|Shakkin Oh', '@ Programer|considertion & event scene|Marusan|system & battle scene|Shoozy', '@ Modem|Sensou Hantai', '@ Designer|total art directer|Jijy', 'unit design|air unit Cotani|land unit Judy*Totoya|ship unit Jijy', 'back ground visual design|Chie Sama', '@ Sound Maker|opening music|T.M|ending music|Macky', 'pax germana|Galapagos|highland laddie|Macky|pax russiana|Galapagos', 'US artillery march|<0>|la marseillaise|<0>|pax italiana|Galapagos|glorious day|Bluetz Lee', '@ Map Editer|Shakkin Oh|S2|Jiji|J. Toyoda', 'Media mix!|Shigeru Tanaka|Hiroki Endoh|Takao Sasamura', '@ Checker|Toshihiki Sasaki|Koji Shimada|Tatsuya Igarashi|Takashi Ogiwara', 'Takashi Kurihashi|Yasushi Miki|Yuichiro Miura|San', '@ Model Maker|Cotani · Phenix Rie|Lee · Locky*P|Papa · Chie Sama|Rew · Carol Akitsu|Hatter · Kakuka', '@ Instruction Manual|Rantz', 'special thanks|<1>', 'original game|<2>', 'presented by|1991|<3>'];
  const LOGOS = ['Jimita', '戦車マガジン · 航空情報', 'SystemSoft', 'SEGA'];
  root.STORY = { SUMMARIES, ENDS, DATES, CREDITS, LOGOS, read, missing: f => { miss = new Set(); f(); const r = [...miss]; miss = null; return r; } };
})(typeof window !== 'undefined' ? window : globalThis);
if (typeof module !== 'undefined') module.exports = globalThis.STORY;
