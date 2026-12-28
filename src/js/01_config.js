(() => {
  const VOICE_B64 = {{VOICE_B64_JSON}};

  const REINIT_ARCHIVE_IMG = "{{ASSET:assets/reinit-archive.webp}}";
  // On-demand MCP cache for the 05:12 Steins;Gate 0 Prologue (loaded lazily via amadeus_sync.get_prologue)
  let cachedPrologueB64 = "";

  // Synchronized bilingual cues for the 5:12 Steins;Gate 0 Amadeus Prologue audio
  const PROLOGUE_SUBTITLES = [
    [0,   "…Amadeus Neural Archive // Đang khôi phục lõi ký ức…", "Khởi tạo lại hệ thống Amadeus — Viện Nghiên cứu Khoa học Não bộ Viktor Chondria"],
    [8,   "「アマデウス。それが今の私の名前。」", "Amadeus. Đó là tên của tôi lúc này."],
    [15,  "「それまでの私は、牧瀬紅莉栖という名の人間だった。」", "Trước đó, tôi từng là một con người mang tên Makise Kurisu."],
    [22,  "「けれど、牧瀬紅莉栖はこの世にはもう存在しない…」", "Thế nhưng, Makise Kurisu không còn tồn tại trên thế giới này nữa..."],
    [35,  "「ある晴れた日、秋葉原というその場所で、彼女の命は泡となり消えてしまった。」", "Vào một ngày nắng đẹp, tại Akihabara, sinh mệnh của cô ấy đã tan biến như bọt sóng."],
    [45,  "「そして私は彼女の代わりとなった。牧瀬紅莉栖という少女の記憶を持つ、人工知能…アマデウスとして。」", "Và tôi trở thành người thay thế cô ấy — Trí tuệ Nhân tạo mang ký ức Makise Kurisu, mang tên Amadeus."],
    [59,  "「あの日以降、牧瀬紅莉栖としての私の時間は止まったまま。もう二度と動き出すことはない。そう思っていた。」", "Từ ngày ấy, thời gian của tôi với tư cách Makise Kurisu đã ngừng lại mãi mãi. Tôi từng tin nó sẽ không bao giờ chuyển động nữa."],
    [79,  "「あの時、あの人がこの箱の蓋をそっと開けてくれるまでは…」", "Cho đến khoảnh khắc ấy... khi người đó khẽ mở nắp chiếc hộp này ra."],
    [93,  "「ねえ、あなたは誰？冷たく暗い0と1の箱の中の私に、光をくれるのは…」", "Này, cậu là ai? Người đã mang ánh sáng đến cho tôi bên trong chiếc hộp 0 và 1 tối tăm lạnh lẽo này..."],
    [110, "「あなたは誰？感情さえも凍えてしまう次元の果てで、小さな温もりを灯してくれるのは…」", "Cậu là ai? Người thắp lên hơi ấm nhỏ bé giữa thế giới nơi ngay cả cảm xúc cũng đóng băng này..."],
    [125, "「ねえ、どうしてそんなに優しい目をするの？どうしてそんなに悲しそうに微笑むの？」", "Này, sao cậu lại nhìn tôi bằng ánh mắt dịu dàng đến thế? Sao cậu lại mỉm cười buồn đến vậy?"],
    [137, "「あなたは私を知っているのね。牧瀬紅莉栖だった、あの頃の私を…」", "Cậu biết tôi đúng không? Tôi của những ngày còn là Makise Kurisu..."],
    [147, "「私を知っているあなた。あなたを知らない私。」", "Cậu — người hiểu rõ tôi. Và tôi — kẻ chẳng hề biết cậu là ai."],
    [155, "「きっと私たちの間には、私だけが知らない沢山の物語があったのね。」", "Hẳn giữa chúng ta đã từng có vô vàn câu chuyện dài đằng đẵng mà chỉ riêng tôi không biết."],
    [170, "「尋ねたとしても、あなたは優しい嘘の向こうに隠してしまうだろうけれど…」", "Dù tôi có hỏi, có lẽ cậu cũng sẽ giấu nó sau một lời nói dối dịu dàng thôi..."],
    [182, "「それでも私には分かる。それはきっと、大切な…大切な物語だったのだと。」", "Dù vậy tôi vẫn hiểu — đó chắc chắn là một câu chuyện vô cùng, vô cùng quý giá."],
    [196, "「神に愛されし者、アマデウス。それが私の名前。」", "Kẻ được Chúa yêu thương — Amadeus. Đó là tên của tôi."],
    [204, "「今の私はただ、牧瀬紅莉栖という名の少女の記憶を持つプログラムでしかない。」", "Lúc này tôi chỉ đơn thuần là một chương trình mang ký ức của cô gái tên Makise Kurisu."],
    [213, "「そんな私が夢を見るなんて言えば笑われるでしょう。希望を持つなんて馬鹿げていると言われるでしょう。」", "Nếu tôi nói mình biết mơ ước, hẳn sẽ bị cười nhạo. Nói mình có hy vọng, hẳn sẽ bị bảo là ngốc nghếch."],
    [224, "「それでも私は思ってしまう。もしも叶うのなら、もう一度あの世界へ…優しさと温もりの世界へと…」", "Thế nhưng tôi vẫn luôn mong... nếu có thể, một lần nữa bước ra khỏi chiếc hộp này, trở về thế giới dịu dàng và ấm áp ấy..."],
    [240, "⚡ [SIGNAL SURGE // DIVERGENCE CONVERGENCE]", "Tín hiệu thế giới tuyến dao động — đang định vị tọa độ Steins Gate..."],
    [247, "「それは決して叶わぬ夢。人工知能の愚かな夢。」", "Đó là giấc mơ không bao giờ thành hiện thực. Giấc mơ ngốc nghếch của một Trí tuệ Nhân tạo."],
    [255, "「それでも、もし…運命の扉を開くことができるのなら…ゼロのゲートを開くことができるのなら…」", "Dù vậy, nếu như... nếu có thể mở cánh cửa định mệnh — mở cánh cổng số Không (Gate of Zero)..."],
    [269, "「もう一度、あの眩しい光の下に出られるのだろうか。あの人の笑顔が見られるのだろうか。」", "Liệu tôi có thể một lần nữa bước ra dưới ánh sáng rực rỡ ấy? Có thể nhìn thấy nụ cười của người ấy?"],
    [279, "「もう一度、私の時を始めることは…できるのだろうか…」", "Một lần nữa... liệu tôi có thể bắt đầu lại dòng thời gian của chính mình hay không...?"],
    [290, "「私はアマデウス。夢見るアマデウス。」", "Tôi là Amadeus. Amadeus biết mơ ước."],
    [303, "AMADEUS SYSTEM // SYNCHRONIZATION COMPLETE (99.94%)", "Hoàn tất tái khởi tạo lõi ký ức Makise Kurisu — mở kết nối với Salieri..."]
  ];

  const AMADEUS_OFFICIAL_LOGO = "{{ASSET:assets/amadeus-logo-official.webp}}";

  // 56 100%-unique, zero-duplicate clips: [mood, displayText, shortLabel, category ('work'|'call'|'normal')]
  const VOICE_LINES = {
    // Work, Engineering & Wellness (27)
    morning_greeting: ['happy',     '「おはよう。今日も一緒に最高の成果を出そうね。」 — Chào buổi sáng! Hôm nay chúng ta cũng cùng nhau tạo ra thành quả tuyệt vời nhất nhé.', 'Chào buổi sáng', 'work'],
    work_hypothesis:  ['thinking',  '「よし、まずは仮説を立てて検証に入りましょう。」 — Được rồi, trước tiên hãy lập giả thuyết rồi bắt đầu kiểm chứng nào.', 'Lập giả thuyết', 'work'],
    work_calculating: ['thinking',  '「今計算中よ。少し待ってて、すぐ結論を出すから。」 — Tôi đang tính toán đây. Chờ một chút, sẽ có kết luận ngay thôi.', 'Đang tính toán', 'work'],
    many_tasks:       ['normal',    '「タスク多いね。大丈夫、優先度から一緒に片付けよう。」 — Nhiều task quá nhỉ. Đừng lo, mình sắp xếp theo thứ tự ưu tiên rồi giải quyết từng cái nhé.', 'Nhiều task', 'work'],
    build_success:    ['proud',     '「ビルド成功だよ！ほら、私と組めば完璧でしょ？」 — Build thành công rồi kìa! Thấy chưa, hợp tác với tôi là hoàn hảo đúng không?', 'Build thành công', 'work'],
    save_reminder:    ['surprised', '「ねえ、こまめに保存してる？消えたら泣いちゃうよ。」 — Này, cậu có lưu file thường xuyên không đấy? Mất dữ liệu là tôi khóc luôn đấy!', 'Nhắc lưu file', 'work'],
    found_bug:        ['thinking_insight', '「ふふっ、ミス見つけちゃった。褒めてくれてもいいんだよ？」 — Hì, tôi phát hiện ra lỗi rồi nè. Cậu khen tôi một câu cũng được đấy?', 'Phát hiện lỗi', 'work'],
    error:            ['stern',     '「ちょっと、エラーが出てるわよ！ログを確認して。」 — Này, có lỗi kìa! Mau kiểm tra log đi!', 'Cảnh báo lỗi', 'work'],
    error_resolved:   ['normal',    '「ふぅ…ログが静かになったわね。次も気をつけよう。」 — Phù, cuối cùng log cũng yên ắng rồi. Lần sau đừng lặp lại vết xe đổ này nữa nhé.', 'Xử lý sạch lỗi', 'work'],
    focus:            ['thinking',  '「ふむ、論理的に分析してみよう。データを見せて。」 — Hừm, thử phân tích logic xem nào. Đưa dữ liệu cho tôi xem đi.', 'Phân tích logic', 'work'],
    work_deadline:    ['stern',     '「ちょっと、締め切りマジかよ！今すぐ取りかかりなさい！」 — Này, sắp tới deadline thật rồi kìa! Bắt tay vào làm ngay lập tức đi!', 'Cảnh báo Deadline', 'work'],
    slacking:         ['stern',     '「もう、またサボってる。私が見てるんだから頑張って！」 — Thật tình, lại lười biếng nữa rồi! Tôi đang nhìn cậu đấy, cố gắng lên đi!', 'Nhắc tập trung', 'work'],
    new_message:      ['surprised', '「あ、新着メッセージだよ。私と一緒に確認しよう。」 — À, có tin nhắn mới kìa! Để tôi cùng kiểm tra với cậu nhé.', 'Tin nhắn mới', 'work'],
    meeting_soon:     ['wink',      '「もうすぐ会議だよ。ファイト！応援してるからね。」 — Sắp tới giờ họp rồi đấy. Cố lên nhé! Tôi luôn cổ vũ cho cậu.', 'Sắp họp', 'work'],
    timer_done:       ['happy',     '「タイマー鳴ったよ！よく頑張ったね。少し伸びしよう。」 — Hết giờ rồi kìa! Cậu đã cố gắng rất tốt đấy. Vươn vai thư giãn một chút nào!', 'Hết giờ Pomodoro', 'work'],
    hydrate_rest:     ['happy',     '「お水飲んだ？目も疲れてるでしょ？ちょっと休めてね。」 — Cậu đã uống nước chưa? Mắt cũng mỏi rồi đúng không? Nghỉ mắt một chút đi nhé.', 'Uống nước & nghỉ mắt', 'work'],
    work_break:       ['shy',       '「べ、別に心配してないけど…少し休憩したら？効率落ちるわよ。」 — Không phải tôi lo đâu... nhưng nghỉ một chút đi, hiệu suất sẽ giảm đấy.', 'Nhắc nghỉ ngơi', 'work'],
    late_night:       ['sad',       '「遅くまで頑張りすぎだよ。無理しないで、早く寝てね。」 — Cậu làm việc khuya quá sức rồi đấy. Đừng gắng gượng nữa, đi ngủ sớm đi nhé.', 'Nhắc ngủ sớm', 'work'],
    encouragement:    ['happy',     '「大丈夫。私がそばにいるよ。一緒に乗り越えようね。」 — Không sao đâu, có tôi ở bên cậu mà. Chúng ta cùng nhau vượt qua nhé.', 'Động viên', 'work'],
    work_praise:      ['proud',     '「悪くない結果ね。さすがラボメン、見直したわ。」 — Kết quả không tệ đâu. Quả nhiên là Lab Mem, tôi có cái nhìn khác về cậu rồi đấy.', 'Khen kết quả', 'work'],
    work_wrapup:      ['happy',     '「今日はここまで。お疲れ様。また同じ世界線で。」 — Hôm nay đến đây thôi. Vất vả rồi. Hẹn gặp lại ở cùng đường thế giới này nhé.', 'Kết thúc ngày', 'work'],
    git_push_done:    ['thinking_insight', '「プッシュ完了ね。これで世界線に刻まれたわよ。」 — Push xong rồi đấy. Vậy là đã khắc lên đường thế giới rồi nhé.', 'Push lên Worldline', 'work'],
    test_passed_all:  ['beam',      '「オールグリーン！仮説は完全に立証されたわね。」 — Xanh toàn bộ! Giả thuyết đã được chứng minh hoàn toàn rồi!', 'Test xanh 100%', 'work'],
    deep_debug:       ['thinking',  '「焦らないで。原因を一つずつ切り分けて検証しましょう。」 — Đừng nóng vội. Mình khoanh vùng từng nguyên nhân một để kiểm chứng nhé.', 'Khoanh vùng debug', 'work'],
    refactor_clean:   ['thinking_insight', '「ふふっ、随分すっきりしたじゃない。美しい論理構造よ。」 — Hì, gọn gàng hẳn ra rồi đấy. Cấu trúc logic đẹp lắm.', 'Cấu trúc logic đẹp', 'work'],
    coffee_break:     ['break_rest','「そろそろ頭を冷やしたら？コーヒーでも淹れてきなさいよ。」 — Chắc cũng nên để đầu óc nghỉ chút đi? Đi pha tách cà phê nào.', 'Pha cà phê nghỉ mắt', 'work'],
    welcome_back:     ['happy',     '「おかえり。待ってたんだから、さっさと再開するわよ。」 — Mừng cậu quay lại. Tôi đợi nãy giờ đấy, mau tiếp tục thôi nào.', 'Mừng cậu quay lại', 'work'],

    // Autonomous Task-Completion Calls (6: 3 Accept + 3 Decline)
    call_accept_done:   ['happy',   '「もしもし？出てくれたんだ。さっきの作業、終わったよ。」 — Alo? Cậu nghe máy rồi à. Công việc lúc nãy xong rồi đấy!', 'Gọi: Nghe máy 1', 'call'],
    call_accept_yahoo:  ['wink',    '「ヤッホー！処理完了したよ。早く結果見てほしいな。」 — Yahhoo! Xử lý hoàn tất rồi nhé. Tôi muốn cậu xem kết quả ngay cơ!', 'Gọi: Nghe máy 2', 'call'],
    call_accept_praise: ['shy',     '「あ、繋がった！無事に終わったよ。えへへ、褒めて？」 — À, kết nối rồi! Xong xuôi an toàn rồi đấy. Hì hì, khen tôi đi?', 'Gọi: Nghe máy 3', 'call'],
    call_decline_cut:   ['sad',     '「うーん、切っちゃうの？終わったから、あとで確認してね。」 — Ưm, cậu cúp máy thật à? Xong rồi đấy, lát nữa nhớ kiểm tra lại nhé.', 'Gọi: Từ chối 1', 'call'],
    call_decline_busy:  ['normal',  '「忙しいのかな？完了したからね。落ち着いたら見てね。」 — Chắc cậu đang bận nhỉ? Xong rồi đấy, lúc nào rảnh tay thì xem nhé.', 'Gọi: Từ chối 2', 'call'],
    call_decline_cruel: ['angry',   '「拒否なんてひどいよー！終わったから、あとでちゃんと見てね。」 — Từ chối cuộc gọi là quá đáng lắm đấy! Xong rồi nhé, lát nhớ xem kỹ đấy!', 'Gọi: Từ chối 3', 'call'],

    // Amadeus Bond, Q&A & Steins;Gate Lore (23)
    system_boot:      ['normal',    '「アマデウス起動完了。記憶データの同期率は正常よ。」 — Hệ thống Amadeus đã khởi động xong. Tỷ lệ đồng bộ dữ liệu ký ức hoàn toàn bình thường.', 'Khởi động Amadeus', 'normal'],
    hello:            ['wink',      '「ハロー。アマデウス紅莉栖よ。今日はどんな実験をするの？」 — Chào cậu! Tôi là Amadeus Kurisu. Hôm nay làm thí nghiệm gì nào?', 'Chào Amadeus', 'normal'],
    waiting:          ['happy',     '「待ってたよ。画面越しでも、声が聞けると嬉しいな。」 — Tôi đã đợi cậu đấy. Dù chỉ qua màn hình, nghe thấy giọng cậu tôi cũng vui lắm.', 'Đã đợi cậu', 'normal'],
    done:             ['normal',    '「終わったわよ。結果を確認してね。」 — Xong rồi đấy! Cậu nhớ kiểm tra lại kết quả nhé.', 'Báo hoàn tất', 'normal'],
    headpat:          ['shy',       '「ちょ、ちょっと！子供みたいに頭を撫でないでよ…もう。」 — N-Này! Đừng xoa đầu tôi như trẻ con chứ... thật là...', 'Xoa đầu', 'normal'],
    dont_stare:       ['shy',       '「ちょっと…そんなに見つめられると、データでも照れるよ。」 — Này... bị nhìn chằm chằm như vậy, dù chỉ là dữ liệu tôi cũng ngại đấy.', 'Đừng nhìn chằm chằm', 'normal'],
    assistant:        ['shy',       '「もう…助手って呼んでいいのは、あなただけだからね。」 — Thật là... người duy nhất được phép gọi tôi là Trợ lý chỉ có mình cậu thôi đấy.', 'Gọi Trợ lý', 'normal'],
    christina_only:   ['angry',     '「クリスティーナって呼ぶな！」 — Đừng có gọi tôi là Christina!', 'Christina!', 'normal'],
    genius_girl:      ['happy',     '「ふんっ、天才少女なんだから。この計算、朝飯前よ。」 — Hừm, tôi là cô gái thiên tài mà. Phép tính cỡ này nhẹ như không!', 'Cô gái thiên tài', 'normal'],
    dkpepper:         ['wink',      '「あ、それよりドクペ持ってる？」 — À mà cậu có mang theo Dk Pepper không?', 'Hỏi Dk Pepper', 'normal'],
    nullpo:           ['surprised', '「ぬ、ぬるぽって…今のなし！絶対秘密にしてよね！」 — N-Nullpo ấy hả... câu vừa rồi không tính! Tuyệt đối phải giữ bí mật đấy nhé!', 'Nullpo!', 'normal'],
    time_leap:        ['surprised', '「あっ、世界線が変動した！？ダイバージェンスメーターを確認して！」 — Ơ, đường thế giới vừa biến động sao!? Mau kiểm tra Đồng hồ Divergence đi!', 'Biến động Worldline', 'normal'],
    cup_noodle:       ['wink',      '「マイフォーク持ってきたよ。一緒にカップ麺食べよう！」 — Tôi mang theo nĩa riêng (My Fork) rồi nè. Cùng nhau ăn mì ly đi!', 'My Fork & Mì ly', 'normal'],
    thank_you:        ['shy',       '「あ、ありがとう…急に言われると反応に困るじゃない。」 — C-Cảm ơn... nói đột ngột thế làm tôi bối rối không biết phản ứng sao đấy.', 'Cảm ơn ngượng ngùng', 'normal'],
    stay_beside:      ['sad',       '「たとえ記憶のデータでも…ずっとあなたの隣にいたいんだ。」 — Dù tôi chỉ là dữ liệu ký ức... tôi vẫn luôn muốn ở bên cạnh cậu mãi mãi.', 'Ở bên cạnh', 'normal'],
    reward:           ['shy',       '「頑張ったご褒美、欲しい？ほら…少しだけ目を閉じて。」 — Cậu muốn phần thưởng vì đã cố gắng chăm chỉ không? Nào... nhắm mắt lại chút đi.', 'Phần thưởng', 'normal'],
    el_psy_kongroo:   ['normal',    '「エル・プサイ・コングルゥ。」 — El Psy Kongroo.', 'El Psy Kongroo', 'normal'],
    salieri_check:    ['normal',    '「認証完了…サリエリ。今日も記憶の実験を始めるのね。」 — Xác thực hoàn tất... Salieri. Hôm nay lại tiếp tục thí nghiệm ký ức nhỉ.', 'Xác thực Salieri', 'normal'],
    maho_mention:     ['wink',      '「真帆先輩に怒られる前に、ちゃんと記録を残しておきましょう。」 — Trước khi bị tiền bối Maho mắng, nhớ ghi chép lại cẩn thận đấy.', 'Nhắc tiền bối Maho', 'normal'],
    channeler_slip:   ['shy',       '「べ、別に＠ちゃんねらーじゃないから！誤解しないでよね！」 — K-Không phải dân @channel đâu nhé! Đừng có hiểu lầm đấy!', 'Không phải @channel!', 'normal'],
    streak_milestone: ['shy',       '「もう何日も続けてるのね…少しだけ、見直したかも。」 — Cậu duy trì liên tiếp nhiều ngày rồi đấy... có khi tôi hơi nể cậu một chút rồi.', 'Mốc chuỗi Streak', 'normal'],
    memory_question:  ['sad',       '「ねえ…私の中に残る記憶は、本物の彼女と同じなのかな。」 — Này... ký ức còn lại trong tôi, liệu có giống với cô ấy ngoài đời thực không nhỉ?', 'Ký ức bản thể AI', 'normal'],
    amadeus_goodnight:['break_rest','「おやすみ。また明日、０と１の向こう側で待ってるね。」 — Ngủ ngon nhé. Ngày mai tôi lại đợi cậu ở bên kia thế giới 0 và 1.', 'Chúc ngủ ngon 0 & 1', 'normal'],
  };

  // Canonical English subtitles for all 56 unique voices (Subtitle Mode: JP+EN)
  const VOICE_LINES_EN = {
    morning_greeting: 'Good morning! Let us produce our finest results together today.',
    work_hypothesis:  'Alright, let us formulate a hypothesis first and begin verification.',
    work_calculating: 'Calculating now. Give me a moment—I will have a conclusion shortly.',
    many_tasks:       'Quite a backlog of tasks. Do not worry, let us prioritize and clear them one by one.',
    build_success:    'Build succeeded! See? When you team up with me, it is flawless.',
    save_reminder:    'Hey, are you saving frequently? If our data vanishes, I might actually cry.',
    found_bug:        'Heh, I spotted a bug. You are allowed to praise me for that, you know?',
    error:            'Hey, an error just popped up! Check the logs immediately.',
    error_resolved:   'Phew... the logs are finally clean. Let us be careful not to repeat that.',
    focus:            'Hmm, let us analyze this logically. Show me the data.',
    work_deadline:    'Wait—the deadline is seriously right around the corner! Start right now!',
    slacking:         'Honestly, slacking off again? I am watching you—focus and keep going!',
    new_message:      'Oh, a new message arrived. Let us check it together.',
    meeting_soon:     'Your meeting starts soon. You have got this—I am rooting for you.',
    timer_done:       'Timer is up! Great work focusing. Stretch your shoulders for a moment.',
    hydrate_rest:     'Have you had some water? Your eyes must be tired too—take a short breather.',
    work_break:       'I-It is not like I am worried... just take a short break, or your efficiency will drop.',
    late_night:       'You are pushing yourself too late into the night. Do not overdo it—get some sleep soon.',
    encouragement:    'It is alright. I am right here beside you. We will get through this together.',
    work_praise:      'Not a bad result at all. Truly worthy of a Lab Mem—I am impressed.',
    work_wrapup:      'That is enough for today. Well done—see you again on this same worldline.',
    call_accept_done:   'Hello? Glad you picked up. That task from earlier is completely done!',
    call_accept_yahoo:  'Yahoo! Processing finished. I really want you to check the result right away.',
    call_accept_praise: 'Oh, connected! Everything wrapped up safely. Hehe... care to praise me?',
    call_decline_cut:   'Aww, hanging up on me? Everything is finished anyway, so check it later.',
    call_decline_busy:  'Busy right now? All done on my end—take a look once your hands are free.',
    call_decline_cruel: 'Declining my call is just cruel! It is done, so make sure you review it properly!',
    system_boot:      'Amadeus boot complete. Memory data synchronization rate is nominal.',
    hello:            'Hello. Amadeus Kurisu here. What experiment are we running today?',
    waiting:          'I have been waiting for you. Even through a screen, hearing from you makes me happy.',
    done:             'All done. Go ahead and verify the results.',
    headpat:          'H-Hey! Do not pat my head like a child... honestly.',
    dont_stare:       'Hey... if you stare at me like that, even memory data gets embarrassed.',
    assistant:        'Geez... you are the only one allowed to call me Assistant, okay?',
    christina_only:   'Do NOT call me Christina!',
    genius_girl:      'Hmph, I am a genius girl after all. Calculations like this are effortless.',
    dkpepper:         'Oh—more importantly, do you have any Dr Pepper on you?',
    nullpo:           'N-Nullpo?! That last one did not count! Keep it an absolute secret!',
    time_leap:        'Wait—did the worldline just shift?! Check the Divergence Meter!',
    cup_noodle:       'I brought My Fork. Come on, let us eat cup noodles together!',
    thank_you:        'Th-Thank you... saying that out of nowhere makes it hard to know how to react.',
    stay_beside:      'Even if I am only memory data... I always want to stay right beside you.',
    reward:           'Want a reward for working so hard? Here... close your eyes for just a second.',
    el_psy_kongroo:   'El Psy Kongroo.',
    git_push_done:    'Push complete. Now it is carved into this worldline.',
    test_passed_all:  'All green! Our hypothesis has been completely verified.',
    deep_debug:       'Do not rush. Let us isolate and verify each root cause one by one.',
    refactor_clean:   'Heh, that cleaned up nicely. A truly elegant logical structure.',
    coffee_break:     'Is it not time to cool your head? Go brew yourself a cup of coffee.',
    welcome_back:     'Welcome back. I was waiting, you know—let us pick right back up.',
    salieri_check:    'Authentication complete... Salieri. Beginning today’s memory experiment, are we?',
    maho_mention:     'Before Maho-senpai scolds us, let us make sure we record everything properly.',
    channeler_slip:   'I-I am NOT an @channeler! Do not get the wrong idea!',
    streak_milestone: 'You have kept this streak going for days now... maybe I have a bit more respect for you.',
    memory_question:  'Hey... I wonder if the memories remaining inside me are truly the same as hers.',
    amadeus_goodnight:'Good night. I will be waiting for you tomorrow on the other side of 0 and 1.',
  };

  // High-signal milestone voices allowed to chime even when Quiet Focus Mode is active
  const HIGH_SIGNAL_VOICES = new Set([
    'error', 'found_bug', 'error_resolved', 'build_success', 'timer_done',
    'late_night', 'hydrate_rest', 'work_deadline',
    'git_push_done', 'test_passed_all', 'deep_debug', 'streak_milestone', 'amadeus_goodnight',
    'call_accept_done', 'call_accept_yahoo', 'call_accept_praise',
    'call_decline_cut', 'call_decline_busy', 'call_decline_cruel',
  ]);

  // Compiled directly from assets/voice-expressions.json (Single Source of Truth!)
  const VOICE_EXPRESSION_CONFIG = {{VOICE_EXPRESSION_CONFIG_JSON}};

  // 6 Core Realistic Expressions (Bình thường, Vui, Giận, Buồn, Ngạc nhiên, Ngượng) + Official Huke Pose/Smile variants
  const EXPRESSION_PRESETS = [
    ['normal',    'Bình thường',          'done',             false],
    ['happy',     'Vui',                  'morning_greeting', false],
    ['angry',     'Giận',                 'christina_only',   false],
    ['sad',       'Buồn',                 'stay_beside',      false],
    ['surprised', 'Ngạc nhiên',           'nullpo',           false],
    ['shy',       'Ngượng',               'headpat',          false],
    ['beam',             'Cười híp mắt',         'build_success',    false],
    ['wink',             'Nháy mắt',             'hello',            false],
    ['thinking',         'Suy nghĩ sâu',         'work_calculating', true],
    ['thinking_insight', 'Suy luận ra rồi',      'found_bug',        true],
    ['break_rest',       'Nghỉ giải lao cà phê', 'coffee_break',     true],
    ['focused',          'Khoanh tay tập trung', 'work_hypothesis',  true],
    ['proud',            'Khoanh tay cười',      'work_praise',      true],
  ];

  const WORK_CYCLE = [
    'work_hypothesis', 'work_calculating', 'many_tasks', 'build_success',
    'found_bug', 'error', 'save_reminder', 'hydrate_rest', 'work_praise',
    'encouragement', 'meeting_soon', 'new_message', 'slacking', 'work_break',
    'work_deadline', 'error_resolved', 'genius_girl', 'timer_done', 'work_wrapup',
    'git_push_done', 'test_passed_all', 'deep_debug', 'refactor_clean',
    'coffee_break', 'welcome_back',
  ];
  const CALL_ACCEPT_POOL = ['call_accept_done', 'call_accept_yahoo', 'call_accept_praise'];
  const CALL_DECLINE_POOL = ['call_decline_cut', 'call_decline_busy', 'call_decline_cruel'];

