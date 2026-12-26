#!/usr/bin/env python3
"""adfrad wordmark generator — Qwen-Image 2.1 int8 (the text-capable model here).

Adapted from duckgoesquack's queue_variations.py (same proven Qwen graph and
sanity discipline) but: landscape sizes, wordmark routes, and a prompt that
spells the string out letter-by-letter because diffusion WILL otherwise write
'adfras' or 'adrad'.

Stdlib only. Needs ComfyUI on 127.0.0.1:8188.

    ~/.venvs/dgq/bin/python queue_logo.py --dry-run
    ~/.venvs/dgq/bin/python queue_logo.py --stage draft
    ~/.venvs/dgq/bin/python queue_logo.py --stage final --routes B C
"""
from __future__ import annotations
import argparse, itertools, json, shutil, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path

SERVER = "http://127.0.0.1:8188"
OUT_ROOT_LOCAL = Path(__file__).resolve().parent / "out"
COMFY_OUT = Path("/home/adam/ComfyUI-Shared/output")

WORD = "adfrad"
SPELL = ("The word is spelled letter by letter, in this exact order: "
         "a, then d, then f, then r, then a, then d. Six letters total. "
         "All six are lowercase. There are no other letters, no uppercase, "
         "no missing letter, no doubled letter, no accent.")

PALETTES = {
    "ink-on-paper": dict(bg="#FAFAF8", bgname="warm off-white paper",
                         ink="#141414", inkname="near-black ink"),
    "paper-on-ink": dict(bg="#141414", bgname="near-black ink",
                         ink="#FAFAF8", inkname="warm off-white"),
}

STYLE = (
    "A clean logotype: the single lowercase word \"{word}\" rendered as crisp "
    "professional lettering, horizontally centred, occupying about 70 percent "
    "of the canvas width on a plain flat {bgname} background field, hex {bg}. "
    "The letters are filled a single flat {inkname}, hex {ink}. "
    "Exactly two colours in the whole image: the background field and the "
    "lettering. No other colour, in particular no grey, no white where the "
    "background is dark, no second accent colour. "
    "Flat vector graphic only: no gradients, no shading, no drop shadow, no "
    "bevel, no 3D, no texture, no photographic elements, no background scenery, "
    "no border, no frame. " + SPELL +
    " The word must be spelled exactly \"{word}\" and be perfectly legible. "
    "No watermark, no signature. Wide landscape composition."
)

NEGATIVE = (
    "misspelled word, wrong spelling, extra letter, missing letter, doubled "
    "letter, uppercase letter, capital letter, wrong letter order, gibberish "
    "text, random letters, watermark, signature, gradient, drop shadow, bevel, "
    "emboss, glow, 3d render, clay, photograph, texture, noise, grain, "
    "background scenery, border, frame, picture frame, extra colours, grey, "
    "multiple words, sentence, tagline"
)

