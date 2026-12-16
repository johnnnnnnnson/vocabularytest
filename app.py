# 新聞單字學習小工具
# 流程：貼上新聞網址 → 抓文章 → 挑單字 → 學單字 → 小測驗
import random
from pyscript import document, window, fetch

max_words = 8      # 每篇學幾個單字，使用者可以自己選
MIN_LENGTH = 8     # 8 個字母以上才算長單字
PUNCT = ".,?!:;\"'()[]"   # 要去掉的標點符號

# 太簡單的長單字，不用學。固定不變的資料用 tuple 存
easy_words = ("business", "children", "employees", "together", "although", "something", "everyone",
              "including", "increased", "yesterday", "national", "president", "question", "remember",
              "thousands", "hundreds", "millions", "different", "important", "everything", "themselves",
              "american", "students", "september", "february", "november", "december", "according",
              "continue", "followed", "interest", "happened", "possible", "companies", "countries")

words = []         # 這篇文章挑出來的單字
examples = []      # 每個單字在文章裡的例句
meanings = {}      # 字典：英文單字 → 中文意思
number = 0         # 現在看到第幾個
score = 0          # 答對幾題
wrong_words = []   # 答錯的單字


# ---------- 小幫手：顯示文字、切換畫面、讀寫紀錄 ----------
def show_text(box_id, text):
    document.getElementById(box_id).textContent = text


def show_page(page_id):
    for p in ["page-start", "page-learn", "page-quiz", "page-end"]:
        document.getElementById(p).hidden = (p != page_id)
    window.scrollTo(0, 0)


def load_list(name):
    saved = window.localStorage.getItem(name)
    if saved:
        return saved.split(",")
    return []


def save_list(name, data):
    window.localStorage.setItem(name, ",".join(data))


def show_my_vocab():
    if len(my_vocab) == 0:
        show_text("vocab", "還沒有生字。學習時按「還不熟」或答錯，就會自動加進來。")
    else:
        # 切片：只顯示最近加入的 10 個字
        show_text("vocab", f"共 {len(my_vocab)} 個，最近加入：" + "、".join(my_vocab[-10:]))


my_vocab = load_list("my_vocab")     # 個人生字表：不熟的字
known = load_list("known")           # 已經會的字，以後不再考


# ---------- 第一步：把文章切成句子 ----------
def get_sentences(text):
    sentences = []
    # 新聞常用彎引號，先換成普通引號，後面才能正確去掉標點
    text = text.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    for line in text.split("\n"):
        # 新聞網頁有很多選單文字，只留下 12 個單字以上的段落
        if len(line.split()) >= 12:
            line = line.replace(". ", ".|").replace("? ", "?|").replace("! ", "!|")
            for s in line.split("|"):
                if len(s.split()) >= 6 and len(s.split()) <= 45:
                    sentences.append(s.strip())
    return sentences


# ---------- 第二步：挑單字（先挑生字表，不夠再補長單字） ----------
def pick_words(sentences):
    words.clear()
    examples.clear()

    # 第一輪：生字表裡的字優先（巢狀迴圈：外層走句子，內層走單字）
    for s in sentences:
        for w in s.split():
            clean_w = w.strip(PUNCT).lower()
            if len(words) < max_words and clean_w in my_vocab and clean_w not in words:
                words.append(clean_w)
                examples.append(s)

    # 第二輪：用長單字補滿，每個句子最多挑一個
    for s in sentences:
        for w in s.split():
            clean_w = w.strip(PUNCT)
            # islower() 可以跳過人名、地名（開頭是大寫）
            if len(clean_w) >= MIN_LENGTH and clean_w.isalpha() and clean_w.islower():
                if len(words) < max_words and clean_w not in words and clean_w not in known and clean_w not in easy_words:
                    words.append(clean_w)
                    examples.append(s)
                    break

    print("文章共有", len(sentences), "句，挑出", len(words), "個單字：", words)


# ---------- 按「開始學習」 ----------
async def start(event):
    url = document.getElementById("url").value.strip()
    text = document.getElementById("article").value

    if text.strip() == "":
        if not url.startswith("http"):
            show_text("message", "請貼上 http 開頭的新聞網址。")
            return
        show_text("message", "正在讀取新聞，請等幾秒……")
        try:
            # Jina Reader 會幫我們把網頁變成純文字
            response = await fetch("https://r.jina.ai/" + url, headers={"X-Return-Format": "text"})
            if response.ok:
                text = await response.text()
        except Exception:
            text = ""
    await begin(text)


# ---------- 按「用範例文章試試看」 ----------
async def start_example(event):
    text = await fetch("article.txt").text()
    await begin(text)


