"""Common-sense evidence gathering node — calls DeepSeek to analyse the claim."""

import logging
import os

import requests
from deerflow.agents.rumor_agent.state import RumorState, extract_user_text

logger = logging.getLogger(__name__)

ANALYSIS_PROMPT = (
    "你是一位严谨的事实核查分析师。请从常识和逻辑角度分析以下言论的真实性。\n"
    "要求：\n"
    "1. 列出支持该言论的依据（如果有）\n"
    "2. 列出反驳该言论的依据（如果有）\n"
    "3. 指出该言论中可能存在的逻辑漏洞或夸大之处\n"
    "4. 不要给出最终结论，只提供分析依据\n"
    "请用中文回答，条理清晰。"
)


def _call_deepseek(claim: str) -> str:
    """Call DeepSeek API directly via HTTP to gather analysis."""
    api_key = os.getenv("DEEPSEEK_API_KEY", "")
    url = "https://api.deepseek.com/v1/chat/completions"

    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": ANALYSIS_PROMPT},
                {"role": "user", "content": claim},
            ],
            "max_tokens": 1024,
            "temperature": 0.3,
        },
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def common_sense_node(state: RumorState) -> dict:
    """Call DeepSeek to gather common-sense evidence about the claim."""
    user_msg = extract_user_text(state)
    logger.info("common_sense_node: analysing claim: %s", user_msg[:80])

    try:
        evidence = _call_deepseek(user_msg)
        logger.info("common_sense_node: gathered %d chars of evidence", len(evidence))
    except Exception as e:
        logger.error("common_sense_node: DeepSeek call failed: %s", e)
        evidence = f"（DeepSeek 分析失败：{e}）"

    return {"gathered_evidence": evidence}
