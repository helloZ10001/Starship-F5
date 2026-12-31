import {showStream} from './stream-client.3549ade2c9a90e69.js';
import {views,shotFor} from './views.1cab6fa1f9a40f4e.js';
const {kit,sections,starbase,workshop,items,covers,model,films,viewer}={"kit":{"url":"files/desk.a265116cf7e8fc.html","size":6893870,"packet":"files/kit-view.f1d74c51678aff.bin"},"sections":{"url":"files/slices.7a5472c88aa9f4.html","geometry":"files/triangles.c3b8150e1991bf.bin","meta":"files/planes.00ed67a502b81a.bin"},"starbase":{"url":"files/starbase.e04fe1467473d4.html","stack":4116036,"catch":1021137},"workshop":"files/workshop.6b3827c05428e2.html","items":[{"id":"01","group":"main","title":"星舰全貌","w":5120,"h":2600,"mini":"files/01-s.5c27376f5645a1.webp","large":"files/01-l.b3eca9a0e0604b.webp"},{"id":"02","group":"main","title":"合装立面","w":2304,"h":6144,"mini":"files/02-s.7c5cb3012fb30c.webp","large":"files/02-l.1fc0dcc76d2833.webp"},{"id":"03","group":"main","title":"星舰飞船 S30","w":4800,"h":2400,"mini":"files/03-s.aef4bf56895515.webp","large":"files/03-l.8624fe6d6f5ca3.webp"},{"id":"04","group":"main","title":"迎风面热防护","w":4800,"h":2520,"mini":"files/04-s.edf8a67f99c054.webp","large":"files/04-l.29af88fa43b9f5.webp"},{"id":"05","group":"main","title":"鼻锥与前襟翼","w":3840,"h":2880,"mini":"files/05-s.d4d2e5441ce96b.webp","large":"files/05-l.533d9dc20d7011.webp"},{"id":"06","group":"main","title":"防热瓦与边缘密封","w":3840,"h":2880,"mini":"files/06-s.076eb82d8644d0.webp","large":"files/06-l.c6b07a689b5161.webp"},{"id":"07","group":"main","title":"级间连接","w":4096,"h":2730,"mini":"files/07-s.2ef75020620daf.webp","large":"files/07-l.034f799b6e91e8.webp"},{"id":"08","group":"main","title":"热分离环上视","w":4096,"h":2730,"mini":"files/08-s.1cc3838a5feddc.webp","large":"files/08-l.cea7b1db43fdf7.webp"},{"id":"09","group":"main","title":"飞船、分离环与助推器","w":3600,"h":4016,"mini":"files/09-s.a736710f33a178.webp","large":"files/09-l.814ddc9d9bb36b.webp"},{"id":"10","group":"main","title":"飞船动力舱","w":4200,"h":2740,"mini":"files/10-s.3b5d3abce8176e.webp","large":"files/10-l.2c37e2165eb674.webp"},{"id":"11","group":"main","title":"超级重型助推器 B12","w":5120,"h":2220,"mini":"files/11-s.fdf89cb3a16cee.webp","large":"files/11-l.6c80e4bfb15e27.webp"},{"id":"12","group":"main","title":"33 台猛禽","w":4080,"h":3370,"mini":"files/12-s.3c8858b863f5e4.webp","large":"files/12-l.07cf785c275f95.webp"},{"id":"13","group":"main","title":"发动机阵列","w":3840,"h":3840,"mini":"files/13-s.5f230a383536ef.webp","large":"files/13-l.4c617a800e745a.webp"},{"id":"14","group":"main","title":"助推器尾裙","w":4096,"h":2730,"mini":"files/14-s.18946f0a2a8b10.webp","large":"files/14-l.bc141b15b12b30.webp"},{"id":"15","group":"main","title":"侧边整流罩","w":3600,"h":2700,"mini":"files/15-s.3bc3da6a681c33.webp","large":"files/15-l.a9615359815d6b.webp"},{"id":"16","group":"main","title":"舱门与外部设备","w":3840,"h":2700,"mini":"files/16-s.0bed36bc654fae.webp","large":"files/16-l.a0e77017d3d168.webp"},{"id":"17","group":"main","title":"栅格舵","w":3840,"h":2700,"mini":"files/17-s.6e13b30a95a80e.webp","large":"files/17-l.001026184035b2.webp"},{"id":"18","group":"main","title":"助推器顶部","w":4200,"h":2700,"mini":"files/18-s.2ab436a95acef9.webp","large":"files/18-l.66ee464071eeca.webp"},{"id":"19","group":"main","title":"整箭仰视","w":5120,"h":2900,"mini":"files/19-s.c48f37120d260e.webp","large":"files/19-l.d44c12df3a8904.webp"},{"id":"20","group":"main","title":"分级展示","w":5400,"h":2490,"mini":"files/20-s.4a511f34df8786.webp","large":"files/20-l.11b9fcdd7c19b6.webp"},{"id":"21","group":"main","title":"飞船尾裙","w":3940,"h":2944,"mini":"files/21-s.4b28032758e0a2.webp","large":"files/21-l.4375521259c816.webp"},{"id":"22","group":"main","title":"助推器前穹顶","w":4096,"h":3080,"mini":"files/22-s.d6b3396839069c.webp","large":"files/22-l.5d198199c192c0.webp"},{"id":"23","group":"main","title":"栅格舵驱动机构","w":3800,"h":2740,"mini":"files/23-s.485c5759a170be.webp","large":"files/23-l.a08f8846ca3b95.webp"},{"id":"24","group":"main","title":"前襟翼根部","w":3840,"h":2860,"mini":"files/24-s.68834a210cc4b7.webp","large":"files/24-l.f9abaa23344c43.webp"},{"id":"25","group":"main","title":"海平面型与真空型","w":4352,"h":3584,"mini":"files/25-s.8879e97d66f813.webp","large":"files/25-l.7958ea84db69e5.webp"},{"id":"26","group":"main","title":"海平面猛禽","w":3192,"h":4224,"mini":"files/26-s.f383518f6f8f96.webp","large":"files/26-l.9840f03250d1a4.webp"},{"id":"27","group":"main","title":"真空猛禽","w":3648,"h":4304,"mini":"files/27-s.f8d26787591415.webp","large":"files/27-l.d754cb87c20697.webp"},{"id":"28","group":"main","title":"机匣与线束","w":3984,"h":2856,"mini":"files/28-s.17bb0cb635ebaa.webp","large":"files/28-l.5cd94d65f7a468.webp"},{"id":"29","group":"main","title":"热防护分层","w":4200,"h":3620,"mini":"files/29-s.0b7cf41927b342.webp","large":"files/29-l.46d459a06539c5.webp"},{"id":"30","group":"main","title":"单片瓦背部","w":3880,"h":3176,"mini":"files/30-s.1c3f37fb7299e5.webp","large":"files/30-l.ebd47a0a759d90.webp"},{"id":"31","group":"main","title":"固定销","w":3976,"h":2776,"mini":"files/31-s.d3918b933d2b79.webp","large":"files/31-l.2c819888608042.webp"},{"id":"32","group":"main","title":"七片瓦合装","w":3940,"h":3080,"mini":"files/32-s.87289891b6d831.webp","large":"files/32-l.262a1b3a7b11b4.webp"},{"id":"33","group":"main","title":"护罩与检查标记","w":4064,"h":3080,"mini":"files/33-s.833040038671a0.webp","large":"files/33-l.92ef4df6f36d54.webp"},{"id":"34","group":"main","title":"铰链与安装座","w":3840,"h":2860,"mini":"files/34-s.f3d089c33566e2.webp","large":"files/34-l.09d964c92cf24b.webp"},{"id":"35","group":"main","title":"填缝毡","w":3800,"h":2816,"mini":"files/35-s.b4004002189bd1.webp","large":"files/35-l.a53cc5f9b855f3.webp"},{"id":"36","group":"main","title":"热分离环开窗","w":3840,"h":2860,"mini":"files/36-s.f52410b012aac6.webp","large":"files/36-l.c2d8d220d7a6cf.webp"},{"id":"37","group":"main","title":"整箭纵剖","w":5480,"h":2450,"mini":"files/37-s.9d96e0d5192c89.webp","large":"files/37-l.139a3922445f3e.webp"},{"id":"38","group":"main","title":"鼻锥内部","w":4440,"h":2880,"mini":"files/38-s.6b767ed4695c19.webp","large":"files/38-l.125502d7f8f787.webp"},{"id":"39","group":"main","title":"贮箱隔板与支撑","w":4024,"h":2856,"mini":"files/39-s.45d579b8053b47.webp","large":"files/39-l.d2d54453819bdc.webp"},{"id":"40","group":"main","title":"助推器尾部剖视","w":4240,"h":3168,"mini":"files/40-s.72ff6a1777f598.webp","large":"files/40-l.bd6a6f323c3f0a.webp"},{"id":"41","group":"main","title":"检修盖与外部管束","w":3968,"h":2944,"mini":"files/41-s.f931937f3da1ca.webp","large":"files/41-l.5980f6f595d349.webp"},{"id":"42","group":"main","title":"翼根密封与填缝毡","w":3980,"h":2810,"mini":"files/42-s.be1a4c32db8bda.webp","large":"files/42-l.a38f94c6c0087e.webp"},{"id":"43","group":"main","title":"助推器回收销","w":3840,"h":2816,"mini":"files/43-s.9b524216f71403.webp","large":"files/43-l.7cbefc4ea61aaa.webp"},{"id":"44","group":"main","title":"地面服务接口","w":3880,"h":2880,"mini":"files/44-s.60e96ad9f7d4f3.webp","large":"files/44-l.638749480280ba.webp"},{"id":"45","group":"main","title":"外圈喷管与热护罩","w":4000,"h":2840,"mini":"files/45-s.ff20c50ab9399f.webp","large":"files/45-l.9ee76acf71ebd0.webp"},{"id":"46","group":"main","title":"猛禽背面","w":3896,"h":2936,"mini":"files/46-s.c27bd53c423136.webp","large":"files/46-l.b064997d45a101.webp"},{"id":"47","group":"main","title":"控制盒与线束","w":4040,"h":3040,"mini":"files/47-s.6a09947c79bada.webp","large":"files/47-l.05403ba537fabb.webp"},{"id":"48","group":"main","title":"热分离环独立展示","w":4160,"h":2872,"mini":"files/48-s.510f845f36ac86.webp","large":"files/48-l.7008781be44e68.webp"},{"id":"H01","group":"flight","title":"两级一体","w":4096,"h":2304,"mini":"files/h01-s.74a15e82e2f143.webp","large":"files/h01-l.437c33f444c7b7.webp"},{"id":"H02","group":"flight","title":"级间点火","w":4096,"h":2304,"mini":"files/h02-s.08c538d4546e29.webp","large":"files/h02-l.8962d29f91c9bd.webp"},{"id":"H03","group":"flight","title":"飞船脱离","w":4096,"h":2304,"mini":"files/h03-s.429caac567f34e.webp","large":"files/h03-l.8f1711a4396b89.webp"},{"id":"H04","group":"flight","title":"两级分离","w":4096,"h":2304,"mini":"files/h04-s.3e04e25e5848e7.webp","large":"files/h04-l.cc562bd8337d5a.webp"},{"id":"H05","group":"flight","title":"弧光之上","w":4096,"h":2304,"mini":"files/h05-s.4a02ae5738b3ed.webp","large":"files/h05-l.5f429a4cca6c32.webp"},{"id":"H06","group":"flight","title":"海面与尾舱","w":4096,"h":2304,"mini":"files/h06-s.cf231678e672ca.webp","large":"files/h06-l.4be4ebdc1a9122.webp"},{"id":"H07","group":"flight","title":"前襟翼与鼻锥","w":4096,"h":2304,"mini":"files/h07-s.927ca5f5214d09.webp","large":"files/h07-l.718fc2a449b9bd.webp"},{"id":"H08","group":"flight","title":"迎风面","w":4096,"h":2304,"mini":"files/h08-s.27b7f6377cc00a.webp","large":"files/h08-l.17a017a7a28794.webp"},{"id":"H09","group":"flight","title":"入界","w":4096,"h":2304,"mini":"files/h09-s.78ade79d116005.webp","large":"files/h09-l.da130dd9e86c6f.webp"},{"id":"H10","group":"flight","title":"弓形辉光","w":4096,"h":2304,"mini":"files/h10-s.5ffc5278a3272b.webp","large":"files/h10-l.e322cdfa25b440.webp"},{"id":"H11","group":"flight","title":"尾襟翼与尾流","w":4096,"h":2304,"mini":"files/h11-s.d2be71775d4bbb.webp","large":"files/h11-l.ad4d98b3ea89c2.webp"},{"id":"H12","group":"flight","title":"夜幕下的星舰","w":4096,"h":2304,"mini":"files/h12-s.17283378e177d7.webp","large":"files/h12-l.96449d23013751.webp"},{"id":"A01","group":"pad","title":"飞船、助推器与发射塔","w":3600,"h":5400,"mini":"files/a01-s.234eeda7a17062.webp","large":"files/a01-l.f505f768ce8ca1.webp"},{"id":"A02","group":"pad","title":"迎风面","w":5400,"h":3600,"mini":"files/a02-s.59ee55b2a8e43f.webp","large":"files/a02-l.7cd0cefc76158c.webp"},{"id":"A03","group":"pad","title":"飞船快拆服务臂","w":4544,"h":3064,"mini":"files/a03-s.d2e13af806a3a7.webp","large":"files/a03-l.713a02da751124.webp"},{"id":"A04","group":"pad","title":"环形发射台","w":4200,"h":3320,"mini":"files/a04-s.ba019b0d569504.webp","large":"files/a04-l.827821bc0be6ef.webp"},{"id":"A05","group":"pad","title":"场坪俯视","w":4096,"h":4848,"mini":"files/a05-s.b6552993046b34.webp","large":"files/a05-l.d74347f81b21ed.webp"},{"id":"A06","group":"pad","title":"快拆插头脱离","w":3840,"h":2820,"mini":"files/a06-s.609af4ca832378.webp","large":"files/a06-l.47156ea1bab2ae.webp"},{"id":"A07","group":"pad","title":"塔顶与双臂","w":5000,"h":3328,"mini":"files/a07-s.8aa8a391b503f1.webp","large":"files/a07-l.f7be681d4623b1.webp"},{"id":"A08","group":"pad","title":"台下仰视 33 台猛禽","w":4576,"h":3572,"mini":"files/a08-s.aee922e35f41f8.webp","large":"files/a08-l.0c0f4b9f6f9d56.webp"},{"id":"A09","group":"pad","title":"服务臂转轴","w":4212,"h":3192,"mini":"files/a09-s.b218fa756fbb34.webp","large":"files/a09-l.73eab9c77fda2b.webp"},{"id":"R01","group":"pad","title":"捕获后的 B12","w":4256,"h":5080,"mini":"files/r01-s.79d0bab57c02fc.webp","large":"files/r01-l.8a91242a9e0251.webp"},{"id":"R02","group":"pad","title":"海岸日出","w":5728,"h":3256,"mini":"files/r02-s.8c0666ca686821.webp","large":"files/r02-l.c728801460e8a7.webp"},{"id":"R03","group":"pad","title":"单侧捕获销与轨面","w":4096,"h":2760,"mini":"files/r03-s.bd685c97317928.webp","large":"files/r03-l.ca9e00ec9a64c8.webp"},{"id":"R04","group":"pad","title":"双臂承托","w":4800,"h":3200,"mini":"files/r04-s.8b04620dd518ae.webp","large":"files/r04-l.c021fe9644e142.webp"},{"id":"R05","group":"pad","title":"返场后仰视","w":3972,"h":4356,"mini":"files/r05-s.17edbc8f8b0c89.webp","large":"files/r05-l.925be450476dd8.webp"},{"id":"R06","group":"pad","title":"滑架与支点","w":4704,"h":3696,"mini":"files/r06-s.678963d663e305.webp","large":"files/r06-l.bf9850d0708a54.webp"},{"id":"R07","group":"pad","title":"回收俯视","w":4152,"h":4512,"mini":"files/r07-s.1b0c1e573a9bb9.webp","large":"files/r07-l.f797bcb5613278.webp"},{"id":"N01","group":"pad","title":"暮色全景","w":5670,"h":3360,"mini":"files/n01-s.d7ffd2e4d4b9aa.webp","large":"files/n01-l.e93d68f1aeedd1.webp"},{"id":"N02","group":"pad","title":"背风面工作灯","w":3720,"h":5300,"mini":"files/n02-s.761abf02de8187.webp","large":"files/n02-l.9440e186699a42.webp"},{"id":"N03","group":"pad","title":"夜间场坪","w":4288,"h":5680,"mini":"files/n03-s.6d20a3d843db26.webp","large":"files/n03-l.48036c11f56079.webp"},{"id":"F01","group":"pad","title":"返场点火与近地水雾","w":4952,"h":3244,"mini":"files/f01-s.fa272191f9cefc.webp","large":"files/f01-l.e99ff098b2df56.webp"},{"id":"F02","group":"pad","title":"三台中心发动机","w":4096,"h":3472,"mini":"files/f02-s.44f08ff59e7d9f.webp","large":"files/f02-l.19d0ee8e8f65ba.webp"},{"id":"F03","group":"pad","title":"捕获前的助推器","w":4096,"h":5036,"mini":"files/f03-s.cdc7dc4cda838a.webp","large":"files/f03-l.2db112bc769196.webp"},{"id":"F04","group":"pad","title":"从高处看导流与水雾","w":4496,"h":5292,"mini":"files/f04-s.37f7ecc3329d4b.webp","large":"files/f04-l.cb8c394a903823.webp"},{"id":"F05","group":"pad","title":"点火仰视","w":4208,"h":3840,"mini":"files/f05-s.49c33e1616f9f1.webp","large":"files/f05-l.1c9af8822e511b.webp"},{"id":"E01","group":"parts","title":"海平面型猛禽拆解","w":3840,"h":2880,"mini":"files/e01-s.525074a4854a6c.webp","large":"files/e01-l.d0b5211b996e95.webp"},{"id":"E02","group":"parts","title":"真空型猛禽拆解","w":3840,"h":2880,"mini":"files/e02-s.6be94a44f96d43.webp","large":"files/e02-l.1862ec05795feb.webp"},{"id":"E03","group":"parts","title":"飞船动力舱拆解","w":3840,"h":2880,"mini":"files/e03-s.16007886ce5c08.webp","large":"files/e03-l.733214f9a6c01f.webp"},{"id":"E04","group":"parts","title":"助推器动力舱拆解","w":3840,"h":2880,"mini":"files/e04-s.e941be06919cb8.webp","large":"files/e04-l.2e33bf412e0313.webp"},{"id":"E05","group":"parts","title":"左前襟翼拆解","w":3840,"h":2880,"mini":"files/e05-s.1859c463680657.webp","large":"files/e05-l.c0780455041f2d.webp"},{"id":"E06","group":"parts","title":"左后襟翼拆解","w":3840,"h":2880,"mini":"files/e06-s.eb786c26699316.webp","large":"files/e06-l.005faf7fb5798d.webp"},{"id":"E07","group":"parts","title":"栅格舵与驱动平台拆解","w":3840,"h":2880,"mini":"files/e07-s.4fe7aad807b8f3.webp","large":"files/e07-l.168d59bd011d74.webp"},{"id":"E08","group":"parts","title":"热分离环拆解","w":3840,"h":2880,"mini":"files/e08-s.b0431df8d1fa3b.webp","large":"files/e08-l.6828e478844de3.webp"},{"id":"P01","group":"desk","title":"十四件分解","w":3600,"h":3600,"mini":"files/p01-s.7e2c85404238dc.webp","large":"files/p01-l.fc2ae9ca644774.webp"},{"id":"P02","group":"desk","title":"带底座合装","w":2160,"h":3840,"mini":"files/p02-s.52eae9508053e2.webp","large":"files/p02-l.a1ef3492d9a20f.webp"},{"id":"P03","group":"desk","title":"背风面","w":2160,"h":3840,"mini":"files/p03-s.271899677172b1.webp","large":"files/p03-l.bca2ba69a20d24.webp"},{"id":"P04","group":"desk","title":"喷口与定位孔","w":3800,"h":2100,"mini":"files/p04-s.d00aeb5d1a04f8.webp","large":"files/p04-l.e1daffefe4c766.webp"},{"id":"P05","group":"desk","title":"分离环与接口","w":3200,"h":3200,"mini":"files/p05-s.6f317ce0319e83.webp","large":"files/p05-l.48b3d12b49e7b0.webp"},{"id":"P06","group":"desk","title":"栅格舵和翼根","w":3600,"h":2400,"mini":"files/p06-s.a53b463817b647.webp","large":"files/p06-l.6fd8325564b302.webp"},{"id":"P07","group":"desk","title":"鼻锥瓦纹","w":3200,"h":3200,"mini":"files/p07-s.066a8db97f4214.webp","large":"files/p07-l.f7aca8ff2fe65c.webp"},{"id":"P08","group":"desk","title":"展示底座","w":3600,"h":2400,"mini":"files/p08-s.7dc59ffb65036b.webp","large":"files/p08-l.f7a1e2e36ee0c0.webp"},{"id":"P09","group":"desk","title":"插销与侧槽试配","w":3200,"h":2400,"mini":"files/p09-s.af9808b2503eef.webp","large":"files/p09-l.b48c941fe8d6ee.webp"},{"id":"O01","group":"plate","title":"整箭背风面","w":6144,"h":960,"mini":"files/o01-s.68dea715894804.webp","large":"files/o01-l.9315941f347516.webp"},{"id":"O02","group":"plate","title":"整箭迎风面","w":6144,"h":960,"mini":"files/o02-s.050f1ad5d78436.webp","large":"files/o02-l.4df6b47cafbc0b.webp"},{"id":"O03","group":"plate","title":"全长纵剖","w":6144,"h":960,"mini":"files/o03-s.882b1b469e0378.webp","large":"files/o03-l.5ddbae74bf3314.webp"},{"id":"O04","group":"plate","title":"飞船底视","w":1080,"h":1080,"mini":"files/o04-s.d06cc86a91ec94.webp","large":"files/o04-l.e1699b12dbcd2e.webp"},{"id":"O05","group":"plate","title":"助推器底视","w":1080,"h":1080,"mini":"files/o05-s.4e89bb1202f434.webp","large":"files/o05-l.c2d8e293d31cb5.webp"},{"id":"O06","group":"plate","title":"分离环俯视","w":1080,"h":1080,"mini":"files/o06-s.7cb93a22c855a3.webp","large":"files/o06-l.3af1899c293348.webp"},{"id":"O07","group":"plate","title":"级间分解","w":2700,"h":3180,"mini":"files/o07-s.f392db0c8ebf84.webp","large":"files/o07-l.8910c16905b199.webp"},{"id":"O08","group":"plate","title":"前翼热防护","w":2790,"h":2790,"mini":"files/o08-s.6e6fb310ee4fb7.webp","large":"files/o08-l.72353034fb2db5.webp"},{"id":"O09","group":"plate","title":"两种猛禽","w":2700,"h":2850,"mini":"files/o09-s.295139da145a38.webp","large":"files/o09-l.6b88a93fc2755d.webp"},{"id":"O10","group":"plate","title":"隔热层样件","w":2808,"h":2700,"mini":"files/o10-s.f464a87d74a96b.webp","large":"files/o10-l.e85b7b4552fe87.webp"},{"id":"O11","group":"plate","title":"单片瓦背面","w":1152,"h":1152,"mini":"files/o11-s.58fb6755149bfd.webp","large":"files/o11-l.c9d09286d32ab4.webp"}],"covers":{"12":{"1024":"files/12-w1024.db595c24261bd6.webp"},"H01":{"960":"files/h01-w960.7b20783bbbea6a.webp","1680":"files/h01-w1680.b7fda657e01e18.webp","2560":"files/h01-w2560.88cc712f8bb8e9.webp"},"H12":{"960":"files/h12-w960.9d315636b0c897.webp","1920":"files/h12-w1920.722ea66e49b37b.webp"},"01":{"960":"files/01-w960.c166e3a13ea97f.webp","1920":"files/01-w1920.ebd5c7e54000ca.webp"},"F01":{"960":"files/f01-w960.e591d06aa77092.webp","1920":"files/f01-w1920.0bf178cea9522c.webp"}},"model":{"url":"files/vehicle.2e70c6b8a8cab8.bin","size":3824315},"viewer":"files/viewer.d94880b2f3412f.js","films":[{"tag":"展示片","poster":"H12","title":"从一片瓦到一枚火箭","seconds":120,"alt":"星舰迎风面掠过暗红的地平线","note":"从隔热瓦的卡槽出发，沿着整枚火箭走到发射塔。原声配乐，含飞行和回收演示。","chapters":[[0,"一片瓦的背面","中心瓦翻面，露出三处卡槽。七片瓦抬起后，隔热毡、烧蚀层和钢壳上的固定销依次显现。"],[10,"飞船与襟翼","模型的防热面由 18,350 片隔热瓦组成。镜头移到飞船前端，襟翼的八组部件依次合拢。"],[25,"钢壳之下","沿纵剖观察舱段、支撑结构和管线。随后拆开两级，露出热分离环。"],[39.5,"组装一台猛禽","喷管、隔热裙、控制盒与管线从四周靠近，在发动机上就位。"],[50,"从一台到三十三台","两型喷管大小不同。超级重型助推器的底部有三组发动机。"],[60,"从桌面到塔架","1∶200 桌面模型与 121 米整箭在画面中交替出现。"],[75,"两级分离","S30 的发动机点火，飞船与 B12 在地球上空分离。镜头转到飞船尾部和迎风面。"],[90,"飞船滑行与再入","云层从飞船下方掠过。再入时，翼缘和尾迹出现辉光。"],[100,"助推器返场","换到 B12 的视角。发射塔双臂合拢，接住返场的助推器。"],[110.5,"尾声","太阳升起，助推器悬在塔臂之间。最后回到摄影棚，完成星舰合装。"]],"tracks":[{"q":720,"src":"files/showcase-720.47a853f8366235.mp4"},{"q":1080,"src":"files/showcase-1080.de8cc9c256510d.mp4"},{"q":2160,"src":"ultra/film.m3u8"}],"inlineVtt":"WEBVTT\n\n00:00:00.068 --> 00:00:02.412\n中心瓦翻转，露出三处金属卡槽\n\n00:00:02.568 --> 00:00:06.912\n陶瓷瓦、隔热毡、烧蚀层与带固定销的钢壳逐层分开\n\n00:00:07.068 --> 00:00:09.912\n从翼根的异形瓦向外看，六边形瓦沿壳体铺开\n\n00:00:10.068 --> 00:00:13.412\n模型中的 18,350 片隔热瓦覆盖飞船迎风面和翼面\n\n00:00:13.568 --> 00:00:16.912\n飞船的两片前襟翼绕翼根偏转\n\n00:00:17.068 --> 00:00:22.412\n驱动器、铰链和隔热结构合拢，背板与翼面贴合\n\n00:00:22.568 --> 00:00:24.912\n飞船背风面可见钢板焊缝和检修盖\n\n00:00:25.068 --> 00:00:28.412\n沿飞船和助推器的纵轴剖开，露出内部示意结构\n\n00:00:28.568 --> 00:00:31.412\n桁架围绕着头部舱段的贮箱\n\n00:00:31.568 --> 00:00:33.912\n管路穿过助推器贮箱之间的隔板\n\n00:00:34.068 --> 00:00:39.412\n飞船抬升，带有排气窗口的热分离环随后移开\n\n00:00:39.568 --> 00:00:42.912\n一台猛禽拆为八组，露出控制盒、管路与喷管\n\n00:00:43.068 --> 00:00:46.412\n隔热裙贴近喷管，集管和紧固件依次归位\n\n00:00:46.568 --> 00:00:49.912\n橙红色线束绕过动力头，金属管路沿机匣弯折\n\n00:00:50.068 --> 00:00:53.412\n左侧为海平面型，右侧真空型的喷管更大\n\n00:00:53.568 --> 00:00:57.412\n绕到超级重型助推器下方，露出发动机阵列\n\n00:00:57.568 --> 00:00:59.912\n中心 3 台、中圈 10 台、外圈 20 台\n\n00:01:00.068 --> 00:01:04.912\n桌面模型由 14 件组成，按 1∶200 还原外形\n\n00:01:05.068 --> 00:01:09.912\n飞船和超级重型助推器合装后高约 121 米\n\n00:01:10.068 --> 00:01:14.912\n暮色中的发射场，塔架与整箭并立\n\n00:01:15.068 --> 00:01:17.412\nS30 飞船与 B12 助推器一起爬升\n\n00:01:17.568 --> 00:01:19.912\n飞船发动机点火，光从分离环开口透出\n\n00:01:20.068 --> 00:01:22.412\n飞船脱离助推器，级间距离拉开\n\n00:01:22.568 --> 00:01:24.912\n助推器转向，飞船继续飞行\n\n00:01:25.068 --> 00:01:27.412\n从尾部可看见三大、三小共六个喷管\n\n00:01:27.568 --> 00:01:29.912\n黑色隔热瓦覆盖着面向来流的一侧\n\n00:01:30.068 --> 00:01:32.412\n飞船从蓝色地平线上方掠过\n\n00:01:32.568 --> 00:01:34.912\n再入大气层，鼻锥和襟翼边缘发光\n\n00:01:35.068 --> 00:01:37.412\n近看前襟翼周围的粉紫色辉光\n\n00:01:37.568 --> 00:01:39.912\n镜头拉开，辉光沿飞船两侧向后延伸\n\n00:01:40.068 --> 00:01:42.412\n镜头切回 B12 返场，三道尾焰清晰可见\n\n00:01:42.568 --> 00:01:46.779\n双臂向内合拢，捕获销逐渐靠近轨面\n\n00:01:46.935 --> 00:01:50.412\n回收动画第 132 帧，两侧捕获销同时接触轨面\n\n00:01:50.568 --> 00:01:54.412\n清晨，B12 悬在塔臂之间\n\n00:01:54.568 --> 00:01:59.912\nS30、热分离环和 B12 在摄影棚中重新合装\n","vtt":"files/description.262b14cf02033e.vtt","fast":{"src":"files/auto-1080.fb7a0416b331b8.mp4","frames":3600,"bytes":60939585,"ranges":[[0,1373],[30,337059],[60,955701],[75,1222824],[105,1586107],[135,2128490],[165,2689995],[195,3163580],[210,3360956],[240,3885199],[270,4402828],[300,4988631],[330,5393058],[360,5928624],[390,6407480],[405,6698018],[435,7216142],[465,7744999],[495,8282105],[510,8591375],[540,8967010],[570,9484371],[600,10017811],[630,10579610],[660,11086354],[675,11298141],[705,11818547],[735,12319251],[750,12635169],[780,13093381],[810,13634281],[840,14178557],[855,14395688],[885,14949127],[915,15503062],[945,16013753],[975,16555405],[1005,17077956],[1020,17346144],[1050,17901420],[1080,18417093],[1110,18957017],[1140,19448982],[1170,19986776],[1185,20255395],[1215,20632517],[1245,21159911],[1275,21678139],[1290,21981066],[1320,22485653],[1350,23049647],[1380,23518632],[1395,23739146],[1425,24346045],[1455,24895754],[1485,25416777],[1500,25716635],[1530,26142812],[1560,26656540],[1590,27184973],[1605,27427182],[1635,27988223],[1665,28508256],[1695,29039782],[1725,29569318],[1755,29920950],[1785,30360219],[1800,30764579],[1830,31179632],[1860,31561115],[1890,31877224],[1920,32310225],[1950,32731670],[1980,33169540],[2010,33649347],[2040,34171823],[2070,34677493],[2100,35171741],[2130,35726392],[2160,36230283],[2190,36737724],[2220,37273526],[2250,37761289],[2280,38273057],[2310,38761503],[2325,39045014],[2355,39656627],[2385,40137620],[2400,40440959],[2430,40920787],[2460,41405728],[2475,41731577],[2505,42160250],[2535,42618224],[2550,42872852],[2580,43460355],[2610,43934450],[2625,44226513],[2655,44745187],[2685,45240072],[2700,45602495],[2730,46040411],[2760,46512539],[2775,46888863],[2805,47269691],[2835,47820459],[2850,48125792],[2880,48695131],[2910,49224723],[2925,49512252],[2955,49917737],[2985,50413739],[3000,50648136],[3030,51234486],[3060,51680020],[3075,51936651],[3105,52427365],[3135,53040792],[3165,53600327],[3195,54088712],[3207,54334622],[3237,54723048],[3267,55213144],[3297,55724853],[3315,56019882],[3345,56506944],[3375,57037560],[3405,57554307],[3435,58087994],[3465,58581669],[3495,59105730],[3525,59666473],[3555,60169443],[3585,60704089]],"init":"AAAAHGZ0eXBpc281AAACAGlzbzVpc282bXA0MQAABUFtb292AAAAbG12aGQAAAAAAAAAAAAAAAAAAAPoAAAAAAABAAABAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAACQXRyYWsAAABcdGtoZAAAAAMAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAEAAAAAHgAAABDgAAAAAACRlZHRzAAAAHGVsc3QAAAAAAAAAAQAAAAAAABdwAAEAAAAAAbltZGlhAAAAIG1kaGQAAAAAAAAAAAAAAAAAAV+QAAAAAFXEAAAAAAAtaGRscgAAAAAAAAAAdmlkZQAAAAAAAAAAAAAAAFZpZGVvSGFuZGxlcgAAAAFkbWluZgAAABR2bWhkAAAAAQAAAAAAAAAAAAAAJGRpbmYAAAAcZHJlZgAAAAAAAAABAAAADHVybCAAAAABAAABJHN0YmwAAADYc3RzZAAAAAAAAAABAAAAyGF2YzEAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAHgAQ4AEgAAABIAAAAAAAAAAEVTGF2YzYxLjE5LjEwMCBsaWJ4MjY0AAAAAAAAAAAAAAAY//8AAAA7YXZjQwFkACn/4QAeZ2QAKazZQHgCJ+XAWoCAgKAAAAMAIAAAB5HjBjLAAQAGaOk4JyyL/fj4AAAAABNjb2xybmNseAABAAEAAQAAAAAQcGFzcAAAAAEAAAABAAAAFGJ0cnQAB1fiADq/EAA6vxAAAAAQc3R0cwAAAAAAAAAAAAAAEHN0c2MAAAAAAAAAAAAAABRzdHN6AAAAAAAAAAAAAAAAAAAAEHN0Y28AAAAAAAAAAAAAAeN0cmFrAAAAXHRraGQAAAADAAAAAAAAAAAAAAACAAAAAAAAAAAAAAAAAAAAAAAAAAEBAAAAAAEAAAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAAkZWR0cwAAABxlbHN0AAAAAAAAAAEAAAAAAAAEAAABAAAAAAFbbWRpYQAAACBtZGhkAAAAAAAAAAAAAAAAAAC7gAAAAABVxAAAAAAALWhkbHIAAAAAAAAAAHNvdW4AAAAAAAAAAAAAAABTb3VuZEhhbmRsZXIAAAABBm1pbmYAAAAQc21oZAAAAAAAAAAAAAAAJGRpbmYAAAAcZHJlZgAAAAAAAAABAAAADHVybCAAAAABAAAAynN0YmwAAAB+c3RzZAAAAAAAAAABAAAAbm1wNGEAAAAAAAAAAQAAAAAAAAAAAAIAEAAAAAC7gAAAAAAANmVzZHMAAAAAA4CAgCUAAgAEgICAF0AVAAAAAATGwgAExsIFgICABRGQVuUABoCAgAECAAAAFGJ0cnQAAAAAAATGwgAExsIAAAAQc3R0cwAAAAAAAAAAAAAAEHN0c2MAAAAAAAAAAAAAABRzdHN6AAAAAAAAAAAAAAAAAAAAEHN0Y28AAAAAAAAAAAAAAEhtdmV4AAAAIHRyZXgAAAAAAAAAAQAAAAEAAAAAAAAAAAAAAAAAAAAgdHJleAAAAAAAAAACAAAAAQAAAAAAAAAAAAAAAAAAAGF1ZHRhAAAAWW1ldGEAAAAAAAAAIWhkbHIAAAAAAAAAAG1kaXJhcHBsAAAAAAAAAAAAAAAALGlsc3QAAAAkqXRvbwAAABxkYXRhAAAAAQAAAABMYXZmNjEuNy4xMDA=","type":"video/mp4; codecs=\"avc1.640029, mp4a.40.2\"","alternates":[{"src":"files/auto-720.b40a5ece9756bd.mp4","frames":3600,"bytes":34180657,"ranges":[[0,1371],[30,204909],[60,522845],[75,682299],[105,876110],[135,1148091],[165,1495749],[195,1755046],[210,1870045],[240,2194149],[270,2484292],[300,2803529],[330,3016471],[360,3303058],[390,3591417],[405,3751452],[435,4029411],[465,4345919],[495,4655880],[510,4813033],[540,5016177],[570,5311369],[600,5622834],[630,5963776],[660,6246010],[675,6355150],[705,6656440],[735,6943645],[750,7113699],[780,7382464],[810,7681094],[840,7982106],[855,8112656],[885,8435881],[915,8740528],[945,9029573],[975,9325048],[1005,9627812],[1020,9780101],[1050,10096987],[1080,10385144],[1110,10684329],[1140,10965473],[1170,11258175],[1185,11411637],[1215,11633808],[1245,11917692],[1275,12219348],[1290,12377386],[1320,12672363],[1350,12989969],[1380,13258545],[1395,13381680],[1425,13701323],[1455,14022778],[1485,14321192],[1500,14499168],[1530,14742253],[1560,15038506],[1590,15337189],[1605,15476599],[1635,15790920],[1665,16086788],[1695,16380582],[1725,16677504],[1755,16878226],[1785,17105876],[1800,17308099],[1830,17558610],[1860,17751317],[1890,17915272],[1920,18127925],[1950,18332343],[1980,18539257],[2010,18803039],[2040,19089746],[2070,19375628],[2100,19630086],[2130,19965785],[2160,20251620],[2190,20547012],[2220,20821414],[2250,21097024],[2280,21394768],[2310,21676183],[2325,21831463],[2355,22178129],[2385,22452668],[2400,22624123],[2430,22891277],[2460,23165865],[2475,23355567],[2505,23597475],[2535,23861766],[2550,24010624],[2580,24339610],[2610,24614434],[2625,24779280],[2655,25065733],[2685,25343873],[2700,25548921],[2730,25810908],[2760,26067817],[2775,26271648],[2805,26490424],[2835,26805144],[2850,26978186],[2880,27304639],[2910,27596005],[2925,27755268],[2955,27985032],[2985,28260888],[3000,28383554],[3030,28702946],[3060,28967056],[3075,29111109],[3105,29397883],[3135,29734781],[3165,30037867],[3195,30329946],[3207,30468536],[3237,30707549],[3267,30977679],[3297,31262147],[3315,31440729],[3345,31718466],[3375,32029995],[3405,32339640],[3435,32626769],[3465,32868631],[3495,33159168],[3525,33461259],[3555,33757144],[3585,34044325]],"init":"AAAAHGZ0eXBpc281AAACAGlzbzVpc282bXA0MQAABT9tb292AAAAbG12aGQAAAAAAAAAAAAAAAAAAAPoAAAAAAABAAABAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAACP3RyYWsAAABcdGtoZAAAAAMAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAEAAAAAFAAAAAtAAAAAAACRlZHRzAAAAHGVsc3QAAAAAAAAAAQAAAAAAABdwAAEAAAAAAbdtZGlhAAAAIG1kaGQAAAAAAAAAAAAAAAAAAV+QAAAAAFXEAAAAAAAtaGRscgAAAAAAAAAAdmlkZQAAAAAAAAAAAAAAAFZpZGVvSGFuZGxlcgAAAAFibWluZgAAABR2bWhkAAAAAQAAAAAAAAAAAAAAJGRpbmYAAAAcZHJlZgAAAAAAAAABAAAADHVybCAAAAABAAABInN0YmwAAADWc3RzZAAAAAAAAAABAAAAxmF2YzEAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAFAALQAEgAAABIAAAAAAAAAAEVTGF2YzYxLjE5LjEwMCBsaWJ4MjY0AAAAAAAAAAAAAAAY//8AAAA5YXZjQwFkACn/4QAcZ2QAKazZQFAFuwFqAgICgAAAAwCAAAAeR4wYywEABmjpOCcsi/34+AAAAAATY29scm5jbHgAAQABAAEAAAAAEHBhc3AAAAABAAAAAQAAABRidHJ0AAPfNgAe+bAAHvmwAAAAEHN0dHMAAAAAAAAAAAAAABBzdHNjAAAAAAAAAAAAAAAUc3RzegAAAAAAAAAAAAAAAAAAABBzdGNvAAAAAAAAAAAAAAHjdHJhawAAAFx0a2hkAAAAAwAAAAAAAAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAABAQAAAAABAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAJGVkdHMAAAAcZWxzdAAAAAAAAAABAAAAAAAABAAAAQAAAAABW21kaWEAAAAgbWRoZAAAAAAAAAAAAAAAAAAAu4AAAAAAVcQAAAAAAC1oZGxyAAAAAAAAAABzb3VuAAAAAAAAAAAAAAAAU291bmRIYW5kbGVyAAAAAQZtaW5mAAAAEHNtaGQAAAAAAAAAAAAAACRkaW5mAAAAHGRyZWYAAAAAAAAAAQAAAAx1cmwgAAAAAQAAAMpzdGJsAAAAfnN0c2QAAAAAAAAAAQAAAG5tcDRhAAAAAAAAAAEAAAAAAAAAAAACABAAAAAAu4AAAAAAADZlc2RzAAAAAAOAgIAlAAIABICAgBdAFQAAAAAExsIABMbCBYCAgAURkFblAAaAgIABAgAAABRidHJ0AAAAAAAExsIABMbCAAAAEHN0dHMAAAAAAAAAAAAAABBzdHNjAAAAAAAAAAAAAAAUc3RzegAAAAAAAAAAAAAAAAAAABBzdGNvAAAAAAAAAAAAAABIbXZleAAAACB0cmV4AAAAAAAAAAEAAAABAAAAAAAAAAAAAAAAAAAAIHRyZXgAAAAAAAAAAgAAAAEAAAAAAAAAAAAAAAAAAABhdWR0YQAAAFltZXRhAAAAAAAAACFoZGxyAAAAAAAAAABtZGlyYXBwbAAAAAAAAAAAAAAAACxpbHN0AAAAJKl0b28AAAAcZGF0YQAAAAEAAAAATGF2ZjYxLjcuMTAw","type":"video/mp4; codecs=\"avc1.640029, mp4a.40.2\""},{"src":"files/auto-540.e26b6e6c2fa6d6.mp4","frames":3600,"bytes":20500991,"ranges":[[0,1373],[30,125677],[60,311581],[75,406996],[105,535398],[135,708785],[165,912439],[195,1071353],[210,1144039],[240,1325645],[270,1498427],[300,1674134],[330,1809755],[360,1972961],[390,2145567],[405,2240232],[435,2406837],[465,2592946],[495,2779241],[510,2876809],[540,3004452],[570,3175034],[600,3360179],[630,3560255],[660,3738189],[675,3799512],[705,3973826],[735,4145324],[750,4245748],[780,4404297],[810,4585400],[840,4776269],[855,4851279],[885,5041927],[915,5220031],[945,5389438],[975,5575682],[1005,5749279],[1020,5841044],[1050,6006065],[1080,6198872],[1110,6366903],[1140,6547064],[1170,6725254],[1185,6817595],[1215,6947612],[1245,7110119],[1275,7288402],[1290,7389951],[1320,7559327],[1350,7745756],[1380,7906174],[1395,7976785],[1425,8162385],[1455,8355514],[1485,8536761],[1500,8640920],[1530,8784737],[1560,8959440],[1590,9135743],[1605,9219344],[1635,9409633],[1665,9589857],[1695,9763300],[1725,9942073],[1755,10081842],[1785,10227911],[1800,10347503],[1830,10504136],[1860,10635736],[1890,10746437],[1920,10884956],[1950,11021111],[1980,11156956],[2010,11319184],[2040,11493148],[2070,11669440],[2100,11822265],[2130,12028106],[2160,12199385],[2190,12366829],[2220,12532041],[2250,12693598],[2280,12870539],[2310,13038988],[2325,13139418],[2355,13336072],[2385,13492346],[2400,13594065],[2430,13763560],[2460,13931456],[2475,14042622],[2505,14190819],[2535,14353996],[2550,14446450],[2580,14643705],[2610,14804311],[2625,14902207],[2655,15077306],[2685,15238927],[2700,15358520],[2730,15514821],[2760,15676172],[2775,15797397],[2805,15932208],[2835,16097151],[2850,16206487],[2880,16386118],[2910,16575484],[2925,16666965],[2955,16813595],[2985,16977588],[3000,17057445],[3030,17246461],[3060,17406187],[3075,17495938],[3105,17675970],[3135,17874883],[3165,18056405],[3195,18221656],[3207,18298922],[3237,18444101],[3267,18604275],[3297,18774313],[3315,18882969],[3345,19063586],[3375,19237849],[3405,19418725],[3435,19595667],[3465,19731104],[3495,19893424],[3525,20061627],[3555,20240535],[3585,20408229]],"init":"AAAAHGZ0eXBpc281AAACAGlzbzVpc282bXA0MQAABUFtb292AAAAbG12aGQAAAAAAAAAAAAAAAAAAAPoAAAAAAABAAABAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAACQXRyYWsAAABcdGtoZAAAAAMAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAEAAAAADwAAAAhwAAAAAACRlZHRzAAAAHGVsc3QAAAAAAAAAAQAAAAAAABdwAAEAAAAAAbltZGlhAAAAIG1kaGQAAAAAAAAAAAAAAAAAAV+QAAAAAFXEAAAAAAAtaGRscgAAAAAAAAAAdmlkZQAAAAAAAAAAAAAAAFZpZGVvSGFuZGxlcgAAAAFkbWluZgAAABR2bWhkAAAAAQAAAAAAAAAAAAAAJGRpbmYAAAAcZHJlZgAAAAAAAAABAAAADHVybCAAAAABAAABJHN0YmwAAADYc3RzZAAAAAAAAAABAAAAyGF2YzEAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAADwAIcAEgAAABIAAAAAAAAAAEVTGF2YzYxLjE5LjEwMCBsaWJ4MjY0AAAAAAAAAAAAAAAY//8AAAA7YXZjQwFkACn/4QAeZ2QAKazZQPARfvAWoCAgKAAAAwAIAAADAeR4wYywAQAGaOk4JyyL/fj4AAAAABNjb2xybmNseAABAAEAAQAAAAAQcGFzcAAAAAEAAAABAAAAFGJ0cnQAAg9YABB6wAAQesAAAAAQc3R0cwAAAAAAAAAAAAAAEHN0c2MAAAAAAAAAAAAAABRzdHN6AAAAAAAAAAAAAAAAAAAAEHN0Y28AAAAAAAAAAAAAAeN0cmFrAAAAXHRraGQAAAADAAAAAAAAAAAAAAACAAAAAAAAAAAAAAAAAAAAAAAAAAEBAAAAAAEAAAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAAkZWR0cwAAABxlbHN0AAAAAAAAAAEAAAAAAAAEAAABAAAAAAFbbWRpYQAAACBtZGhkAAAAAAAAAAAAAAAAAAC7gAAAAABVxAAAAAAALWhkbHIAAAAAAAAAAHNvdW4AAAAAAAAAAAAAAABTb3VuZEhhbmRsZXIAAAABBm1pbmYAAAAQc21oZAAAAAAAAAAAAAAAJGRpbmYAAAAcZHJlZgAAAAAAAAABAAAADHVybCAAAAABAAAAynN0YmwAAAB+c3RzZAAAAAAAAAABAAAAbm1wNGEAAAAAAAAAAQAAAAAAAAAAAAIAEAAAAAC7gAAAAAAANmVzZHMAAAAAA4CAgCUAAgAEgICAF0AVAAAAAATGwgAExsIFgICABRGQVuUABoCAgAECAAAAFGJ0cnQAAAAAAATGwgAExsIAAAAQc3R0cwAAAAAAAAAAAAAAEHN0c2MAAAAAAAAAAAAAABRzdHN6AAAAAAAAAAAAAAAAAAAAEHN0Y28AAAAAAAAAAAAAAEhtdmV4AAAAIHRyZXgAAAAAAAAAAQAAAAEAAAAAAAAAAAAAAAAAAAAgdHJleAAAAAAAAAACAAAAAQAAAAAAAAAAAAAAAAAAAGF1ZHRhAAAAWW1ldGEAAAAAAAAAIWhkbHIAAAAAAAAAAG1kaXJhcHBsAAAAAAAAAAAAAAAALGlsc3QAAAAkqXRvbwAAABxkYXRhAAAAAQAAAABMYXZmNjEuNy4xMDA=","type":"video/mp4; codecs=\"avc1.640029, mp4a.40.2\""}]}},{"tag":"结构巡览","poster":"01","title":"从整箭靠近细节","seconds":70,"alt":"星舰整箭摄影棚渲染","note":"19 个连续运镜，逐层看清飞船和助推器。无声，带可选中文字幕。","chapters":[[0,"整箭"],[5,"飞船背风面"],[9,"前翼偏转"],[12.5,"迎风面"],[16,"隔热瓦和翼根"],[19,"热防护分层"],[23.5,"背部卡位"],[26,"纵向剖视"],[29.5,"头部舱段"],[32.5,"贮箱隔板"],[35,"两级拆分"],[40.5,"飞船发动机"],[44,"热分离环"],[46.5,"栅格舵"],[50,"助推器动力段"],[53,"33 台猛禽"],[57,"两型发动机"],[60.5,"管路和线束"],[64,"合装复位"]],"tracks":[{"q":720,"src":"files/study-720.b2a594faaa1b2a.mp4"},{"q":1080,"src":"files/study-1080.9483075ddaa656.mp4"}],"vtt":"files/subtitles.d125a719773671.vtt"},{"tag":"返场慢看","poster":"F01","title":"接住 B12 的八秒","seconds":8,"alt":"清晨返场的 B12 助推器","note":"竖屏无声镜头。选取第 132 帧，再点「捕获销特写」，从侧面看它如何落到轨面上。","chapters":[[0,"末段接近"],[1.0333333333333334,"双臂合拢"],[3.466666666666667,"双轨就位"],[4.366666666666666,"捕获销接触"],[5.266666666666667,"双臂承托"],[7.5,"滑架下移"]],"tracks":[{"q":720,"src":"files/catch-720.0bdf99ee64c746.mp4"},{"q":1080,"src":"files/catch-1080.2d876694d12a59.mp4"}]}]};
const byId=new Map(items.map(i=>[i.id,i]));
const $=selector=>document.querySelector(selector);
const all=selector=>Array.from(document.querySelectorAll(selector));
const layers=$('#station'),panel=$('#presentation'),stage=$('#stage'),player=$('#player'),box=$('#lightbox');
const poster=$('#poster');
const find=id=>byId.get(id);
const smooth=!matchMedia('(prefers-reduced-motion: reduce)').matches;
const make=(tag,cls,txt)=>{
  const b=document.createElement(tag);
  if(cls)b.className=cls;
  if(txt!=null)b.textContent=txt;
  if(tag==='button')b.type='button';
  return b;
};
function icon(key){
  const ns='http://www.w3.org/2000/svg';
  const svg=document.createElementNS(ns,'svg'),u=document.createElementNS(ns,'use');
  svg.setAttribute('aria-hidden','true');
  u.setAttribute('href','#'+key);svg.append(u);
  return svg;
}
all('svg').forEach(s=>s.setAttribute('aria-hidden','true'));
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const pressed=(b,on)=>b.setAttribute('aria-pressed',on?'true':'false');
const current=(el,on)=>on?el.setAttribute('aria-current','true'):el.removeAttribute('aria-current');
const pad=n=>('0'+n).slice(-2);
const scroll=(dst,center=false,instant=false)=>$(dst).scrollIntoView({block:center?'center':'start',behavior:smooth&&!instant?'smooth':'instant'});
const header=$('.mast'),links=all('nav a');
let pending=false;
function mark(){
  pending=false;
  header.classList.toggle('solid',scrollY>40);
  const edge=header.clientHeight+Math.min(innerHeight*.32,265);
  let selected=-1;
  links.forEach((link,i)=>{if($(link.hash).getBoundingClientRect().top<edge)selected=i});
  if(innerHeight+scrollY>=document.documentElement.scrollHeight-5)selected=links.length-1;
  links.forEach((link,i)=>current(link,i===selected));
}
function paintHeader(){if(!pending){pending=true;requestAnimationFrame(mark)}}
window.addEventListener('scroll',paintHeader,{passive:true});
window.addEventListener('resize',paintHeader);
mark();
function buttons(root,names,run) {
  const list=names.map((name,i)=>{
    const b=make('button',null,name);b.onclick=()=>run(i);
    return b;
  });
  root.replaceChildren(...list);
  return i=>list.forEach((b,j)=>pressed(b,i===j));
}
function toolName(button,key,label){
  button.setAttribute('aria-label',label);button.title=label;button.replaceChildren(icon(key));
}
const setMode=buttons($('#modes'),views.map(v=>v.name),i=>activate(i,0));
let handle=null,loading=false,failed=false,mode=0,shot=0,rendered=-1,dials=[],chooseShot=()=>{};
function phases(phase){
  layers.dataset.phase=phase;
  $('#invite').hidden=phase!=='idle';
  $('#loader').hidden=phase!=='loading';
  $('#model-tools').hidden=phase!=='active';
  $('#motion').hidden=phase!=='active';
  $('#params').hidden=phase!=='active';
  $('#gesture').hidden=phase==='fallback';
  $('#fallback').hidden=phase!=='fallback';
  $('#fallback-photo').hidden=phase!=='fallback';
  poster.hidden=phase==='active';
}
function showStill(m,p){
  const k=views[m].shots[p],pic=find(k.id);
  poster.src=p===0&&m===0?covers['01'][1920]:pic.mini;
  poster.alt=pic.title;
  $('#fallback-photo').onclick=()=>openPicture(pic,views[m].shots.map(s=>find(s.id)));
}
function configure(m,p) {
  mode=m;shot=p;
  const v=views[m];
  setMode(m);
  if(rendered!==mode){
    rendered=mode;
    $('#object-name').textContent=v.title;
    $('#object-note').textContent=v.note;
    $('#stage-code').textContent=v.id;
    chooseShot=buttons($('#views'),v.shots.map(s=>s.name),i=>activate(mode,i));
    $('[data-tool="animate"]').hidden=!v.dials.length;
    $('[data-tool="clip"]').hidden=m>=4;
    $('#params').replaceChildren();
    dials=v.dials.map(([name,id,max,unit],i)=>{
      const lab=make('label',null,name),out=make('output'),input=make('input');
      input.type='range';input.min=0;input.max=1000;input.step=1;input.id='dial-'+i;
      input.setAttribute('aria-label',name);
      input.oninput=()=>handle?.adjust(id,input.valueAsNumber/1000);
      lab.htmlFor=input.id;out.setAttribute('for',input.id);
      lab.append(out,input);$('#params').append(lab);
      return params=>{
        const amount=params[id];
        input.value=Math.round(amount*1000);
        const text=Number((amount*max).toFixed(unit==='%'?0:1))+unit;
        out.textContent=text;input.setAttribute('aria-valuetext',text);
        input.style.setProperty('--p',amount*100+'%');
      };
    });
  }
  chooseShot(p);
}
function change(state){
  if(handle&&(state.mode!==mode||state.shot!==shot))configure(state.mode,state.shot);
  for(const name of ['spin','animate','clip'])pressed($('[data-tool="'+name+'"]'),state[name]);
  for(const sync of dials)sync(state.params);
}
function progress(n){
  $('#percent').value=n+'%';
  $('#progress').value=n;
}
function fallback(){
  handle?.dispose();handle=null;failed=true;loading=false;
  $('#turntable canvas')?.remove();
  phases('fallback');showStill(mode,shot);
}
let startClipped=false;
async function activate(m=mode,p=shot,clip=false) {
  startClipped=clip;
  configure(m,p);
  if(failed){showStill(m,p);return}
  if(handle){handle.select(m,p);if(clip)handle.toggle('clip');return}
  if(loading)return;
  loading=true;phases('loading');progress(0);
  try{
    const module=await import(new URL(viewer,document.baseURI).href);
    const canvas=make('canvas');
    canvas.tabIndex=0;canvas.setAttribute('role','application');
    canvas.setAttribute('aria-label','三维模型。方向键旋转，Shift 加方向键平移，加减号缩放，0 复位。');
    $('#turntable').append(canvas);
    handle=await module.mount(canvas,model,progress,change,fallback);
    if(!canvas.isConnected){handle.dispose();handle=null;return}
    loading=false;handle.select(mode,shot);if(startClipped)handle.toggle('clip');phases('active');
  }catch(e){console.warn('3D unavailable',e.message);fallback()}
}
$('#retry').onclick=()=>{failed=false;activate()};
$('#start').onclick=()=>activate();
$('[data-board]').onclick=e=>{
  e.preventDefault();activate(0,0);scroll('#station',true);
};
$('#enlarge').onclick=()=>{
  if(panel.open){panel.close();return}
  if(!handle&&!failed)activate();
  const container=$('#station-wrap');
  container.style.height=container.offsetHeight+'px';
  panel.append(layers);panel.showModal();
  toolName($('#enlarge'),'close','收起三维展台');
  handle?.resize();$('#enlarge').focus({preventScroll:true});
};
panel.addEventListener('close',()=>{
  const container=$('#station-wrap');
  container.append(layers);container.style.height='';
  toolName($('#enlarge'),'screen','展开三维展台');
  handle?.resize();$('#enlarge').focus({preventScroll:true});
});
for(const b of all('[data-tool]'))b.onclick=()=>{
  const id=b.dataset.tool;
  if(id==='more')handle?.enlarge(1.35);
  else if(id==='less')handle?.enlarge(1/1.35);
  else if(id==='reset')handle?.select(mode,shot);
  else handle?.toggle(id);
};
configure(0,0);phases('idle');
// The browser can eagerly schedule lazy images several screens away.
// Keep a compact overview for the section and load both 6K pictures together
// as the comparison itself approaches the screen.
const cut=$('#cut'),marks=all('[data-cut]');
function detail(){
  for(const image of all('.xray img[data-detail]')){
    image.fetchPriority='auto';
    image.src=image.dataset.detail;
    delete image.dataset.detail;
  }
}
if('IntersectionObserver' in window){
  const inView=new IntersectionObserver(entries=>{
    if(entries.some(row=>row.isIntersecting)){inView.disconnect();detail()}
  },{rootMargin:'88px 0px'});
  inView.observe($('.xray .whole'));
  cut.addEventListener('focus',detail,{once:true});
}else detail();
function reveal(n) {
  cut.value=n;
  $('.xray').style.setProperty('--split',(n*.1).toFixed(1)+'%');
  const h=Number(n)*.128-3.5,z=h.toFixed(3);
  const plane=$('#plane');
  const along=h>=0&&h<=121;
  plane.href=sections.url+(along?'#Z='+z:'');
  plane.querySelector('small').textContent=along?z+' m':'';
  plane.querySelector('span').textContent=along?'查看此处横剖':'横剖工具';
  cut.setAttribute('aria-valuetext','纵剖展开 '+Math.round(n/10)+'%'+(along?'，距底部 '+z+' 米':''));
  for(const el of marks) pressed(el,+el.dataset.cut===+n);
}
for(const el of marks)el.onclick=()=>reveal(el.dataset.cut);
cut.oninput=()=>reveal(cut.valueAsNumber);reveal(cut.value);
// Playback is entirely opt-in. Linked scenes and quality changes seek the real MP4.
let movieIndex=0,chosen=0,activeCue=-1,preference=720,sourceSet=false;
if(innerWidth>780&&!navigator.connection?.saveData)preference=1080;
let info=films[0],stamp=0;
const playButton=$('#clapper'),quality=$('#quality'),hint=$('#play-note');
const nav=$('#chapters');
let auto=true,feed=null,compatibility=false;
const useAuto=()=>!!(info.fast&&auto&&showStream.supported(info.fast));
function releaseFeed(){if(feed){feed.close();feed=null}}
function showQuality(){
  const opt=quality.querySelector('option[value="auto"]');
  if(opt)opt.textContent=sourceSet&&useAuto()&&player.videoHeight?'自动 · '+player.videoHeight+'p':'自动';
}
player.addEventListener('resize',showQuality);
const clock=t=>pad(Math.floor(t/60))+':'+pad(Math.floor(t)%60);
const filmTabs=buttons($('#reels'),films.map(v=>v.tag),i=>{if(i!==movieIndex)pickFilm(i)});
all('#reels button').forEach((b,i)=>b.prepend(make('small',null,clock(films[i].seconds))));
// Connect the cut currently on screen with its model. The portrait and
// both sides of the recovery sequence share the same 30 fps frame numbers.
const enter=$('#inspect-scene'),closeView=$('#inspect-pin'),frameLabel=$('#inspect-time');
const liftOff=['发射台与塔架','#launch=1'];
const catchView=['双臂承托','#return=159'];
const routes=[
  ['整箭',0,0], ['隔热瓦分层',5,0], ['前襟翼拆解','E05'], ['纵剖',0,0,true],
  ['猛禽发动机拆解','E01'], ['动力段拆解','E04'], liftOff, ['两级分离',0,2],
  ['飞船防热面',1,1], ['助推器返场','#return=1'], catchView
];
const structure=[
  routes[0],['飞船',1,0],routes[2],routes[8],['翼根',1,2],routes[1],['背面卡槽',5,2],
  routes[3],routes[3],routes[3],routes[7],['飞船动力段','E03'],['热分离环拆解','E08'],
  ['栅格舵拆解','E07'],routes[5],routes[5],['两型猛禽',4,0],['动力头',4,3],routes[0]
];
let selectedRoute;
function linkFrame(sec,cue){
  const targetTime=movieIndex===2?sec:movieIndex===0&&sec>=102.5&&sec<110.5?sec-102.5:null;
  const f=targetTime===null?0:clamp(1+Math.floor(targetTime*30+.0001),1,240);
  // Route 0 is the full stack. The public film starts with the tile at route 1.
  let v=movieIndex===1?structure[cue]:routes[movieIndex===0?cue+1:cue];
  if(movieIndex===0){
    if(sec>=0&&sec<2.5)v=structure[6];
    if(sec>=10&&sec<13.5)v=routes[8];
    if(sec>=22.5&&sec<25)v=structure[1];
    if(sec>=34&&sec<39.5)v=routes[7];
    if(sec>=50&&sec<53.5)v=structure[16];
    if(sec>=60&&sec<65)v=['桌面星舰装配','kit'];
    if(sec>=65&&sec<70)v=routes[0];
    if(sec>=85&&sec<87.5)v=structure[11];
    if(sec>=87.5&&sec<90)v=routes[8];
    if(sec>=114.5)v=routes[0];
  }
  closeView.hidden=!f;frameLabel.hidden=!f;
  if(f){
    frameLabel.textContent='F'+String(f).padStart(3,'0');
    closeView.href=starbase.url+'#pin='+f;
    v=['回收全景','#return='+f];
  }
  if(!v)return;
  if(enter.firstElementChild.textContent!==v[0])enter.firstElementChild.textContent=v[0];
  selectedRoute=typeof v[1]==='number'?v.slice(1):null;
  enter.href=selectedRoute?'#model':v[1]==='kit'?kit.url:v[1][0]==='#'?starbase.url+v[1]:workshop+'#'+v[1];
}
function handleJump(e){
  player.pause();
  updateChapters(true);
  if(e.currentTarget===enter&&selectedRoute){
    e.preventDefault();
    activate(...selectedRoute);scroll('#station',true);
  }else if(!e.ctrlKey&&!e.metaKey&&!e.shiftKey&&!e.altKey&&sourceSet){
    history.replaceState({film:movieIndex,at:player.currentTime},'');
  }
}
enter.addEventListener('click',handleJump);
closeView.addEventListener('click',handleJump);
function resumeFilm(){
  const {film:i,at:t}=history.state||{};
  if(!films[i]||!Number.isFinite(t)||t<0||t>films[i].seconds)return;
  history.replaceState(null,'');
  if(!sourceSet){pickFilm(i);playAt(t,true)}
  scroll('.screening',true,true);
}
function updateChapters(force=false){
  let t=sourceSet?player.currentTime:0;
  $('#running').textContent=clock(t)+' / '+clock(info.seconds);
  let currentCue=0;
  for(let i=0;i<info.chapters.length;i++)if(t+.005>=info.chapters[i][0])currentCue=i;
  linkFrame(t,currentCue);
  if(currentCue===activeCue&&!force)return;
  activeCue=currentCue;
  for(const [i,b] of Array.from(nav.children).entries())current(b,i===activeCue);
  const active=nav.children[currentCue];
  if(active){
    const y=active.getBoundingClientRect().top-nav.getBoundingClientRect().top;
    if(y<0||y+active.clientHeight>nav.clientHeight)nav.scrollTop+=y-nav.clientHeight*.45;
  }
}
function pickFilm(i){
  stamp++;sourceSet=false;player.pause();releaseFeed();compatibility=false;
  filmTabs(i);
  player.removeAttribute('src');player.replaceChildren();player.load();
  movieIndex=i;info=films[i];
  chosen=info.tracks.findIndex(s=>s.q===preference);if(chosen<0)chosen=0;
  quality.replaceChildren(...info.tracks.map((s,index)=>new Option(s.q+'p',index,false,index===chosen)));
  if(showStream.supported(info.fast)){
    quality.prepend(new Option('自动','auto'));
    quality.value=auto?'auto':String(chosen);
  }
  const pic=covers[info.poster];
  const p=playButton.querySelector('img');
  p.srcset=Object.entries(pic).map(([w,src])=>src+' '+w+'w').join(', ');
  p.src=pic[960];p.alt=info.alt;
  player.poster=pic[960];playButton.hidden=false;
  player.setAttribute('aria-label',info.title);
  playButton.setAttribute('aria-label','播放《'+info.title+'》');
  $('#film-title').textContent=info.title;
  $('#blurb').textContent=info.note;
  nav.replaceChildren();
  for(const [start,name] of info.chapters) {
    const button=make('button');
    const label=movieIndex===2?'F'+String(Math.round(start*30)+1).padStart(3,'0'):clock(start)+(start%1===.5?'.5':'');
    button.append(make('small',null,label),name,icon('play'));
    button.onclick=()=>playAt(start,movieIndex===2);
    nav.append(button);
  }
  nav.scrollTop=0;hint.hidden=true;updateChapters(true);
}
// Reuse one local subtitle URL across quality switches. The browser releases
// it with the page. Keep the external track for browsers without blob support.
let featureCaptions;
function recover(){
  if(!sourceSet||compatibility||!useAuto())return;
  const position=player.currentTime||0,paused=player.paused;
  compatibility=true;
  releaseFeed();playAt(position,paused);
}
function setSource(sec){
  const adaptive=useAuto()&&!compatibility;
  const video=info.tracks[compatibility&&useAuto()?0:chosen];
  if(adaptive&&feed&&!feed.hls){feed.aim(sec);return}
  if(!adaptive&&player.getAttribute('src')===video.src)return;
  const subtitles=sourceSet&&player.textTracks.length?player.textTracks[0].mode==='showing':movieIndex===1;
  releaseFeed();player.replaceChildren();player.removeAttribute('src');
  if(adaptive){
    try{feed=showStream.attach(player,info.fast,sec,recover)}
    catch(_){compatibility=true;player.src=info.tracks[0].src}
  }else if(video.q===2160){
    feed=window.openCinemaStream(player,video.src,sec,()=>{
      if(!feed?.hls)return;
      quality.value=String(info.tracks.findIndex(d=>d.q===1080));
      quality.onchange()
    });
    feed.hls=true;
  }else player.src=video.src;
  if(info.vtt){
    const track=make('track');track.kind='subtitles';track.label='简体中文';track.srclang='zh-CN';
    const fallback=info.vtt;
    track.default=subtitles;
    if(info.inlineVtt&&typeof URL.createObjectURL==='function'){
      featureCaptions??=URL.createObjectURL(new Blob([info.inlineVtt],{type:'text/vtt'}));
      track.src=featureCaptions;
      track.addEventListener('error',()=>{
        if(track.parentNode===player)track.src=fallback;
      },{once:true});
    }else track.src=fallback;
    player.append(track);
    track.track.mode=subtitles?'showing':'disabled';
  }
  if(!feed)player.load();sourceSet=true;showQuality();
}
function playAt(sec=0,pause=false){
  const seq=++stamp;hint.hidden=true;
  playButton.hidden=true;handle?.pause();
  setSource(sec);
  if(sec>0||player.readyState>0){
    const seek=()=>{if(seq===stamp)player.currentTime=sec+(movieIndex===2?.003:.001)};
    if(player.readyState>=1)seek();
    else player.addEventListener('loadedmetadata',seek,{once:true});
  }
  if(pause)player.pause();
  else player.play().catch(e=>{
    if(seq===stamp&&e.name!=='AbortError'){
      hint.textContent='可点播放器的播放键继续，或切换清晰度重试。';hint.hidden=false;
    }
  });
}
player.addEventListener('play',()=>{playButton.hidden=true;hint.hidden=true;handle?.pause()});
player.addEventListener('waiting',()=>{
  if(feed&&player.currentTime>.1&&!player.paused&&!player.seeking)feed.starving();
});
player.addEventListener('error',()=>{
  if(!sourceSet)return;
  if(feed&&useAuto()&&!compatibility){recover();return}
  hint.textContent='暂时无法播放，请更换清晰度或重新打开影片。';hint.hidden=false;playButton.hidden=false;
});
player.addEventListener('timeupdate',()=>updateChapters());
player.addEventListener('pause',()=>updateChapters(true));
player.addEventListener('seeked',()=>updateChapters(true));
quality.onchange=()=>{
  if(info.fast)auto=quality.value==='auto';
  compatibility=false;
  if(quality.value!=='auto'){chosen=Number(quality.value);preference=info.tracks[chosen].q}
  showQuality();
  if(sourceSet)playAt(player.currentTime,player.paused);
};
playButton.onclick=()=>playAt(0);
for(const a of all('[data-watch]'))a.onclick=e=>{
  e.preventDefault();pickFilm(Number(a.dataset.watch));playAt();scroll('.screening',true);
};
pickFilm(0);
window.addEventListener('pagehide',()=>player.pause());
const favorites=['H01','12','H02','05','E04','H06','17','F01','H12','29','P07','N01'];
const topics={best:'精选',main:'星舰',flight:'飞行',pad:'发射场',parts:'拆解',desk:'桌面版',plate:'正投影'};
const albums=Object.keys(topics).map(key=>key==='best'?favorites.map(find):items.filter(pic=>pic.group===key));
// Reserve the grid layout but wait to request each print until its row
// approaches the viewport. A link to the cinema should load the movie first.
const prints='IntersectionObserver' in window?new IntersectionObserver(rows=>{
  for(const {isIntersecting,target} of rows)if(isIntersecting){
    prints.unobserve(target);
    if(target.isConnected&&target.dataset.print){
      target.src=target.dataset.print;
      delete target.dataset.print;
    }
  }
},{rootMargin:'164px 0px'}):null;
let album=0,limit=0;
const choices=buttons($('#albums'),Object.values(topics),i=>drawAlbum(i));
all('#albums button').forEach((b,i)=>b.append(make('small',null,albums[i].length)));
function addSheet(){
  const list=albums[album];
  const end=Math.min(limit+12,list.length);
  for(const pic of list.slice(limit,end)){
    const thumb=make('span','thumb'),im=make('img');
    im.alt='';im.loading='lazy';im.decoding='async';im.width=pic.w;im.height=pic.h;
    if(prints){im.dataset.print=pic.mini;prints.observe(im)}
    else im.src=pic.mini;
    thumb.append(im);
    const tag=make('span','tag');tag.append(make('i',null,pic.id),pic.title,icon('zoom'));
    const tile=make('button','print '+pic.group+(pic.w/pic.h>4?' spread':''));
    tile.setAttribute('aria-haspopup','dialog');
    tile.append(thumb,tag);tile.onclick=()=>openPicture(pic,list);
    $('#prints').append(tile);
  }
  limit=end;$('#loadmore').hidden=end>=list.length;
  $('#count').textContent=pad(end)+' / '+pad(list.length);
}
function drawAlbum(i){
  prints?.disconnect();choices(i);album=i;limit=0;$('#prints').dataset.current=Object.keys(topics)[i];$('#prints').replaceChildren();addSheet();
}
drawAlbum(0);
$('#loadmore').onclick=()=>{
  const idx=limit;
  addSheet();$('#prints').children[idx]?.focus({preventScroll:true});
  $('#prints').children[idx]?.scrollIntoView({block:'nearest',behavior:smooth?'smooth':'auto'});
};
// A single native dialog handles swiping, wheel zoom, touch pinch and keyboard review.
const img=$('#picture'),surface=$('#paper'),note=$('#progress-text'),scale=$('#scale');
let list=[],index=0,picture=null,z=1,fit=1,x=0,y=0,px=1,py=1,token=0;
function constrain(){
  const w=surface.clientWidth,h=surface.clientHeight;
  const bx=Math.max(0,(px*fit*z-w)*.5),by=Math.max(0,(py*fit*z-h)*.5);
  x=clamp(x,-bx,bx);y=clamp(y,-by,by);
  const sw=px*fit*z,sh=py*fit*z;
  img.style.width=sw+'px';img.style.height=sh+'px';
  img.style.transform='translate3d('+(x-sw*.5)+'px,'+(y-sh*.5)+'px,0)';
  surface.classList.toggle('zoomed',z>1.01);
  scale.textContent=Math.round(100*fit*z)+'%';
  $('#picture-less').disabled=z<=1;$('#picture-more').disabled=z>=Math.max(7,1/fit);
}
function fitPhoto(){
  fit=Math.min(1,surface.clientWidth/px,surface.clientHeight/py);
  x=y=0;z=1;constrain();
}
function enlargePhoto(next,ox=0,oy=0) {
  const old=z;z=clamp(next,1,Math.max(7,1/fit));
  x=ox+(x-ox)*z/old;y=oy+(y-oy)*z/old;constrain();
}
function openPicture(row,set){
  list=set;index=list.indexOf(row);picture=row;
  handle?.pause();player.pause();
  if(!box.open)box.showModal();
  $('#photo-title').textContent=row.title;$('#photo-number').textContent=row.id;
  $('#photo-index').textContent=pad(index+1)+' / '+pad(set.length);
  const detail=row.group==='parts',isPad=row.group==='pad'||row.id==='43'||row.id==='44',desk=row.group==='desk';
  const target=shotFor(row.id);
  const link=$('#to-model');
  link.replaceChildren(detail?'查看拆解':desk?'桌面装配':isPad?'走进发射场':'在三维中看',icon('cube'));
  link.hidden=!target&&!detail&&!isPad&&!desk;
  link.onclick=()=>{
    if(detail){location.href=workshop+'#'+row.id;return}
    if(desk){
      const entry=['','#stack','#back','#part=01','#part=03','#part=06','#part=05','#part=11','#fit'];
      location.href=kit.url+entry[Number(row.id.slice(1))-1];return;
    }
    if(isPad){
      const mark=row.id==='R03'||row.id==='43'?'pin=132':row.id==='44'?'plate=A06':'plate='+row.id;
      location.href=starbase.url+'#'+mark;return;
    }
    box.close();activate(...target);scroll('#station',true);
  };
  $('#paper-color').hidden=row.group!=='plate';
  surface.classList.toggle('white',row.group==='plate');
  px=row.w;py=row.h;
  const id=++token;
  img.src=row.mini;img.alt=row.title;fitPhoto();
  note.textContent='载入大图…';
  const preload=new Image();
  preload.onload=()=>{
    if(id!==token||!box.open)return;
    img.src=preload.src;
    px=preload.naturalWidth;py=preload.naturalHeight;
    fit=Math.min(1,surface.clientWidth/px,surface.clientHeight/py);
    constrain();note.textContent='';
  };
  preload.onerror=()=>{if(id===token)note.textContent='大图载入失败，显示预览'};
  preload.src=row.large;
}
const advance=n=>openPicture(list[(index+n+list.length)%list.length],list);
for(const b of all('[data-plate]'))b.onclick=()=>{
  const r=find(b.dataset.plate);
  openPicture(r,items.filter(i=>i.group===r.group));
};
$('#hide-picture').onclick=()=>box.close();
$('#paper-color').onclick=()=>surface.classList.toggle('white');
$('#picture-more').onclick=()=>enlargePhoto(z*1.45);
$('#picture-less').onclick=()=>enlargePhoto(z/1.45);
scale.onclick=()=>enlargePhoto(z===1?Math.max(1.5,1/fit):1);
$('#prev').onclick=()=>advance(-1);
$('#next-picture').onclick=()=>advance(1);
box.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.key==='ArrowRight')advance(1);
  else if(e.key==='ArrowLeft')advance(-1);
  else if(e.key==='+'||e.key==='=')enlargePhoto(z*1.35);
  else if(e.key==='-')enlargePhoto(z/1.35);
  else if(e.key==='0')fitPhoto();
  else return;
  e.preventDefault();
});
function mouse(e){
  const b=surface.getBoundingClientRect();
  return {x:e.clientX-b.x-b.width*.5,y:e.clientY-b.y-b.height*.5};
}
surface.addEventListener('wheel',e=>{
  e.preventDefault();const m=mouse(e);
  enlargePhoto(z*Math.exp(clamp(-e.deltaY*(e.deltaMode?.04:.002),-.46,.46)),m.x,m.y);
},{passive:false});
const points=new Map();let start=null,lastTap=null;
function fingers(){
  const [a,b]=points.values();
  return {x:(a.x+b.x)*.5,y:(a.y+b.y)*.5,d:Math.max(.001,Math.hypot(b.x-a.x,b.y-a.y))};
}
surface.onpointerdown=e=>{
  if(e.button!==0)return;
  surface.setPointerCapture(e.pointerId);
  points.set(e.pointerId,mouse(e));start=points.size===1?mouse(e):null;
};
surface.onpointermove=e=>{
  const a=points.get(e.pointerId);
  if(!a)return;
  const pre=points.size===2?fingers():null,m=mouse(e);
  points.set(e.pointerId,m);
  if(pre){
    const now=fingers();
    enlargePhoto(z*now.d/pre.d,pre.x,pre.y);
    x+=now.x-pre.x;y+=now.y-pre.y;constrain();
  }else if(points.size===1&&z>1){
    x+=m.x-a.x;y+=m.y-a.y;constrain();
  }
};
function release(e){
  if(!points.delete(e.pointerId))return;
  const a=start,m=mouse(e);start=null;
  if(!a||e.type!=='pointerup')return;
  const dx=m.x-a.x,dy=m.y-a.y;
  if(z<=1&&Math.abs(dx)>50&&Math.abs(dx)>1.5*Math.abs(dy)){advance(dx<0?1:-1);return}
  if(Math.hypot(dx,dy)>6)return;
  if(e.pointerType==='mouse'||lastTap&&e.timeStamp-lastTap.t<365&&Math.hypot(lastTap.x-m.x,lastTap.y-m.y)<22){
    enlargePhoto(z>1.01?1:Math.max(2.2,1/fit),m.x,m.y);lastTap=null;
  }else lastTap={...m,t:e.timeStamp};
}
for(const type of ['pointerup','lostpointercapture','pointercancel'])surface.addEventListener(type,release);
box.addEventListener('close',()=>{++token;points.clear();lastTap=null;img.removeAttribute('src')});
new ResizeObserver(()=>{if(box.open)fitPhoto()}).observe(surface);
const direct={'#desktop':kit.url,'#catch':starbase.url+'#pin=132','#launch':starbase.url+'#launch=1','#sections':sections.url};
if(direct[location.hash])location.replace(direct[location.hash]);
if(location.hash==='#explore'){scroll('#station',true,true);activate(0,0)}
if(location.hash==='#return'){pickFilm(2);scroll('#film',false,true)}
if(location.hash==='#film')scroll('#film',false,true);
if(performance.getEntriesByType('navigation')[0]?.type==='back_forward')resumeFilm();
window.addEventListener('pageshow',e=>{if(e.persisted)resumeFilm()});
// Defer even the thumbnail requests until the row approaches the viewport.
const showBenchRow=()=>all('#parts img[data-preview]').forEach(img=>{
  img.src=img.dataset.preview;
  delete img.dataset.preview;
});
if('IntersectionObserver' in window){
  const near=new IntersectionObserver(entries=>{
    if(entries.some(entry=>entry.isIntersecting)){
      near.disconnect();
      showBenchRow();
    }
  },{rootMargin:'90px'});
  near.observe($('#parts'));
}else showBenchRow();
