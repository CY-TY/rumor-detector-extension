"""Final judgement node — fine-tuned model verdict + DeepSeek explanation."""

import logging
import os

import requests
from langchain_core.messages import AIMessage

from deerflow.agents.rumor_agent.state import RumorState, extract_user_text

logger = logging.getLogger(__name__)

MODEL_INSTRUCTION = (
    "You are a professional rumor detection assistant. "
    "Determine whether the following text is a rumor. "
    "You must strictly output only one of the following options: "
    "'Yes', 'No', or 'Unknown'. "
    "If there is not enough information to verify the claim, output 'Unknown'."
)

VERDICT_MAP = {"yes": "谣言", "no": "非谣言", "unknown": "存疑"}
CONFIDENCE_MAP = {"yes": "85", "no": "90", "unknown": "50"}

EXPLAIN_PROMPT = (
    "你是一位专业的谣言检测报告撰写员。\n"
    "根据以下信息，撰写一段简洁有力的解释（3-5句话），说明为什么该言论被判定为该结论。\n"
    "要求：结合分析依据，语言专业、客观，不要重复罗列证据，直接给出推理过程。"
)


def _call_finetuned_model(claim: str) -> str:
    """Call the fine-tuned classifier → returns 'Yes'/'No'/'Unknown'."""
    base_url = os.getenv("RUMOR_MODEL_BASE_URL", "http://localhost:8000/v1")
    resp = requests.post(
        f"{base_url}/chat/completions",
        json={
            "model": "trained_model",
            "messages": [
                {"role": "system", "content": MODEL_INSTRUCTION},
                {"role": "user", "content": claim},
            ],
            "max_tokens": 16,
            "temperature": 0.1,
        },
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()


def _call_deepseek_explain(claim: str, verdict_cn: str, evidence: str) -> str:
    """Call DeepSeek to generate a human-readable explanation."""
    api_key = os.getenv("DEEPSEEK_API_KEY", "")
    resp = requests.post(
        "https://api.deepseek.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": EXPLAIN_PROMPT},
                {"role": "user", "content": (
                    f"待检测言论：{claim}\n"
                    f"判定结论：{verdict_cn}\n"
                    f"分析依据：\n{evidence}"
                )},
            ],
            "max_tokens": 512,
            "temperature": 0.3,
        },
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def _parse_verdict(raw: str) -> tuple[str, str]:
    token = raw.strip().strip("'\"").lower()
    for key in VERDICT_MAP:
        if key in token:
            return VERDICT_MAP[key], CONFIDENCE_MAP[key]
    return "存疑", "50"


def judge_node(state: RumorState) -> dict:
    """Two-step: fine-tuned model verdict + DeepSeek explanation."""
    user_msg = extract_user_text(state)
    evidence = state.get("gathered_evidence", "暂无额外分析依据")
    category = state.get("rumor_category", "common_sense")
    category_label = {"common_sense": "常识型", "factual": "事实型", "professional": "专业型"}.get(category, category)

    # Step 1: fine-tuned model verdict
    try:
        raw_label = _call_finetuned_model(user_msg)
        verdict_cn, confidence = _parse_verdict(raw_label)
        logger.info("judge_node: verdict=%s (raw=%r)", verdict_cn, raw_label)
    except Exception as e:
        logger.error("judge_node: fine-tuned model failed: %s", e)
        raw_label, verdict_cn, confidence = "error", "模型不可用", "N/A"

    # Step 2: DeepSeek explanation
    try:
        explanation = _call_deepseek_explain(user_msg, verdict_cn, evidence)
        logger.info("judge_node: explanation generated (%d chars)", len(explanation))
    except Exception as e:
        logger.warning("judge_node: DeepSeek explain failed: %s", e)
        explanation = f"微调模型判定该言论为「{verdict_cn}」。（详细解释生成失败：{e}）"

    report = f"""## 谣言检测结果

**待检测言论**：{user_msg}

**结论**：{verdict_cn}
**置信度**：{confidence}%
**分类**：{category_label}

### 分析依据
{evidence}

### 解释
{explanation}"""

    return {"messages": [AIMessage(content=report)]}
