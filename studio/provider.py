"""Optional network boundary. Rendering never imports this module."""

import hashlib
import json
import os
import subprocess
from urllib import error, parse, request

from .common import ROOT, read_text, save
from .story import require, validate


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def post(route, body):
    base = os.environ["STUDIO_API_BASE"].rstrip("/")
    endpoint = parse.urlsplit(base)
    require(
        endpoint.scheme == "https"
        or (
            endpoint.scheme == "http" and endpoint.hostname in ("127.0.0.1", "localhost", "::1")
        ),
        "Use HTTPS or loopback",
    )
    require(
        endpoint.hostname
        and not (endpoint.query or endpoint.fragment or endpoint.username or endpoint.password),
        "Invalid provider URL",
    )
    headers = {"Content-Type": "application/json"}
    key = os.getenv("STUDIO_API_KEY")
    if key:
        headers["Authorization"] = "Bearer " + key
    req = request.Request(base + "/" + route, data=json.dumps(body).encode(), headers=headers)
    try:
        with request.build_opener(NoRedirect()).open(req, timeout=120) as resp:
            chunk = resp.read(32 * 1024**2 + 1)
            require(len(chunk) <= 32 * 1024**2, "Provider response exceeds 32 MiB")
            return chunk
    except error.HTTPError as exc:
        raise RuntimeError(f"Provider HTTP {exc.code}. No retry was made.") from None


def draft(source, dest, language):
    require(not dest.exists(), "Choose a fresh name for the draft")
    prompt = read_text(ROOT / "prompts/story.md")
    body = {
        "model": os.environ["STUDIO_TEXT_MODEL"],
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": prompt + "\nOutput language code: " + language,
            },
            {"role": "user", "content": read_text(source)},
        ],
    }
    result = json.loads(post("chat/completions", body))
    ep = validate(json.loads(result["choices"][0]["message"]["content"]))
    require(ep["language"] == language, "Wrong language returned")
    dest.mkdir(parents=True)
    save(dest / "story.json", ep)
    print("Review", dest / "story.json", "before generating speech.")


def voice(src, ep):
    folder = src / "audio"
    folder.mkdir(exist_ok=True)
    jobs = []
    for k, row in enumerate(ep["turns"], 1):
        require(
            not (src / (row["speaker"] + ".wav")).exists(),
            "Role recordings already supplied",
        )
        path = folder / (str(k) + ".wav")
        profile = os.environ["STUDIO_VOICE_" + row["speaker"].upper()]
        body = {
            "model": os.environ["STUDIO_SPEECH_MODEL"],
            "input": row["text"],
            "voice": profile,
            "response_format": "wav",
        }
        sig = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        receipt = path.with_suffix(".sha256")
        if path.exists():
            require(
                receipt.exists() and read_text(receipt).strip() == sig,
                f"Refusing to replace take {k}. Move it aside to regenerate.",
            )
            continue
        jobs.append((body, path, receipt, sig))
    for body, path, receipt, sig in jobs:
        data = post("audio/speech", body)
        require(data[:4] == b"RIFF" and data[8:12] == b"WAVE", "Expected WAV audio")
        tmp = path.with_suffix(".part.wav")
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "wav",
                "-i",
                "pipe:0",
                "-ac",
                "1",
                "-ar",
                "24000",
                "-c:a",
                "pcm_s16le",
                tmp,
            ],
            input=data,
            check=True,
        )
        tmp.replace(path)
        receipt.write_text(sig + "\n", encoding="ascii")
        print("Saved", path.name)
