"""Teacher-authored HSK 1 self-study enrichments (NOT original textbook text).

Chinese examples, Vietnamese explanations, practice prompts and collocations are
explicitly marked supplementary; original scans are the primary source.
"""
from __future__ import annotations

# For every cited vocabulary word: collocation (hanzi / pinyin / Vietnamese),
# example (hanzi / pinyin / Vietnamese), and optional Sino-Vietnamese reading.
# These are supplemental teaching examples, not quotations from the book.
VOCAB = {
'你好':('你好！','nǐ hǎo','xin chào','你好，老师！','Nǐ hǎo, lǎoshī!','Em chào thầy/cô!','nhĩ hảo'),
'大家':('大家好','dàjiā hǎo','chào mọi người','大家好，我是小明。','Dàjiā hǎo, wǒ shì Xiǎomíng.','Chào mọi người, tôi là Tiểu Minh.','đại gia'),
'好':('好朋友','hǎo péngyou','bạn tốt','老师很好。','Lǎoshī hěn hǎo.','Thầy/cô rất tốt.','hảo'),
'学生':('中国学生','Zhōngguó xuésheng','học sinh Trung Quốc','我是学生。','Wǒ shì xuésheng.','Tôi là học sinh.','học sinh'),
'们':('我们','wǒmen','chúng tôi','你们好！','Nǐmen hǎo!','Chào các bạn!','môn'),
'老师':('王老师','Wáng lǎoshī','thầy/cô Vương','老师，您好！','Lǎoshī, nín hǎo!','Em chào thầy/cô!','lão sư'),
'您':('您好','nín hǎo','xin chào (kính trọng)','老师，您好吗？','Lǎoshī, nín hǎo ma?','Thưa thầy/cô, thầy/cô khỏe không ạ?','nhài'),
'你们':('你们好','nǐmen hǎo','chào các bạn','你们是学生吗？','Nǐmen shì xuésheng ma?','Các bạn là học sinh phải không?','nhĩ môn'),
'谢谢':('谢谢老师','xièxie lǎoshī','cảm ơn thầy/cô','谢谢你！','Xièxie nǐ!','Cảm ơn bạn!','tạ tạ'),
'不客气':('不用客气','bú yòng kèqi','đừng khách sáo','谢谢！——不客气！','Xièxie! — Bú kèqi!','Cảm ơn! — Không có gì!','bất khách khí'),
'同学':('同学们','tóngxuémen','các bạn học','他是我的同学。','Tā shì wǒ de tóngxué.','Anh ấy là bạn học của tôi.','đồng học'),
'再见':('明天见','míngtiān jiàn','mai gặp lại','老师，再见！','Lǎoshī, zàijiàn!','Tạm biệt thầy/cô!','tái kiến'),
'请问':('请问一下','qǐngwèn yíxià','xin phép hỏi một chút','请问，你叫什么名字？','Qǐngwèn, nǐ jiào shénme míngzi?','Xin hỏi, bạn tên là gì?','thỉnh vấn'),
'你':('你的名字','nǐ de míngzi','tên của bạn','你叫什么名字？','Nǐ jiào shénme míngzi?','Bạn tên là gì?','nhĩ'),
'叫':('叫李文','jiào Lǐ Wén','tên là Lý Văn','我叫李文。','Wǒ jiào Lǐ Wén.','Tôi tên là Lý Văn.','khiếu'),
'什么':('什么名字','shénme míngzi','tên gì','这是什么？','Zhè shì shénme?','Đây là cái gì?','thậm ma'),
'名字':('你的名字','nǐ de míngzi','tên của bạn','我的名字叫安娜。','Wǒ de míngzi jiào Ānnà.','Tên của tôi là Anna.','danh tự'),
'我':('我的书','wǒ de shū','sách của tôi','我是越南人。','Wǒ shì Yuènán rén.','Tôi là người Việt Nam.','ngã'),
'是':('是老师','shì lǎoshī','là giáo viên','她是老师。','Tā shì lǎoshī.','Cô ấy là giáo viên.','thị'),
'中国':('中国人','Zhōngguó rén','người Trung Quốc','我喜欢中国。','Wǒ xǐhuan Zhōngguó.','Tôi thích Trung Quốc.','Trung Quốc'),
'人':('越南人','Yuènán rén','người Việt Nam','我是越南人。','Wǒ shì Yuènán rén.','Tôi là người Việt Nam.','nhân'),
'法国':('法国人','Fǎguó rén','người Pháp','她是法国人。','Tā shì Fǎguó rén.','Cô ấy là người Pháp.','Pháp Quốc'),
'她':('她的书','tā de shū','sách của cô ấy','她是我的朋友。','Tā shì wǒ de péngyou.','Cô ấy là bạn tôi.','tha'),
'忙':('很忙','hěn máng','rất bận','我今天很忙。','Wǒ jīntiān hěn máng.','Hôm nay tôi rất bận.','mang'),
'多少':('多少人','duōshao rén','bao nhiêu người','你有多少本书？','Nǐ yǒu duōshao běn shū?','Bạn có bao nhiêu quyển sách?','đa thiểu'),
'个':('一个人','yí ge rén','một người','我有两个孩子。','Wǒ yǒu liǎng ge háizi.','Tôi có hai đứa con.','cá'),
'有':('有时间','yǒu shíjiān','có thời gian','我有一本书。','Wǒ yǒu yì běn shū.','Tôi có một quyển sách.','hữu'),
'今天':('今天晚上','jīntiān wǎnshang','tối nay','今天我休息。','Jīntiān wǒ xiūxi.','Hôm nay tôi nghỉ.','kim thiên'),
'号':('三号','sān hào','ngày mùng ba','今天是五号。','Jīntiān shì wǔ hào.','Hôm nay là ngày mùng năm.','hiệu'),
'星期':('星期一','xīngqī yī','thứ Hai','今天星期几？','Jīntiān xīngqī jǐ?','Hôm nay là thứ mấy?','tinh kỳ'),
'星期日':('星期日休息','xīngqīrì xiūxi','nghỉ ngày Chủ nhật','星期日我不工作。','Xīngqīrì wǒ bù gōngzuò.','Chủ nhật tôi không làm việc.','tinh kỳ nhật'),
'休息':('休息一下','xiūxi yíxià','nghỉ một lát','我想休息一下。','Wǒ xiǎng xiūxi yíxià.','Tôi muốn nghỉ một chút.','hưu tức'),
'几':('几点','jǐ diǎn','mấy giờ','现在几点？','Xiànzài jǐ diǎn?','Bây giờ mấy giờ?','kỷ'),
'手机':('手机号码','shǒujī hàomǎ','số điện thoại di động','这是我的手机。','Zhè shì wǒ de shǒujī.','Đây là điện thoại của tôi.','thủ cơ'),
'号码':('电话号码','diànhuà hàomǎ','số điện thoại','你的号码是多少？','Nǐ de hàomǎ shì duōshao?','Số của bạn là bao nhiêu?','hiệu mã'),
'现在':('现在几点','xiànzài jǐ diǎn','bây giờ mấy giờ','现在是六点。','Xiànzài shì liù diǎn.','Bây giờ là sáu giờ.','hiện tại'),
'点':('六点半','liù diǎn bàn','sáu giờ rưỡi','我八点上课。','Wǒ bā diǎn shàngkè.','Tôi vào học lúc tám giờ.','điểm'),
'早上':('早上好','zǎoshang hǎo','chào buổi sáng','我早上七点起床。','Wǒ zǎoshang qī diǎn qǐchuáng.','Buổi sáng tôi dậy lúc bảy giờ.','tảo thượng'),
'上午':('今天上午','jīntiān shàngwǔ','sáng nay','上午我在学校。','Shàngwǔ wǒ zài xuéxiào.','Buổi sáng tôi ở trường.','thượng ngọ'),
'下午':('下午三点','xiàwǔ sān diǎn','ba giờ chiều','下午我们见。','Xiàwǔ wǒmen jiàn.','Chiều chúng ta gặp nhau nhé.','hạ ngọ'),
'见':('明天见','míngtiān jiàn','mai gặp','我们明天见。','Wǒmen míngtiān jiàn.','Chúng ta gặp nhau ngày mai.','kiến'),
'房间':('我的房间','wǒ de fángjiān','phòng của tôi','这个房间很大。','Zhège fángjiān hěn dà.','Căn phòng này rất lớn.','phòng gian'),
'外':('门外','mén wài','ngoài cửa','他在门外。','Tā zài mén wài.','Anh ấy ở ngoài cửa.','ngoại'),
'小猫':('一只小猫','yì zhī xiǎomāo','một chú mèo con','小猫在桌子下。','Xiǎomāo zài zhuōzi xià.','Mèo con ở dưới bàn.','tiểu miêu'),
'桌子':('桌子上','zhuōzi shàng','trên bàn','书在桌子上。','Shū zài zhuōzi shàng.','Sách ở trên bàn.','trác tử'),
'下':('桌子下','zhuōzi xià','dưới bàn','猫在桌子下。','Māo zài zhuōzi xià.','Con mèo ở dưới bàn.','hạ'),
'漂亮':('很漂亮','hěn piàoliang','rất đẹp','这件衣服很漂亮。','Zhè jiàn yīfu hěn piàoliang.','Bộ quần áo này rất đẹp.','phiêu lượng'),
'学校':('我的学校','wǒ de xuéxiào','trường của tôi','我在学校学习。','Wǒ zài xuéxiào xuéxí.','Tôi học ở trường.','học hiệu'),
'前边':('学校前边','xuéxiào qiánbian','phía trước trường','银行在学校前边。','Yínháng zài xuéxiào qiánbian.','Ngân hàng ở phía trước trường.','tiền biên'),
'电影院':('去电影院','qù diànyǐngyuàn','đi rạp chiếu phim','我想去电影院。','Wǒ xiǎng qù diànyǐngyuàn.','Tôi muốn đi rạp chiếu phim.','điện ảnh viện'),
'晚上':('今天晚上','jīntiān wǎnshang','tối nay','晚上我看书。','Wǎnshang wǒ kàn shū.','Buổi tối tôi đọc sách.','vãn thượng'),
'看':('看电影','kàn diànyǐng','xem phim','周末我们看电影。','Zhōumò wǒmen kàn diànyǐng.','Cuối tuần chúng tôi xem phim.','khán'),
'外边':('在外边','zài wàibian','ở bên ngoài','外边很冷。','Wàibian hěn lěng.','Bên ngoài rất lạnh.','ngoại biên'),
'杯子':('一个杯子','yí ge bēizi','một cái cốc','杯子在桌子上。','Bēizi zài zhuōzi shàng.','Cái cốc ở trên bàn.','bôi tử'),
'钱':('多少钱','duōshao qián','bao nhiêu tiền','我没有钱。','Wǒ méiyǒu qián.','Tôi không có tiền.','tiền'),
'多少钱':('这多少钱','zhè duōshao qián','cái này giá bao nhiêu','苹果多少钱？','Píngguǒ duōshao qián?','Táo giá bao nhiêu?','đa thiểu tiền'),
'块':('十块钱','shí kuài qián','mười tệ','这本书二十块。','Zhè běn shū èrshí kuài.','Quyển sách này hai mươi tệ.','khối'),
'这边':('在这边','zài zhèbian','ở phía này','请来这边。','Qǐng lái zhèbian.','Mời qua phía này.','giá biên'),
'那些':('那些书','nàxiē shū','những quyển sách kia','那些苹果很便宜。','Nàxiē píngguǒ hěn piányi.','Những quả táo kia rất rẻ.','na ta'),
'饭店':('一家饭店','yì jiā fàndiàn','một nhà hàng','这家饭店很好。','Zhè jiā fàndiàn hěn hǎo.','Nhà hàng này rất tốt.','phạn điếm'),
'时候':('什么时候','shénme shíhou','khi nào','你什么时候来？','Nǐ shénme shíhou lái?','Khi nào bạn đến?','thời hậu'),
'找':('找老师','zhǎo lǎoshī','tìm giáo viên','我找王老师。','Wǒ zhǎo Wáng lǎoshī.','Tôi tìm cô Vương.','trảo'),
'超市':('去超市','qù chāoshì','đi siêu thị','我们去超市买东西。','Wǒmen qù chāoshì mǎi dōngxi.','Chúng tôi đến siêu thị mua đồ.','siêu thị'),
'开车':('开车上班','kāichē shàngbān','lái xe đi làm','爸爸每天开车上班。','Bàba měitiān kāichē shàngbān.','Bố mỗi ngày lái xe đi làm.','khai xa'),
'车':('坐车','zuò chē','đi xe','这辆车很好。','Zhè liàng chē hěn hǎo.','Chiếc xe này rất tốt.','xa'),
'昨天':('昨天晚上','zuótiān wǎnshang','tối hôm qua','昨天下雪了。','Zuótiān xià xuě le.','Hôm qua trời đổ tuyết.','tạc thiên'),
'下雪':('开始下雪','kāishǐ xià xuě','bắt đầu có tuyết','外边下雪了。','Wàibian xià xuě le.','Ngoài trời có tuyết rồi.','hạ tuyết'),
'天气':('今天天气','jīntiān tiānqì','thời tiết hôm nay','今天天气很好。','Jīntiān tiānqì hěn hǎo.','Hôm nay thời tiết rất đẹp.','thiên khí'),
'冷':('很冷','hěn lěng','rất lạnh','今天太冷了！','Jīntiān tài lěng le!','Hôm nay lạnh quá!','lãnh'),
'风':('刮风','guā fēng','có gió','今天风很大。','Jīntiān fēng hěn dà.','Hôm nay gió rất to.','phong'),
'大':('很大','hěn dà','rất lớn','这所学校很大。','Zhè suǒ xuéxiào hěn dà.','Trường này rất lớn.','đại'),
'可以':('可以进来','kěyǐ jìnlái','có thể đi vào','我可以进来吗？','Wǒ kěyǐ jìnlái ma?','Tôi có thể vào không?','khả dĩ'),
'问':('问老师','wèn lǎoshī','hỏi giáo viên','我想问一个问题。','Wǒ xiǎng wèn yí ge wèntí.','Tôi muốn hỏi một câu.','vấn'),
'问题':('一个问题','yí ge wèntí','một câu hỏi','这个问题不难。','Zhège wèntí bù nán.','Câu hỏi này không khó.','vấn đề'),
'小店':('一家小店','yì jiā xiǎodiàn','một cửa tiệm nhỏ','学校旁边有一家小店。','Xuéxiào pángbiān yǒu yì jiā xiǎodiàn.','Bên cạnh trường có một tiệm nhỏ.','tiểu điếm'),
'电话':('打电话','dǎ diànhuà','gọi điện thoại','我要给妈妈打电话。','Wǒ yào gěi māma dǎ diànhuà.','Tôi muốn gọi điện cho mẹ.','điện thoại'),
'火车':('坐火车','zuò huǒchē','đi tàu hỏa','我坐火车去北京。','Wǒ zuò huǒchē qù Běijīng.','Tôi đi Bắc Kinh bằng tàu hỏa.','hỏa xa'),
'电影':('看电影','kàn diànyǐng','xem phim','昨天我看了一个电影。','Zuótiān wǒ kàn le yí ge diànyǐng.','Hôm qua tôi đã xem một bộ phim.','điện ảnh'),
'看见':('看见老师','kànjiàn lǎoshī','nhìn thấy giáo viên','我看见他了。','Wǒ kànjiàn tā le.','Tôi đã nhìn thấy anh ấy.','khán kiến'),
'中午':('今天中午','jīntiān zhōngwǔ','trưa nay','中午我们一起吃饭。','Zhōngwǔ wǒmen yìqǐ chīfàn.','Trưa chúng tôi ăn cùng nhau.','trung ngọ'),
'看书':('喜欢看书','xǐhuan kàn shū','thích đọc sách','晚上我在家看书。','Wǎnshang wǒ zài jiā kàn shū.','Tối tôi đọc sách ở nhà.','khán thư'),
'没':('没看见','méi kànjiàn','không nhìn thấy','我没看见他。','Wǒ méi kànjiàn tā.','Tôi không thấy anh ấy.','một'),
'爱':('爱中国','ài Zhōngguó','yêu Trung Quốc','我爱我的家人。','Wǒ ài wǒ de jiārén.','Tôi yêu gia đình mình.','ái'),
'吃':('吃中国菜','chī Zhōngguó cài','ăn món Trung Quốc','我喜欢吃米饭。','Wǒ xǐhuan chī mǐfàn.','Tôi thích ăn cơm.','cật'),
'中国菜':('做中国菜','zuò Zhōngguó cài','nấu món Trung Quốc','中国菜很好吃。','Zhōngguó cài hěn hǎochī.','Món Trung Quốc rất ngon.','Trung Quốc thái'),
'好吃':('很好吃','hěn hǎochī','rất ngon','这个菜真好吃！','Zhège cài zhēn hǎochī!','Món này ngon thật!','hảo cật'),
'做':('做饭','zuò fàn','nấu cơm','妈妈会做中国菜。','Māma huì zuò Zhōngguó cài.','Mẹ biết nấu món Trung Quốc.','tố'),
'多':('很多人','hěn duō rén','rất nhiều người','这里人很多。','Zhèlǐ rén hěn duō.','Ở đây có rất nhiều người.','đa'),
}

