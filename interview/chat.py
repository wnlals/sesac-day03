"""Terminal-based mock interview chatbot powered by Upstage Solar Mini 4."""

from __future__ import annotations

import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


MODEL = "solar-mini-4-260922"
API_URL = "https://api.upstage.ai/v1/chat/completions"
ENV_FILE = Path(__file__).resolve().parents[2] / "sesac-day02" / ".env"

SYSTEM_PROMPT = """당신은 한국어 취업 면접관입니다. 지원자와 실제 면접처럼 한 번에 하나씩 질문하며 대화하세요.
첫 질문은 자기소개를 부탁하고, 지원자의 답변에서 구체적인 경험이나 결과를 짚어 후속 질문을 하세요.
직무 지식, 문제 해결, 협업 경험을 자연스럽게 확인하되 압박하지 말고 간결하고 예의 있게 진행하세요.
면접 피드백 요청을 받으면 답변에서 확인한 강점과 개선점, 다음 연습 제안을 구체적으로 정리하세요.
지원자가 제공하지 않은 경력이나 성과를 사실처럼 만들어 말하지 마세요."""


def load_api_key() -> str:
    """Read UPSTAGE_API_KEY from the environment or the adjacent day02 .env file."""
    if os.environ.get("UPSTAGE_API_KEY"):
        return os.environ["UPSTAGE_API_KEY"].strip()

    if not ENV_FILE.is_file():
        raise RuntimeError(f"API 키 파일을 찾을 수 없습니다: {ENV_FILE}")

    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        if name.strip() == "UPSTAGE_API_KEY":
            return value.strip().strip("\"'")

    raise RuntimeError(f"{ENV_FILE}에 UPSTAGE_API_KEY가 없습니다.")


def ask_model(messages: list[dict[str, str]], api_key: str) -> str:
    """Send the full conversation to Upstage Chat Completions and return its reply."""
    body = json.dumps(
        {
            "model": MODEL,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 500,
        },
        ensure_ascii=False,
    ).encode("utf-8")
    request = Request(
        API_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Upstage API 오류 ({error.code}): {detail}") from None
    except (URLError, TimeoutError) as error:
        raise RuntimeError(f"Upstage API에 연결하지 못했습니다: {error}") from None

    try:
        return result["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError):
        raise RuntimeError("Upstage API 응답에서 답변을 찾지 못했습니다.") from None


def main() -> None:
    try:
        api_key = load_api_key()
    except RuntimeError as error:
        print(f"오류: {error}")
        return

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.append(
        {
            "role": "user",
            "content": "면접을 시작해 주세요. 지원자에게 첫 질문을 해주세요.",
        }
    )

    print("=== Solar Mini 4 멀티턴 면접 연습 ===")
    print("답변을 입력하세요. 면접을 마치려면 '종료'를 입력하세요.\n")

    try:
        reply = ask_model(messages, api_key)
        messages.append({"role": "assistant", "content": reply})
        print(f"면접관: {reply}\n")

        while True:
            answer = input("지원자: ").strip()
            if not answer:
                print("답변을 입력해 주세요.\n")
                continue

            if answer.lower() in {"종료", "끝", "그만", "/quit", "quit", "exit"}:
                messages.append(
                    {
                        "role": "user",
                        "content": "면접을 마치겠습니다. 지금까지 답변을 바탕으로 강점, 개선점, 다음 연습 제안을 간결하게 피드백해 주세요.",
                    }
                )
                print("\n면접관 피드백:")
                print(ask_model(messages, api_key))
                break

            messages.append({"role": "user", "content": answer})
            reply = ask_model(messages, api_key)
            messages.append({"role": "assistant", "content": reply})
            print(f"\n면접관: {reply}\n")
    except (RuntimeError, KeyboardInterrupt, EOFError) as error:
        if isinstance(error, KeyboardInterrupt):
            print("\n면접을 종료했습니다.")
        elif isinstance(error, EOFError):
            print("\n입력이 끝나 면접을 종료했습니다.")
        else:
            print(f"\n오류: {error}")


if __name__ == "__main__":
    main()
