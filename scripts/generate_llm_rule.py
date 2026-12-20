import argparse
import json
import os
import urllib.error
import urllib.request
from pathlib import Path


def call_llm(prompt):
    api_key = os.environ.get("LLM_API_KEY")
    api_base = os.environ.get(
        "LLM_API_BASE",
        "https://api.openai.com/v1",
    ).rstrip("/")
    model = os.environ.get("LLM_MODEL")

    if not api_key:
        raise SystemExit(
            "LLM_API_KEY is not configured."
        )

    if not model:
        raise SystemExit(
            "LLM_MODEL is not configured."
        )

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
        "temperature": 0,
        "max_tokens": 2048,
    }

    request = urllib.request.Request(
        f"{api_base}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        error_body = error.read().decode("utf-8", errors="replace")
        raise SystemExit(
            f"LLM request failed with HTTP {error.code}: {error_body}"
        ) from error
    except urllib.error.URLError as error:
        raise SystemExit(
            f"LLM connection failed: {error.reason}"
        ) from error

    if "error" in body:
        raise SystemExit(
            f"LLM provider returned an error: {body['error']}"
        )

    try:
        return body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as error:
        raise SystemExit(
            "LLM response did not contain message content."
        ) from error


def main():
    parser = argparse.ArgumentParser(
        description="Generate a Sigma rule using an LLM."
    )
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    prompt_path = Path(args.prompt)
    output_path = Path(args.output)

    prompt = prompt_path.read_text(encoding="utf-8")
    generated_rule = call_llm(prompt).strip()

    if not generated_rule:
        raise SystemExit("The LLM returned an empty response.")

    if generated_rule.startswith("```"):
        raise SystemExit(
            "The LLM returned Markdown fences. "
            "Regenerate using the prompt requirement for YAML-only output."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        generated_rule + "\n",
        encoding="utf-8",
    )

    print(f"Generated rule written to {output_path}")


if __name__ == "__main__":
    main()