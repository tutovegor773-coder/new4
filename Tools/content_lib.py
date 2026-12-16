# Общая библиотека для генераторов контента (физика, позже русский и др.).
# Расчётные ответы считаются кодом, поэтому арифметические ошибки исключены.
import json, math, os, random

SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def fmt(x):
    """Число в школьной записи: 1,5; 6,6·10⁵."""
    if x == 0:
        return "0"
    a = abs(x)
    if a >= 1e5 or a < 1e-3:
        e = math.floor(math.log10(a))
        m = round(x / 10 ** e, 3)
        if abs(m) >= 10:
            m /= 10
            e += 1
        return ("%g" % m).replace(".", ",") + "·10" + str(e).translate(SUP)
    s = ("%.4f" % round(x, 4)).rstrip("0").rstrip(".")
    return s.replace(".", ",")


def q(text, right, wrong, why):
    return dict(q=text, right=right, wrong=list(wrong), why=why)


def n(text, val, unit, wrong, why):
    u = (" " + unit) if unit else ""
    return dict(q=text, right=fmt(val) + u, wrong=[fmt(w) + u for w in wrong], why=why)


def topic(tid, title, icon, summary, qs):
    return dict(id=tid, title=title, icon=icon, summary=summary, qs=qs)


def build(subject, grade, topics, out_dir):
    out_topics, total = [], 0
    for t in topics:
        items = []
        for i, it in enumerate(t["qs"], 1):
            qid = f'{t["id"]}-{i}'
            opts = [it["right"]] + it["wrong"]
            assert len(opts) == 4, (qid, "нужно ровно 4 варианта")
            assert len(set(opts)) == 4, (qid, "варианты повторяются", opts)
            rnd = random.Random(qid)
            rnd.shuffle(opts)
            items.append(dict(id=qid, q=it["q"], options=opts,
                              answer=opts.index(it["right"]), explain=it["why"]))
        total += len(items)
        out_topics.append(dict(id=t["id"], title=t["title"], icon=t["icon"],
                               summary=t["summary"], questions=items))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{subject}_{grade}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dict(subject=subject, grade=grade, topics=out_topics), f,
                  ensure_ascii=False, indent=1)
    print(f"{subject} {grade} класс: тем {len(out_topics)}, вопросов {total}")
    return total
