import base64
import random
import string
import argparse
import os
import json

# --- Optional Enhancement: YARA Integration ---
try:
    import yara
    YARA_AVAILABLE = True
except ImportError:
    YARA_AVAILABLE = False


# =========================
# Encoding / Decoding
# =========================
def base64_encode(payload):
    return base64.b64encode(payload.encode(errors="ignore")).decode()

def base64_decode(payload):
    try:
        return base64.b64decode(payload.encode()).decode(errors="ignore")
    except Exception:
        return "[ERROR] Invalid Base64 input"

def xor_cipher(payload, key):
    if not key:
        raise ValueError("XOR key is required")
    return ''.join(chr(ord(c) ^ ord(key[i % len(key)])) for i, c in enumerate(payload))

def rot13_cipher(payload):
    rot13_trans = str.maketrans(
        'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',
        'NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm'
    )
    return payload.translate(rot13_trans)


# =========================
# String Obfuscation
# =========================
def random_insert(payload, count=5):
    chars = list(payload)
    for _ in range(count):
        chars.insert(
            random.randint(0, len(chars)),
            random.choice(string.punctuation + string.digits)
        )
    return ''.join(chars)

def split_concat(payload):
    parts = [payload[i:i+3] for i in range(0, len(payload), 3)]
    return ' + '.join(f"'{p}'" for p in parts)

def reverse_transform(payload):
    return payload[::-1]

def escape_obfuscate(payload):
    return ''.join(f'\\\\x{ord(c):02x}' for c in payload)


# =========================
# Detection Engine
# =========================
def detect_payload(payload, signatures, yara_rule_path=None):
    for sig in signatures:
        if sig.lower() in payload.lower():
            return "DETECTED (Simulated)"

    if YARA_AVAILABLE and yara_rule_path and os.path.exists(yara_rule_path):
        try:
            rules = yara.compile(yara_rule_path)
            matches = rules.match(data=payload)
            if matches:
                return f"DETECTED (YARA)"
        except Exception as e:
            return f"ERROR (YARA): {str(e)}"

    return "BYPASSED"


# =========================
# Main Framework
# =========================
def main():
    parser = argparse.ArgumentParser(description="Custom Payload Encoder & Obfuscation Framework")

    parser.add_argument("--payload", help="Input payload string")
    parser.add_argument("--file", help="Path to payload file")

    parser.add_argument(
        "--methods",
        required=True,
        help="Comma-separated methods: base64,base64_decode,xor,rot13,random_insert,split_concat,reverse,escape"
    )

    parser.add_argument("--xor_key", default="key", help="XOR key")
    parser.add_argument("--signatures", default="malicious,shellcode", help="Comma-separated signatures")
    parser.add_argument("--yara", help="Optional YARA rule path")

    parser.add_argument("--shuffle", action="store_true", help="Randomize transformation order")
    parser.add_argument("--output", default="final_report.txt", help="Text report output")
    parser.add_argument("--json", default="final_report.json", help="JSON report output")

    args = parser.parse_args()

    # =========================
    # Load Payload
    # =========================
    if args.file and os.path.exists(args.file):
        with open(args.file, "r", errors="ignore") as f:
            payload = f.read()
    elif args.payload:
        payload = args.payload
    else:
        print("[!] Provide --payload or --file")
        return

    methods = [m.strip().lower() for m in args.methods.split(",")]
    signatures = [s.strip() for s in args.signatures.split(",")]

    if args.shuffle:
        random.shuffle(methods)

    report_data = []
    text_report = []

    # Original check
    original_status = detect_payload(payload, signatures, args.yara)
    report_data.append({
        "stage": "original",
        "payload": payload,
        "status": original_status
    })

    text_report.append("Payload Obfuscation Report")
    text_report.append("=" * 35)
    text_report.append(f"Original Payload:\n{payload}")
    text_report.append(f"Status: {original_status}\n")

    current = payload
    bypassed = 0

    # =========================
    # Transformation Pipeline
    # =========================
    for method in methods:
        if method == "base64":
            current = base64_encode(current)
        elif method == "base64_decode":
            current = base64_decode(current)
        elif method == "xor":
            current = xor_cipher(current, args.xor_key)
        elif method == "rot13":
            current = rot13_cipher(current)
        elif method == "random_insert":
            current = random_insert(current)
        elif method == "split_concat":
            current = split_concat(current)
        elif method == "reverse":
            current = reverse_transform(current)
        elif method == "escape":
            current = escape_obfuscate(current)
        else:
            continue

        status = detect_payload(current, signatures, args.yara)
        if status == "BYPASSED":
            bypassed += 1

        report_data.append({
            "stage": method,
            "payload": current,
            "status": status
        })

        text_report.append(f"[{method.upper()}]")
        text_report.append(f"Result:\n{current}")
        text_report.append(f"Status: {status}\n")

    effectiveness = (bypassed / len(methods)) * 100 if methods else 0

    text_report.append(f"Effectiveness: {bypassed}/{len(methods)} Bypassed ({effectiveness:.2f}%)")

    # =========================
    # Save Reports
    # =========================
    with open(args.output, "w", encoding="utf-8") as f:
        f.write("\n".join(text_report))

    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({
            "effectiveness": effectiveness,
            "results": report_data
        }, f, indent=4)

    print("\n".join(text_report))
    print(f"\n[+] Text report saved to {args.output}")
    print(f"[+] JSON report saved to {args.json}")


if __name__ == "__main__":
    main()