# route -> (slug, style paragraph, [3 variations])
ROUTES = {
    "A": ("grotesque-monoline",
        "STYLE: a geometric lowercase grotesque sans-serif, strict uniform "
        "monoline stroke weight on every stem and bowl, perfectly round bowls "
        "on the a and d, single-storey a, tight but open letter spacing. Swiss, "
        "neutral, timeless.",
        ["standard geometric grotesque, moderate weight",
         "slightly heavier weight, generous counters",
         "light weight, wide open spacing"]),
    "B": ("mirror-bowls",
        "STYLE: a geometric lowercase where the round bowl of the a and the "
        "round bowl of the d are the SAME circle shape mirrored, and the two "
        "straight stems sit on one vertical rhythm. The symmetry of a...d is "
        "the whole idea: calm, deliberate, mirrored.",
        ["the mirror is subtle and purely typographic",
         "the a and d bowls are joined by a shared baseline bar",
         "the two stems of a and d are extra tall, emphasising the mirror"]),
    "C": ("terminal",
        "STYLE: a monospaced lowercase coding font, like a terminal prompt; "
        "each letter sits in an equal-width cell. Immediately after the word "
        "there is a solid rectangular block cursor (a thick underscore bar) "
        "as if the word were typed at a shell. Technical, wry, developer.",
        ["plain monospace word with a block cursor after it",
         "the block cursor is a different subtle accent is forbidden; keep two "
         "colours, so instead make the cursor slightly taller than the letters",
         "monospace with a very slightly rounded terminal on each stroke"]),
    "D": ("rounded-heavy",
        "STYLE: a soft, friendly, heavy rounded lowercase; every stroke "
        "terminal is a full round cap, the counters of a, d and f stay "
        "generous and open. Approachable, warm, still professional.",
        ["heavy rounded, standard spacing",
         "extra-heavy rounded with tight spacing",
         "rounded with a subtly larger x-height"]),
    "E": ("condensed-industrial",
        "STYLE: a narrow condensed lowercase, tall and quiet, with tiny "
        "stencil-like gaps where a stroke would normally join; the f ascender "
        "is the tallest element. Technical, understated, engineered.",
        ["condensed with subtle stencil gaps",
         "condensed, no gaps, sharp flat terminals",
         "condensed with the f ascender noticeably taller than the other caps"]),
    "F": ("signature-stroke",
        "STYLE: a clean lowercase grotesque where exactly ONE letter carries "
        "a single signature detail and every other letter is plain. Only one "
        "idea, restrained.",
        ["the crossbar of the f extends left into a short underline beneath "
         "the first letters",
         "the ascender of the final d curves gently forward like a hook",
         "the bowl of the first a has a small open aperture cut in it"]),
}

def graph_qwen(pos, neg, seed, w, h, prefix):
    """Qwen-Image 2.1 int8 convrot — the only reliable text renderer on this box.
    ManualSigmas + CFGGuider path (plain KSampler does not reproduce the template)."""
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_2.1_int8_convrot.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_8b_int8_convrot.safetensors", "type": "qwen_image"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_2.1_vae_bf16.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": pos, "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["2", 0]}},
        "6": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "7": {"class_type": "CFGGuider", "inputs": {"model": ["1", 0], "positive": ["4", 0], "negative": ["5", 0], "cfg": 1.0}},
        "8": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "9": {"class_type": "ManualSigmas", "inputs": {"sigmas": "1.0, 0.978453, 0.95418, 0.926626, 0.89508, 0.845148, 0.704534, 0.414568, 0"}},
        "10": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "11": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["10", 0], "guider": ["7", 0], "sampler": ["8", 0], "latent_image": ["6", 0], "sigmas": ["9", 0]}},
        "12": {"class_type": "VAEDecode", "inputs": {"samples": ["11", 0], "vae": ["3", 0]}},
        "13": {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": f"adfrad/{prefix}"}},
    }

STAGES = {"draft": (1152, 640), "final": (1328, 768)}  # final = max stable int8 size

