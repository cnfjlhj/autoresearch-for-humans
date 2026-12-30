"""Synthetic matching only: no sessions, tools, authorizations or task outcomes."""

import json
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "meta_opt"
sys.path.insert(0, str(TOOLS))
try:
    import pi_trigger_eval as evaluator
finally:
    sys.path.pop(0)

RULES = evaluator._compile_rules(
    json.loads((TOOLS / "pi_trigger_rules.json").read_text(encoding="utf-8")), set()
)


def matches(prompt):
    text = evaluator._intent_text(prompt)
    return {skill for skill, rules in RULES.items() if evaluator._matched_rule_ids(text, rules)}


class TriggerRulesTest(unittest.TestCase):
    def test_candidates_not_permissions(self):
        cases = [
            ("那就去安排实验", {"run-experiment"}),
            ("在跑了吗", {"monitor-experiment"}),
            ("跑到哪了", {"monitor-experiment"}),
            ("接着以前的再继续嘛", {"research-memory"}),
            ("继续已批准的实验，有问题先处理", {"run-experiment"}),
            ("我只想讨论，不要启动实验", set()),
            ("我希望你先别重跑实验", set()),
            ("只查实验是否启动", {"monitor-experiment"}),
            ("请问实验运行到哪了？先别重跑实验", {"monitor-experiment"}),
            ("我只想讨论实验设计，不要启动实验", {"experiment-plan"}),
            ("不要启动新实验，继续已批准的实验", {"run-experiment"}),
            ("不需要重跑实验", set()),
            ("启动实验需要什么条件？", set()),
            ("继续", set()),
            ("持续推进这个多阶段研究", {"research-pipeline"}),
            ("接着跑完已批矩阵", {"run-experiment"}),
            ("按预算推进多轮实验", {"run-experiment"}),
            ("先别按预算推进多轮实验", set()),
            ("接着上次的研究，先别重跑实验", {"research-memory"}),
            ("看看实验运行情况，先别重跑实验", {"monitor-experiment"}),
            ("只查状态，不要启动实验", {"monitor-experiment"}),
            ("run the experiment", {"run-experiment"}),
            ("do not rerun the experiment", set()),
            ("check the experiment run status", {"monitor-experiment"}),
            ("润色这段摘要，保留原意，给我 diff", {"paper-write"}),
            ("不要改论文，只核对合并表格的空缺、来源和全篇一致性", {"integrity-audit"}),
            ("检查实际 PDF 的表格有没有溢出，不要重编译", {"paper-compile"}),
            ("编译论文", {"paper-compile"}),
            ("把论文 PDF 发给我", set()),
            ("先别改论文，别编译论文", set()),
        ]
        for prompt, expected in cases:
            with self.subTest(prompt=prompt):
                self.assertEqual(matches(prompt), expected)

    def test_survey_source_and_intent_boundaries(self):
        positives = (
            '帮我查这篇论文的 DOI', '只给我这篇论文的DOI', '人类是怎么一步步认识地磁反转的？',
            '找本教材讲清楚反馈控制的直觉', '推荐一门讲统计力学的课程',
            '想从别的学科借鉴解决拥堵的机制', '蚁群觅食能给路由设计什么启发？',
            '看看开源实现为什么选这种缓存策略', '翻翻老教材，梳理熵的思想演变。',
            '不要启动实验，只用现有讲义梳理研究脉络', '别查论文，推荐两本教材',
        )
        negatives = (
            '只改缓存策略，不用调研', '给这个缓存加锁并跑测试', '按蚁群算法改路由',
            '不要检索文献，改一下错别字', '只翻译“检索论文”', '不需要推荐课程',
            '把这页教材的定义抄出来', '不要跨学科类比', '只修改研究脉络的标题',
            '现在实验跑到哪了？', 'do not search for papers',
        )
        for expected, prompts in ((True, positives), (False, negatives)):
            for prompt in prompts:
                with self.subTest(prompt=prompt):
                    self.assertEqual('research-survey' in matches(prompt), expected)
        self.assertNotIn('run-experiment', matches(positives[-2]))

    def test_long_request_and_injected_context(self):
        padding = "背景" * 12000
        self.assertEqual(matches("跑到哪了？" + padding + "。继续已批准的实验，有问题先处理"),
                         {"monitor-experiment", "run-experiment"})
        self.assertEqual(matches(padding + "。我希望你先别重跑实验"), set())
        context = "<session-history>" + padding + "启动实验</session-history>"
        self.assertEqual(matches(context + "<!-- 重跑实验 -->在跑了吗"), {"monitor-experiment"})
        # Neither a pair of keywords nor a single word may straddle a sampling cut.
        self.assertEqual(matches("背景" * 1498 + "请启动" + padding + "实验" + "背景" * 1499), set())


if __name__ == "__main__":
    unittest.main()