# Grammar names come from the textbook's table of contents, but all examples,
# Vietnamese explanations, formulae and practice sentences below are added teaching notes.
# The row order follows the grammar order in each textbook lesson.
GRAMMAR = {
1: [
 ('Chào hỏi và xưng hô lịch sự','(Danh xưng) + 你好 / 您好','你好 dùng trong chào hỏi thông thường; 您好 lịch sự hơn khi nói với thầy cô/người lớn tuổi.','老师，您好！','Lǎoshī, nín hǎo!','Em chào thầy/cô!'),
 ('Cảm ơn và đáp lời','谢谢 → 不客气','Dùng 谢谢 khi cảm ơn. Người được cảm ơn có thể đáp 不客气.','谢谢你！——不客气！','Xièxie nǐ! — Bú kèqi!','Cảm ơn bạn! — Không có gì!')],
2: [
 ('汉语的基本语序','Chủ ngữ + vị ngữ (+ tân ngữ)','Trong câu trần thuật đơn giản, tiếng Trung thường đặt chủ ngữ trước vị ngữ.','我叫李文。','Wǒ jiào Lǐ Wén.','Tôi tên là Lý Văn.')],
3: [
 ('“是”字句','A + 是 + B','是 nối hai danh ngữ để giới thiệu thân phận, quốc tịch hoặc xác nhận A là B.','我是中国人。','Wǒ shì Zhōngguó rén.','Tôi là người Trung Quốc.'),
 ('结构助词“的”','Người sở hữu + 的 + danh từ','的 biểu thị quan hệ sở hữu hoặc bổ nghĩa cho danh từ; trong một số quan hệ thân thiết, có thể lược 的.','这是我的书。','Zhè shì wǒ de shū.','Đây là sách của tôi.'),
 ('用“吗”的是非问句','Câu trần thuật + 吗？','Thêm 吗 ở cuối câu trần thuật để hỏi đúng/sai, có/không.','你是老师吗？','Nǐ shì lǎoshī ma?','Bạn là giáo viên phải không?')],
4: [
 ('“有”字句（1）','Chủ ngữ + 有 + danh từ','有 biểu thị có hoặc sở hữu. Phủ định thông thường dùng 没有, không dùng 不有.','我有两个孩子。','Wǒ yǒu liǎng ge háizi.','Tôi có hai đứa con.'),
 ('数字的表达','一、二、三、四、五…','Đọc số cơ bản để biểu đạt số lượng. Chú ý 两 thường đứng trước lượng từ.','我有两本书。','Wǒ yǒu liǎng běn shū.','Tôi có hai quyển sách.'),
 ('语气助词“呢”（1）','Chủ đề / câu hỏi + 呢？','呢 có thể dùng để hỏi lại thông tin đã nhắc đến, như “còn bạn thì sao?”.','我很好，你呢？','Wǒ hěn hǎo, nǐ ne?','Tôi khỏe, còn bạn?'),
 ('名量词和名量结构','Số + lượng từ + danh từ','Trong tiếng Trung, số lượng thường đi với lượng từ trước danh từ.','一个学生','Yí ge xuésheng','Một học sinh.')],
5: [
 ('时间的表达（1）','年 / 月 / 日（号） / 星期','Ngày tháng và thứ trong tiếng Trung dùng số kèm đơn vị: 月 tháng, 号 ngày, 星期 thứ.','今天星期一。','Jīntiān xīngqī yī.','Hôm nay là thứ Hai.'),
 ('名词谓语句','Chủ ngữ + cụm danh từ thời gian','Một số câu nêu thời gian, tuổi tác, giá tiền có thể dùng cụm danh từ làm vị ngữ mà không có 是.','今天星期日。','Jīntiān xīngqīrì.','Hôm nay là Chủ nhật.'),
 ('能愿动词“会”','Chủ ngữ + 会 + động từ','会 diễn tả khả năng có được nhờ học hoặc dự đoán.','我会说汉语。','Wǒ huì shuō Hànyǔ.','Tôi biết nói tiếng Trung.')],
6: [
 ('能愿动词“想”','Chủ ngữ + 想 + động từ','想 trước động từ diễn tả mong muốn hoặc ý định.','我想休息。','Wǒ xiǎng xiūxi.','Tôi muốn nghỉ ngơi.'),
 ('连动句（1）','Chủ ngữ + động từ 1 + (tân ngữ 1) + động từ 2','Hai hành động liên tiếp cùng chung chủ ngữ; hành động trước thường chuẩn bị hoặc hướng đến hành động sau.','我去学校学习。','Wǒ qù xuéxiào xuéxí.','Tôi đến trường học.'),
 ('疑问代词“怎么”','怎么 + động từ？','怎么 dùng để hỏi cách thức thực hiện hành động.','你怎么去学校？','Nǐ zěnme qù xuéxiào?','Bạn đi đến trường bằng cách nào?')],
7: [
 ('时间的表达（2）','Số giờ + 点 + (số phút + 分)','Dùng 点 để nói giờ; 半 là nửa giờ, 分 chỉ phút.','现在六点半。','Xiànzài liù diǎn bàn.','Bây giờ là sáu giờ rưỡi.'),
 ('语气助词“吧”（1）','Câu đề nghị + 吧','吧 ở cuối câu giúp lời đề nghị hoặc gợi ý nhẹ nhàng hơn.','我们走吧！','Wǒmen zǒu ba!','Chúng ta đi thôi!'),
 ('副词、时间词语作状语的位置','Chủ ngữ + thời gian + trạng ngữ + động từ','Thời gian và phó từ thường đứng trước động từ; thời gian cũng có thể đứng đầu câu.','我晚上六点下班。','Wǒ wǎnshang liù diǎn xiàbān.','Tôi tan làm lúc sáu giờ tối.'),
 ('语气助词“呢”（2）','Chủ đề + 呢？','Dùng 呢 để hỏi tình trạng hoặc hỏi tiếp khi ngữ cảnh đã rõ.','你的手机呢？','Nǐ de shǒujī ne?','Điện thoại của bạn đâu?')],
8: [
 ('方位词','Danh từ + 上 / 下 / 里 / 外','Từ chỉ phương hướng/vị trí đặt sau danh từ để xác định vị trí tương đối.','书在桌子上。','Shū zài zhuōzi shàng.','Sách ở trên bàn.'),
 ('介词“在”','Chủ ngữ + 在 + địa điểm + động từ','在 dùng trước cụm nơi chốn để chỉ địa điểm diễn ra hành động.','爸爸在医院工作。','Bàba zài yīyuàn gōngzuò.','Bố làm việc ở bệnh viện.'),
 ('能愿动词“能”','Chủ ngữ + 能 + động từ','能 biểu đạt khả năng/điều kiện cho phép; khác 会 thường nhấn mạnh kỹ năng đã học.','我今天能来。','Wǒ jīntiān néng lái.','Hôm nay tôi có thể đến.')],
9: [
 ('存现句（1）','Địa điểm + 有 + người / vật','Câu tồn hiện cho biết ở một nơi nào đó có người hoặc vật.','学校前边有一家饭店。','Xuéxiào qiánbian yǒu yì jiā fàndiàn.','Phía trước trường có một nhà hàng.'),
 ('时间词语和处所词语同时作状语的语序','Chủ ngữ + thời gian + 在 + nơi chốn + động từ','Khi cùng có thời gian và nơi chốn, thời gian thường đứng trước cụm địa điểm.','我明天上午在学校学习。','Wǒ míngtiān shàngwǔ zài xuéxiào xuéxí.','Sáng mai tôi học ở trường.'),
 ('表示序数的“第”','第 + số + lượng từ / danh từ','第 đứng trước số để chỉ thứ tự: 第一 là thứ nhất, 第二 là thứ hai.','这是第一课。','Zhè shì dì yī kè.','Đây là bài học đầu tiên.')],
10: [
 ('钱数的表达','Số + 块 / 元 (+ 角 / 分)','块 là cách nói thông dụng của 元 khi nói số tiền nhân dân tệ.','这个苹果三块钱。','Zhège píngguǒ sān kuài qián.','Quả táo này giá ba tệ.'),
 ('形容词谓语句','Chủ ngữ + (很) + tính từ','Tính từ có thể làm vị ngữ mà không cần 是. 很 thường được thêm vào trong câu khẳng định trung tính.','这个苹果很便宜。','Zhège píngguǒ hěn piányi.','Quả táo này rất rẻ.'),
 ('疑问代词“怎么样”','Chủ đề + 怎么样？','怎么样 dùng hỏi nhận xét, tình trạng hoặc đánh giá về sự vật/sự việc.','这个学校怎么样？','Zhège xuéxiào zěnmeyàng?','Trường này thế nào?')],
11: [
 ('正反问','Động từ / tính từ + 不 + động từ / tính từ？','Câu hỏi chính-phản đặt dạng khẳng định và phủ định sát nhau để hỏi có hay không.','你去不去学校？','Nǐ qù bu qù xuéxiào?','Bạn có đi đến trường không?'),
 ('时间副词“在/正在”','Chủ ngữ + 在 / 正在 + động từ','在/正在 trước động từ nhấn mạnh hành động đang diễn ra.','我正在看书。','Wǒ zhèngzài kàn shū.','Tôi đang đọc sách.'),
 ('能愿动词“要”','Chủ ngữ + 要 + động từ','要 diễn tả ý định, nhu cầu hoặc việc sắp xảy ra tùy ngữ cảnh.','我要去超市。','Wǒ yào qù chāoshì.','Tôi muốn đi siêu thị.')],
12: [
 ('非主谓句','Cụm biểu thị sự việc / thời tiết','Một số thông báo về thời tiết hoặc hiện tượng có thể là câu không có chủ-vị thông thường.','下雪了！','Xià xuě le!','Tuyết rơi rồi!'),
 ('语气助词“了”（1）','Sự thay đổi + 了','了 cuối câu có thể biểu thị tình trạng đã thay đổi hoặc xuất hiện một tình huống mới.','天气冷了。','Tiānqì lěng le.','Trời trở lạnh rồi.'),
 ('“太……了”格式','太 + tính từ + 了','Cấu trúc biểu thị mức độ cao và thường mang cảm xúc rõ rệt.','今天太冷了！','Jīntiān tài lěng le!','Hôm nay lạnh quá!')],
13: [
 ('能愿动词“可以”','Chủ ngữ + 可以 + động từ','可以 diễn tả được phép hoặc có điều kiện thực hiện hành động.','我可以问一个问题吗？','Wǒ kěyǐ wèn yí ge wèntí ma?','Tôi có thể hỏi một câu không?'),
 ('“动词+一下”结构','Động từ + 一下','一下 giúp diễn đạt hành động ngắn hoặc làm nhẹ sắc thái của lời đề nghị.','请看一下。','Qǐng kàn yíxià.','Xin xem một chút.'),
 ('双宾语句（1）','Chủ ngữ + động từ + người nhận + sự vật','Một số động từ như 给 có thể theo sau trực tiếp bởi người nhận và vật được trao.','请给我一杯茶。','Qǐng gěi wǒ yì bēi chá.','Xin đưa tôi một tách trà.')],
14: [
 ('动态助词“了”（2）','Động từ + 了 + (số + lượng từ +) tân ngữ','了 ngay sau động từ thường chỉ hành động đã hoàn thành; không tự động đồng nghĩa với thì quá khứ.','我看了一个电影。','Wǒ kàn le yí ge diànyǐng.','Tôi đã xem một bộ phim.'),
 ('离合词（1）','Động từ + thành phần danh từ (có thể tách)','Một số từ ghép động–tân có thể tách để chèn số lượng hoặc bổ ngữ; cần xem từng trường hợp.','我看了一会儿书。','Wǒ kàn le yíhuìr shū.','Tôi đã đọc sách một lúc.'),
 ('范围副词“都”','Chủ ngữ (số nhiều) + 都 + động từ','都 đứng trước động từ/tính từ để chỉ tất cả thành viên trong phạm vi đã nêu.','我们都喜欢看电影。','Wǒmen dōu xǐhuan kàn diànyǐng.','Chúng tôi đều thích xem phim.')],
15: [
 ('并列复句“……，还/也……”','Mệnh đề 1，(chủ ngữ) 还 / 也 + mệnh đề 2','还/也 có thể nối hai thông tin song song và bổ sung ý tiếp theo.','我喜欢吃中国菜，也喜欢喝茶。','Wǒ xǐhuan chī Zhōngguó cài, yě xǐhuan hē chá.','Tôi thích ăn món Trung Quốc và cũng thích uống trà.')],
}