def free_memory():
    try:
        req = urllib.request.Request(f"{SERVER}/free",
            data=json.dumps({"unload_models": True, "free_memory": True}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=60)
    except Exception as e:
        print(f"note: free failed ({e})", file=sys.stderr)

def post_prompt(graph, cid):
    body = json.dumps({"prompt": graph, "client_id": cid}).encode()
    req = urllib.request.Request(f"{SERVER}/prompt", data=body,
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)["prompt_id"]
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ComfyUI rejected workflow ({e.code}):\n{e.read().decode()[:1500]}")

def wait(pid, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        with urllib.request.urlopen(f"{SERVER}/history/{pid}", timeout=30) as r:
            hist = json.load(r)
        if pid in hist:
            rec = hist[pid]
            if rec.get("status", {}).get("status_str") == "error":
                raise RuntimeError(f"{pid[:8]} errored: {json.dumps(rec.get('status'))[:400]}")
            if rec.get("outputs"):
                return rec
        time.sleep(1.0)
    raise TimeoutError(f"{pid[:8]} timeout")

def sanity(path):
    try:
        from PIL import Image
    except ImportError:
        return True, "no-pill"
    with Image.open(path) as im:
        im = im.convert("RGB")
        n = len(im.getcolors(maxcolors=1_000_000) or [])
    if n > 30_000: return False, f"noise? {n} colours"
    if n < 8: return False, f"blank? {n} colours"
    return True, f"{n} colours"

def build_jobs(args):
    routes = args.routes or list(ROUTES)
    pals = args.inversions or list(PALETTES)
    jobs = []
    for code in routes:
        slug, style, variations = ROUTES[code]
        vlist = [(f"v{n+1}", v) for n, v in enumerate(variations)]
        want = args.variations or [v[0] for v in vlist]
        for (vtag, vdesc), pal_name in itertools.product(vlist, pals):
            if vtag not in want: continue
            pal = PALETTES[pal_name]
            prompt = (STYLE.format(word=WORD, **pal) + " " + style + " " +
                      "VARIATION: " + vdesc + ".")
            jobs.append({"id": f"{code}{vtag}-{pal_name}", "route": code, "slug": slug,
                         "vtag": vtag, "palette": pal_name, "prompt": prompt,
                         "negative": NEGATIVE, "seed": (args.seed + len(jobs)*7919) % (2**63)})
    return jobs

def main():
    global SERVER
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=STAGES, default="draft")
    ap.add_argument("--routes", nargs="*")
    ap.add_argument("--variations", nargs="*")
    ap.add_argument("--inversions", nargs="*", choices=list(PALETTES))
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--seed", type=int, default=20261226)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--server", default=SERVER)
    ap.add_argument("--out", default=str(OUT_ROOT_LOCAL))
    args = ap.parse_args()
    SERVER = args.server
    out_dir = Path(args.out) / f"_{args.stage}"

    jobs = build_jobs(args)
    if args.limit: jobs = jobs[:args.limit]
    w, h = STAGES[args.stage]
    print(f"stage={args.stage} {w}x{h} jobs={len(jobs)}")
    if args.dry_run:
        for j in jobs: print(f"  {j['id']}")
        print(f"\nsample prompt:\n{jobs[0]['prompt']}\n")
        return

    cid = uuid.uuid4().hex
    free_memory()
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time(); done = failed = 0
    for i, j in enumerate(jobs, 1):
        for s in range(args.seeds):
            seed = j["seed"] + s * 104729
            prefix = f"{j['route']}-{j['slug']}/{j['id']}_s{seed}"
            graph = graph_qwen(j["prompt"], j["negative"], seed, w, h, prefix)
            tag = f"[{i}/{len(jobs)}] {j['id']}"
            try:
                pid = post_prompt(graph, cid)
                rec = wait(pid)
                for node in rec.get("outputs", {}).values():
                    for img in node.get("images", []):
                        src = COMFY_OUT / img.get("subfolder","") / img["filename"]
                        if not src.exists(): continue
                        dest_dir = out_dir / f"{j['route']}-{j['slug']}"
                        dest_dir.mkdir(parents=True, exist_ok=True)
                        dest = dest_dir / img["filename"]
                        shutil.copy2(src, dest)
                        ok, why = sanity(dest)
                        if ok:
                            done += 1; print(f"{tag} OK {dest.name} ({why})", flush=True)
                        else:
                            rej = out_dir / "_rejected"; rej.mkdir(exist_ok=True)
                            shutil.move(str(dest), rej / dest.name)
                            print(f"{tag} REJECTED {dest.name}: {why}", flush=True)
            except (RuntimeError, TimeoutError) as e:
                failed += 1; print(f"{tag} FAILED {e}", flush=True)
    print(f"\n{done} images in {out_dir} ({failed} failures, {time.time()-t0:.0f}s)")

if __name__ == "__main__":
    main()
