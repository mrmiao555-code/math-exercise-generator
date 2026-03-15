#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
北师大版2024版三年级数学下册趣味练习题PDF生成器（图文版）

支持在题目中嵌入趣味插画图片，让孩子快乐学习。

用法:
    python3 generate_exercises.py --config <config_json>

config_json 新增字段:
  "illustrations": [
    {"position": "header", "path": "/path/to/header.png"},
    {"position": "before_section", "section_index": 4, "path": "/path/to/img.png"},
    {"position": "after_question", "section_index": 4, "question_index": 0, "path": "/path/to/img.png"}
  ]
"""

import json
import sys
import os

def generate_pdf(config):
    """根据配置生成PDF练习题（支持图片嵌入）"""
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        PageBreak, Image, KeepTogether
    )
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    # 注册中文字体 - 按优先级尝试
    font_paths = [
        ('/System/Library/Fonts/STHeiti Light.ttc', 0),
        ('/System/Library/Fonts/PingFang.ttc', 0),
        ('/System/Library/Fonts/Hiragino Sans GB.ttc', 0),
        ('C:/Windows/Fonts/msyh.ttc', 0),
        ('C:/Windows/Fonts/simsun.ttc', 0),
        ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 0),
        ('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 0),
    ]

    font_registered = False
    for font_path, subfont_idx in font_paths:
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont('CJKFont', font_path, subfontIndex=subfont_idx))
                font_registered = True
                break
            except Exception:
                continue

    if not font_registered:
        print("ERROR: 找不到可用的中文字体，请安装中文字体后重试。")
        sys.exit(1)

    FONT = 'CJKFont'
    PAGE_W, PAGE_H = A4
    CONTENT_W = PAGE_W - 4 * cm  # 减去左右边距

    output_path = config.get('output_path', 'exercises.pdf')

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )

    # 定义样式
    title_style = ParagraphStyle('Title', fontName=FONT, fontSize=22, alignment=1, spaceAfter=6, leading=28)
    subtitle_style = ParagraphStyle('Subtitle', fontName=FONT, fontSize=12, alignment=1, spaceAfter=20, textColor=colors.HexColor('#666666'))
    section_style = ParagraphStyle('Section', fontName=FONT, fontSize=13, spaceBefore=15, spaceAfter=10, leading=20)
    subsection_style = ParagraphStyle('SubSection', fontName=FONT, fontSize=11, spaceBefore=8, spaceAfter=8, leading=18)
    question_style = ParagraphStyle('Question', fontName=FONT, fontSize=11, leading=22, leftIndent=15, spaceAfter=10)
    spacer_style = ParagraphStyle('SpacerQ', fontName=FONT, fontSize=11, leading=22, leftIndent=15, spaceAfter=15)
    # 趣味提示/鼓励语样式
    tip_style = ParagraphStyle('Tip', fontName=FONT, fontSize=10, leading=16, alignment=1,
                               textColor=colors.HexColor('#FF6B35'), spaceBefore=5, spaceAfter=10)

    elements = []

    # ---- 构建插画索引 ----
    illustrations = config.get('illustrations', [])
    header_imgs = [il for il in illustrations if il.get('position') == 'header']
    before_section_imgs = {}
    after_question_imgs = {}
    for il in illustrations:
        if il.get('position') == 'before_section':
            before_section_imgs.setdefault(il['section_index'], []).append(il['path'])
        elif il.get('position') == 'after_question':
            key = (il['section_index'], il['question_index'])
            after_question_imgs.setdefault(key, []).append(il['path'])

    def add_image(img_path, max_width=None, max_height=None):
        """安全地添加图片，自动缩放"""
        if not os.path.exists(img_path):
            return
        if max_width is None:
            max_width = CONTENT_W
        if max_height is None:
            max_height = 10 * cm

        from reportlab.lib.utils import ImageReader
        try:
            ir = ImageReader(img_path)
            iw, ih = ir.getSize()
            ratio = min(max_width / iw, max_height / ih, 1.0)
            elements.append(Spacer(1, 6))
            elements.append(Image(img_path, width=iw*ratio, height=ih*ratio, hAlign='CENTER'))
            elements.append(Spacer(1, 6))
        except Exception as e:
            print(f"WARNING: 无法嵌入图片 {img_path}: {e}")

    # ---- 标题区 ----
    # 如果有 header 插画，先放插画
    for hi in header_imgs:
        if os.path.exists(hi['path']):
            add_image(hi['path'], max_height=6*cm)

    elements.append(Paragraph(config.get('title', '数学练习题'), title_style))
    if config.get('subtitle'):
        elements.append(Paragraph(config['subtitle'], subtitle_style))
    elements.append(Spacer(1, 8))

    # 趣味开场语
    fun_intro = config.get('fun_intro')
    if fun_intro:
        elements.append(Paragraph(fun_intro, tip_style))
        elements.append(Spacer(1, 6))

    # 学生信息栏
    if config.get('student_info', True):
        info = [['班级：_____________', '姓名：_____________', '得分：_____________']]
        t = Table(info, colWidths=[5*cm, 5*cm, 5*cm])
        t.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,-1), FONT),
            ('FONTSIZE', (0,0), (-1,-1), 11),
            ('BOTTOMPADDING', (0,0), (-1,-1), 15),
        ]))
        elements.append(t)
        elements.append(Spacer(1, 12))

    # ---- 各题型 Section ----
    for sec_idx, section in enumerate(config.get('sections', [])):
        # section 前插画
        for img_path in before_section_imgs.get(sec_idx, []):
            add_image(img_path, max_height=6*cm)

        # section 趣味引导语
        fun_tip = section.get('fun_tip')
        if fun_tip:
            elements.append(Paragraph(fun_tip, tip_style))

        elements.append(Paragraph(section['title'], section_style))

        if section['type'] == 'calculate' and 'subsections' in section:
            for sub in section['subsections']:
                if sub.get('subtitle'):
                    elements.append(Paragraph(sub['subtitle'], subsection_style))
                for q in sub.get('questions', []):
                    elements.append(Paragraph(q, question_style))
                elements.append(Spacer(1, 30))
        else:
            questions = section.get('questions', [])
            for q_idx, q in enumerate(questions):
                use_spacer = section['type'] == 'word_problem'
                elements.append(Paragraph(q, spacer_style if use_spacer else question_style))

                # question 后插画（主要用于应用题配图）
                for img_path in after_question_imgs.get((sec_idx, q_idx), []):
                    add_image(img_path, max_width=8*cm, max_height=5*cm)

                if use_spacer:
                    elements.append(Spacer(1, 30))

    # 附加题
    if config.get('bonus'):
        elements.append(Spacer(1, 15))
        bonus_tip = config['bonus'].get('fun_tip')
        if bonus_tip:
            elements.append(Paragraph(bonus_tip, tip_style))
        elements.append(Paragraph(config['bonus']['title'], section_style))
        elements.append(Paragraph(config['bonus']['question'], question_style))

    # 趣味结尾鼓励语
    fun_outro = config.get('fun_outro')
    if fun_outro:
        elements.append(Spacer(1, 20))
        elements.append(Paragraph(fun_outro, tip_style))

    doc.build(elements)
    print(f"PDF generated: {output_path}")
    return output_path


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] != '--config':
        print("Usage: python3 generate_exercises.py --config <config_json_path>")
        sys.exit(1)

    config_path = sys.argv[2]
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    generate_pdf(config)
