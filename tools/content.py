# -*- coding: utf-8 -*-
"""SNS·단톡방 논쟁 — 콘텐츠 설정과 사연 조립"""

from items_a import ITEMS_A
from items_b import ITEMS_B

SITE_KEY = "sns-debate"
BADGE_ALL = "전체"

FACETS = [
    ("all", "전체"),
    ("group", "단톡방"),
    ("reply", "읽씹·답장"),
    ("feed", "인스타·SNS"),
    ("manner", "만남·예절"),
]

ITEMS = ITEMS_A + ITEMS_B
