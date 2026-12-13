import re

import jieba
from jieba import analyse


STOP_WORDS = {
    "一个", "我们", "你们", "他们", "这个", "那个", "自己", "没有", "不是", "就是",
    "但是", "因为", "所以", "如果", "还是", "非常", "比较", "真的", "可以", "感觉",
    "而且", "然后", "已经", "现在", "这里", "那里", "什么", "怎么", "很多", "一下",
}


def extract_keywords(texts: list[str], top_k: int = 12) -> list[dict]:
    joined = "。".join(text.strip() for text in texts if text.strip())
    if not joined:
        return []

    tokens = [token.strip() for token in jieba.cut(joined) if token.strip()]
    candidates = set(tokens)
    weighted = analyse.extract_tags(joined, topK=top_k * 3, withWeight=True)
    results = []
    for word, weight in weighted:
        if word in STOP_WORDS or len(word) < 2 or not re.search(r"[\u4e00-\u9fff]", word):
            continue
        if word not in candidates:
            continue
        results.append({"word": word, "weight": round(float(weight), 4)})
        if len(results) == top_k:
            break
    return results
