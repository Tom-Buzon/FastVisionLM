import argparse, requests, sys, os, mimetypes, json
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description="CLI for fast_vlm_vision (FastVLM-0.5B)")
    p.add_argument("image", help="Path to image file")
    p.add_argument("--url", default=os.environ.get("FASTVLM_URL", "http://localhost:8000"))
    p.add_argument("--prompt", default=None)
    p.add_argument("--max-new-tokens", type=int, default=None)
    p.add_argument("--temperature", type=float, default=None)
    p.add_argument("--top-p", type=float, default=None)
    args = p.parse_args()

    img_path = Path(args.image)
    if not img_path.exists():
        print(f"Image not found: {img_path}", file=sys.stderr); sys.exit(1)

    files = {"image": (img_path.name, open(img_path, "rb"), mimetypes.guess_type(img_path.as_posix())[0] or "application/octet-stream")}
    data = {}
    if args.prompt is not None: data["prompt"] = args.prompt
    if args.max_new_tokens is not None: data["max_new_tokens"] = str(args.max_new_tokens)
    if args.temperature is not None: data["temperature"] = str(args.temperature)
    if args.top_p is not None: data["top_p"] = str(args.top_p)

    r = requests.post(args.url.rstrip("/") + "/describe", files=files, data=data, timeout=600)
    if r.status_code != 200:
        print(f"Error {r.status_code}: {r.text}", file=sys.stderr); sys.exit(2)
    print(json.dumps(r.json(), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
