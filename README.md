# 三年级数学下册趣味练习题生成器

北师大版2024版小学三年级数学下册趣味图文出题工具 - QoderWork Skill

## 功能介绍

根据单元、知识点、难度和题型自动生成练习题，配合趣味卡通插画，输出图文并茂的PDF。

## 支持的单元

- 整数乘法
- 图形的运动
- 周长
- 质量单位（千克、克、吨）
- 整数除法
- 关系与规律
- 数据的整理与表示

## 支持的题型

- 填空题
- 判断题
- 选择题
- 口算题
- 竖式计算
- 估算题
- 应用题

## 使用方法

将此 skill 放入 QoderWork 的 skills 目录即可使用：

```bash
# 克隆到 QoderWork skills 目录
git clone https://github.com/YOUR_USERNAME/math-exercise-generator.git ~/.qoderwork/skills/math-exercise-generator
```

## 文件结构

```
math-exercise-generator/
├── SKILL.md                      # Skill 主配置和工作流程
├── scripts/
│   └── generate_exercises.py     # PDF 生成脚本
└── references/
    └── knowledge-base.md         # 完整知识库与题库
```

## 依赖

- Python 3
- reportlab

## License

MIT
