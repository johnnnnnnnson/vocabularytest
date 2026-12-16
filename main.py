import random

# 1. 讀取個人生字表，存成清單
with open("my_vocab.txt", "r", encoding="utf-8") as f:
    vocab_list = f.read().lower().splitlines()

# 2. 讀取英文文章，並用空白切成單字清單
with open("article.txt", "r", encoding="utf-8") as f:
    words = f.read().split()

# 3. 設定不挖空的基礎虛詞（停用字）
stop_words = ["the", "is", "and", "to", "of", "in", "a", "that", "for", "on", "with", "as", "are", "how", "we", "more", "these", "will"]

max_blanks = 8        # 設定最多挖 8 題
targets = []          # 存放決定要考的單字

# 4. 第一輪：先挑「生字表裡有」的單字
for w in words:
    clean_w = w.strip(".,?!\"'()").lower()   # 去掉標點並轉小寫，方便比對
    if len(targets) < max_blanks and clean_w not in targets:
        if clean_w in vocab_list and clean_w != "":
            targets.append(clean_w)

# 5. 第二輪：題數還不夠，再用 8 個字母以上的長單字補滿
for w in words:
    clean_w = w.strip(".,?!\"'()").lower()
    if len(targets) < max_blanks and clean_w not in targets:
        if len(clean_w) >= 8 and clean_w not in stop_words:
            targets.append(clean_w)

# 6. 第三輪：重新走一遍文章，把要考的單字換成底線
blank_count = 0       # 計算目前挖了幾題
new_article = []      # 存放挖空後的文章單字
answers = []          # 存放正確答案

for w in words:
    clean_w = w.strip(".,?!\"'()").lower()
    if clean_w in targets and clean_w not in answers:
        blank_count += 1
        answers.append(clean_w)
        # 只換掉單字本身，前後的標點符號會留著
        blank = f"<b>___({blank_count})___</b>"
        new_article.append(w.lower().replace(clean_w, blank))
    else:
        new_article.append(w)   # 不考的字，原封不動放回去

# 7. 複製一份答案並打亂順序，做成提示選項框
word_bank = answers.copy()
random.shuffle(word_bank)

# 8. 將結果組合成簡單的 HTML 網頁格式並存檔
quiz_text = " ".join(new_article)
options_text = " / ".join(word_bank)

# 組合解答對照字串
answer_lines = ""
for i in range(len(answers)):
    answer_lines += f"({i+1}) {answers[i]} &nbsp;&nbsp; "

html_content = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <title>個人化英文克漏字測驗卷</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; line-height: 1.8; padding: 20px; }}
        .box {{ background-color: #f4f6f8; padding: 15px; border-left: 5px solid #2b6cb0; margin-bottom: 20px; }}
        .article {{ font-size: 18px; margin-bottom: 30px; }}
        .answer-box {{ background-color: #fffaf0; padding: 15px; border: 1px dashed #dd6b20; }}
    </style>
</head>
<body>
    <h1>📝 個人化英文克漏字自動測驗卷</h1>
    
    <div class="box">
        <strong>【選項提示框 Word Bank】</strong><br>
        {options_text}
    </div>

    <div class="article">
        <strong>【測驗文章】</strong><br>
        {quiz_text}
    </div>

    <hr>
    <div class="answer-box">
        <strong>【解答對照區】</strong><br>
        {answer_lines}
    </div>
</body>
</html>
"""

with open("quiz.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"成功！已自動挖空 {blank_count} 題，並生成 quiz.html 測驗卷。")
