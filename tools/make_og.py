from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
F = "/workspace/fonts/"
ink = (11, 18, 32)
deep = (55, 48, 163)
base = (67, 56, 202)
soft = (224, 231, 255)
cream = (247, 247, 253)


def font(size, weight=700):
    return ImageFont.truetype(F + "NotoSansKR-%s.ttf" % weight, size)


img = Image.new("RGB", (W, H), base)
d = ImageDraw.Draw(img)

for y in range(H):
    t = y / H
    r = int(67 + (45 - 67) * t)
    g = int(56 + (40 - 56) * t)
    b = int(202 + (160 - 202) * t)
    d.line([(0, y), (W, y)], fill=(r, g, b))

d.text((82, 108), "5분 읽씹부터 맞팔 끊기까지", font=font(32, 500), fill=soft)
d.text((78, 158), "SNS·단톡방 논쟁", font=font(88, 700), fill=(255, 255, 255))
d.text((84, 292), "카톡은 안 보는데 인스타는 하는 친구", font=font(34, 500), fill=(232, 234, 255))
d.text((84, 340), "단톡방 공지 무응답 · 스토리 캡처", font=font(34, 500), fill=(232, 234, 255))
d.text((84, 388), "모임에서 폰만 보는 친구", font=font(34, 500), fill=(232, 234, 255))
d.text((84, 480), "사연 90개 · 찬반 투표 · 폰 하나로", font=font(38, 700), fill=(255, 255, 255))
d.text((84, 542), "sns-debate.pages.dev", font=font(28, 500), fill=(199, 210, 254))

x0, y0, x1, y1 = 800, 90, 1140, 600
d.rounded_rectangle([x0 + 6, y0 + 10, x1 + 6, y1 + 10], radius=26, fill=(39, 32, 120))
d.rounded_rectangle([x0, y0, x1, y1], radius=26, fill=cream)

pad = 26
d.text((x0 + pad, y0 + 22), "카톡", font=font(21, 500), fill=(107, 114, 128))
d.rounded_rectangle([x0 + pad, y0 + 52, x1 - 74, y0 + 118], radius=16, fill=(255, 255, 255), outline=(199, 210, 254), width=2)
d.text((x0 + pad + 16, y0 + 70), "주말에 뭐 해?", font=font(25, 700), fill=ink)

d.rounded_rectangle([x0 + 74, y0 + 130, x1 - pad, y0 + 194], radius=16, fill=base)
d.text((x0 + 94, y0 + 148), "읽음 · 5분째", font=font(25, 700), fill=(255, 255, 255))

d.text((x0 + pad, y0 + 216), "그다음 날", font=font(20, 500), fill=(107, 114, 128))
d.text((x0 + pad, y0 + 244), "인스타엔 새 사진", font=font(23, 700), fill=ink)
d.text((x0 + pad, y0 + 278), "스토리도 봤음", font=font(23, 700), fill=ink)

py = y0 + 338
d.rounded_rectangle([x0 + pad, py, x1 - pad, py + 46], radius=999, fill=base)
d.text((x0 + pad + 22, py + 11), "A: 답을 기다린다", font=font(21, 700), fill=(255, 255, 255))
py2 = y0 + 396
d.rounded_rectangle([x0 + pad, py2, x1 - pad, py2 + 46], radius=999, fill=(180, 83, 9))
d.text((x0 + pad + 22, py2 + 11), "B: 바로 답해야", font=font(21, 700), fill=(255, 255, 255))

img.save("/workspace/apps/sns-debate/og.png", "PNG", optimize=True)
print("saved", img.size)