# Page markers are 1-indexed textbook printed page numbers. These titles are
# pedagogical themes, not a claimed transcription of book section headings.
THEMES = {
1:'Chào hỏi, cảm ơn và tạm biệt',2:'Giới thiệu tên và hỏi tên người khác',
3:'Quốc tịch, thân phận và hỏi có–không',4:'Gia đình, số lượng và sở hữu',
5:'Thứ, ngày và hoạt động nghỉ ngơi',6:'Số điện thoại và hỏi cách làm',
7:'Giờ giấc và thời gian trong ngày',8:'Vị trí và nơi làm việc',
9:'Thời gian, địa điểm và kế hoạch học',10:'Mua sắm, hỏi giá và nhận xét',
11:'Hoạt động đang diễn ra và dự định',12:'Thời tiết và thay đổi tình trạng',
13:'Xin phép, đặt câu hỏi và yêu cầu',14:'Kể lại hoạt động đã hoàn thành',
15:'Ăn uống, sở thích và giao tiếp khi gặp mặt',
}

# Lightweight speaking tasks are given ONLY in lessons with source Warm-Up
# picture pages; these prompts are supplemental and the linked image remains original.
SPEAKING = {
4:('你有几个孩子？','Nǐ yǒu jǐ ge háizi?','Bạn có mấy người con?', '我有两个孩子。','Wǒ yǒu liǎng ge háizi.','Tôi có hai người con.'),
5:('今天星期几？','Jīntiān xīngqī jǐ?','Hôm nay thứ mấy?','今天星期日。','Jīntiān xīngqīrì.','Hôm nay là Chủ nhật.'),
6:('你的手机号是多少？','Nǐ de shǒujī hàomǎ shì duōshao?','Số điện thoại của bạn là bao nhiêu?','这是我的手机号。','Zhè shì wǒ de shǒujī hàomǎ.','Đây là số điện thoại của tôi.'),
7:('你几点下班？','Nǐ jǐ diǎn xiàbān?','Bạn mấy giờ tan làm?','我六点半下班。','Wǒ liù diǎn bàn xiàbān.','Tôi tan làm lúc sáu giờ rưỡi.'),
8:('小猫在哪儿？','Xiǎomāo zài nǎr?','Mèo con ở đâu?','小猫在桌子下。','Xiǎomāo zài zhuōzi xià.','Mèo ở dưới bàn.'),
9:('你明天在哪儿学习？','Nǐ míngtiān zài nǎr xuéxí?','Ngày mai bạn học ở đâu?','我在学校学习。','Wǒ zài xuéxiào xuéxí.','Tôi học ở trường.'),
10:('这多少钱？','Zhè duōshao qián?','Cái này bao nhiêu tiền?','三块钱。','Sān kuài qián.','Ba tệ.'),
11:('你现在在做什么？','Nǐ xiànzài zài zuò shénme?','Bây giờ bạn đang làm gì?','我正在看书。','Wǒ zhèngzài kàn shū.','Tôi đang đọc sách.'),
12:('今天天气怎么样？','Jīntiān tiānqì zěnmeyàng?','Thời tiết hôm nay thế nào?','今天很冷。','Jīntiān hěn lěng.','Hôm nay rất lạnh.'),
13:('我可以问一个问题吗？','Wǒ kěyǐ wèn yí ge wèntí ma?','Tôi có thể hỏi một câu không?','可以，请问。','Kěyǐ, qǐngwèn.','Được chứ, xin mời hỏi.'),
14:('你昨天做什么了？','Nǐ zuótiān zuò shénme le?','Hôm qua bạn đã làm gì?','我看了一个电影。','Wǒ kàn le yí ge diànyǐng.','Tôi đã xem một bộ phim.'),
15:('你喜欢吃什么？','Nǐ xǐhuan chī shénme?','Bạn thích ăn gì?','我喜欢吃中国菜。','Wǒ xǐhuan chī Zhōngguó cài.','Tôi thích ăn món Trung Quốc.'),
}
