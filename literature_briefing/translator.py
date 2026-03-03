"""翻译逻辑"""

import time
import logging
from typing import List
from .sources.base import Paper
from .llm.base import LLMProvider

log = logging.getLogger(__name__)

SYSTEM_PROMPT = "你是专业的学术翻译。将以下英文学术文本翻译成中文，保持术语准确。只输出译文，不要添加任何解释或前缀。"


def translate_text(llm: LLMProvider, text: str) -> tuple:
    """返回 (translated_text, success)"""
    if not text or not text.strip():
        return text, True
    try:
        result = llm.call(text, system=SYSTEM_PROMPT)
        return result, True
    except Exception as e:
        log.warning(f"翻译失败，保留原文: {e}")
        return text, False


def translate_papers(llm: LLMProvider, papers: List[Paper]) -> List[str]:
    """翻译论文列表，返回翻译失败的 source_id 列表"""
    total = len(papers)
    failed_ids = []
    for idx, p in enumerate(papers):
        log.info(f"  翻译 [{idx + 1}/{total}] {p.source_id}")
        p.title_zh, title_ok = translate_text(llm, p.title)
        time.sleep(0.2)
        abstract_raw = p.abstract
        if len(abstract_raw) > 800:
            abstract_raw = abstract_raw[:800] + "..."
        p.abstract_zh, abstract_ok = translate_text(llm, abstract_raw)
        time.sleep(0.3)
        if not title_ok or not abstract_ok:
            failed_ids.append(p.source_id)
    if failed_ids:
        log.warning(f"共 {len(failed_ids)} 篇翻译失败: {failed_ids}")
    return failed_ids