async def begin(text):
    global number, max_words
    # 網頁選單拿到的是字串，要用 int() 轉成整數（和 input() 一樣）
    max_words = int(document.getElementById("amount").value)
    pick_words(get_sentences(text))
    if len(words) < 4:
        show_text("message", "這個網址讀不到足夠的英文內容。請換一篇，或把文章貼到下面的框框。")
        return
    show_text("message", "")
    number = 0
    show_page("page-learn")
    await show_card()


# ---------- 第三步：單字卡 ----------
async def show_card():
    word = words[number]
    show_text("learn-count", f"單字 {number + 1} / {len(words)}")
    show_text("word", word)
    show_text("example", examples[number])
    show_text("meaning", "查詢中文中……")

    if word not in meanings:
        try:
            # MyMemory 是免費的翻譯服務
            data = await fetch("https://api.mymemory.translated.net/get?langpair=en|zh-TW&q=" + word).json()
            chinese = data["responseData"]["translatedText"]
            # 有些翻譯會夾雜 <b> 之類的網頁標籤，只留最後面的文字
            meanings[word] = chinese.split(">")[-1].strip()
        except Exception:
            meanings[word] = "（查不到中文，請看例句猜猜看）"
    show_text("meaning", meanings[word])


def speak(event):
    voice = window.SpeechSynthesisUtterance.new(words[number])
    voice.lang = "en-US"
    window.speechSynthesis.speak(voice)


async def not_sure(event):
    add_to_vocab(words[number])
    await next_card()


async def i_know(event):
    word = words[number]
    if word not in known:
        known.append(word)
    if word in my_vocab:
        my_vocab.remove(word)
    save_list("known", known)
    save_list("my_vocab", my_vocab)
    await next_card()


def add_to_vocab(word):
    if word not in my_vocab:
        my_vocab.append(word)
    if word in known:
        known.remove(word)
    save_list("known", known)
    save_list("my_vocab", my_vocab)


async def next_card():
    global number
    number += 1
    if number < len(words):
        await show_card()
    else:
        start_quiz(None)


# ---------- 第四步：克漏字小測驗 ----------
def start_quiz(event):
    global number, score
    number = 0
    score = 0
    wrong_words.clear()
    show_page("page-quiz")
    show_question()


def show_question():
    answer = words[number]
    show_text("quiz-count", f"第 {number + 1} 題 / 共 {len(words)} 題")
    show_text("hint", "提示：" + meanings[answer])
    show_text("feedback", "")
    document.getElementById("next").hidden = True

    # 把例句裡的單字換成底線
    blank = []
    for w in examples[number].split():
        clean_w = w.strip(PUNCT)
        if clean_w.lower() == answer:
            w = w.replace(clean_w, "______")
        blank.append(w)
    show_text("question", " ".join(blank))

    # 隨機找 3 個錯的選項，再把正確答案插進去
    options = []
    while len(options) < 3:
        w = random.choice(words)
        if w != answer and w not in options:
            options.append(w)
    options.insert(random.randint(0, 3), answer)

    for i in range(4):
        button = document.getElementById(f"option{i}")
        button.textContent = options[i]
        button.className = "option"
        button.disabled = False


def check_answer(event):
    global score
    answer = words[number]
    choice = event.target.textContent

    for i in range(4):
        button = document.getElementById(f"option{i}")
        button.disabled = True
        if button.textContent == answer:
            button.className = "option right"

    if choice == answer:
        score += 1
        show_text("feedback", "答對了！")
    else:
        event.target.className = "option wrong"
        wrong_words.append(answer)
        add_to_vocab(answer)
        show_text("feedback", f"正確答案是 {answer}，已經加進你的生字表。")
    document.getElementById("next").hidden = False


def next_question(event):
    global number
    number += 1
    if number < len(words):
        show_question()
    else:
        show_result()


# ---------- 第五步：成績和評語 ----------
def show_result():
    percent = round(score / len(words) * 100)
    if percent >= 90:
        comment = "太棒了，這篇新聞的單字你都掌握了！"
    elif percent >= 60:
        comment = "不錯喔，再複習一次就會更熟。"
    else:
        comment = "沒關係，答錯的字下次會優先出現。"
    show_text("score", f"{percent} 分")
    show_text("comment", f"答對 {score} 題，共 {len(words)} 題。{comment}")
    if len(wrong_words) == 0:
        show_text("review", "沒有需要複習的字，換一篇新聞繼續吧！")
    else:
        show_text("review", "要再複習：" + "、".join(wrong_words))
    show_page("page-end")


# ---------- 回首頁、清空紀錄 ----------
def go_home(event):
    document.getElementById("url").value = ""
    document.getElementById("article").value = ""
    show_my_vocab()
    show_page("page-start")


def clear_record(event):
    my_vocab.clear()
    known.clear()
    save_list("my_vocab", my_vocab)
    save_list("known", known)
    show_my_vocab()


# 程式準備好了，打開按鈕
show_my_vocab()
for name in ["start", "example-button"]:
    document.getElementById(name).disabled = False
show_text("message", "")
