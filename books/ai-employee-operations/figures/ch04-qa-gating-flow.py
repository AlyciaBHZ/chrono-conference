"""The Q&A gate: verified answers go out with sources; anything else is logged and handed to a person."""

SIZE = (358, 437)
ALT = {
    "zh": "对外提问先对照核验口径：答问的人用 30 题口径库，前厅 AI 员工用各自获准的资料。命中时照核验答案回答，"
          "给出准确日期和来源；没命中时先检查公开披露红线（融资、夸大、未验证声明），再记下原话交给人，"
          "对外来信统一走 contact@chrono-ai.fun。",
    "en": "An incoming question is checked against verified answers: people answering use the 30-question "
          "reference, and the front-desk AI employees use their own approved sources. A match gets the verified "
          "answer with an exact date and source. Anything else is checked against the disclosure redlines for "
          "funding, hype and unverified claims, then logged word for word and handed to a person; outside mail "
          "goes to contact@chrono-ai.fun.",
}

QUESTIONS = 30


def draw(fig):
    t = fig.t
    assert QUESTIONS == 30
    incoming = fig.box(179, 8, t("对外提问", "Incoming question"), "edge", w=304, size=15)
    fig.arrow(*incoming.bottom, 179, 60, "dim", 1.4, head=7)
    fig.polygon([(179, 60), (343, 121), (179, 182), (15, 121)], "blue",
                color="blue", fill_opacity=0.10)
    fig.text(179, 107, t("核验口径", "Verified answers"), size=15,
             weight=600, anchor="middle", middle=True)
    fig.text(179, 131, t(f"命中 {QUESTIONS} 题或获准资料？", f"In the {QUESTIONS} or approved sources?"),
             size=14, anchor="middle", middle=True)
    for x, color, label in [(89, "cyan", t("是", "YES")), (269, "dim", t("否", "NO"))]:
        fig.curve_arrow([(179, 182), (179, 199), (x, 199), (x, 237)],
                        color, 1.6, head=7)
        fig.text(x + 10, 218, label, size=13, color=color, weight=600, middle=True)
    fig.rect(8, 237, 162, 109, color="cyan", fill="panel", rx=6, width=1.6)
    fig.lines(89, 263, [t("照核验答案答", "Verified answer"), t("准确日期", "Exact date"),
                       t("注明来源", "Cited source")],
              size=14, leading=1.7, anchor="middle", middle=True)
    fig.rect(188, 237, 162, 109, color="edge", fill="panel", rx=6)
    fig.text(269, 254, t("披露红线检查", "Disclosure check"), size=14, weight=600, anchor="middle", middle=True)
    fig.lines(269, 278, [t("不披露融资", "No funding claims"), t("不夸大", "No hype"),
                        t("不作未验证声明", "No unverified claims")],
              size=13, leading=1.65, color="dim", anchor="middle", middle=True)
    fig.arrow(269, 346, 269, 370, "dim", 1.6, head=7)
    fig.rect(8, 370, 342, 59, color="blue", fill="panel", rx=6, width=1.6)
    fig.text(179, 387, t("记下原话，交给人", "Log it, hand to a person"), size=15, weight=600, anchor="middle", middle=True)
    fig.text(179, 412, "contact@chrono-ai.fun",
             size=14, color="blue", anchor="middle", middle=True)
