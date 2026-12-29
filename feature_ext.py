"""Extract lexical URL features from the PhiUSIIL dataset.

Usage:
    python feature_ext.py [input_csv] [output_csv]

Defaults: phiusiiL_phishing_url_dataset.csv -> phiusiil_features.csv
Output label: 1 = phishing, 0 = legitimate (the original PhiUSIIL label is reversed).
"""
import ipaddress
import sys
from urllib.parse import urlsplit

import pandas as pd

COUNT_CHARS = {
    ".": "dot", "-": "hyphen", "_": "underscore", "/": "slash", "?": "qmark",
    "=": "equals", "&": "ampersand", "@": "at", "%": "percent", "~": "tilde",
    "+": "plus",
}

# Common two-level public suffixes, so "bbc.co.uk" isn't counted as having a subdomain.
TWO_LEVEL_SUFFIXES = {
    "co.uk", "org.uk", "ac.uk", "gov.uk", "co.in", "org.in", "ac.in", "gov.in",
    "com.au", "net.au", "org.au", "edu.au", "co.jp", "ne.jp", "or.jp", "ac.jp",
    "com.br", "com.cn", "com.mx", "co.za", "co.kr", "com.tr", "com.ar",
    "co.nz", "com.sg", "com.hk", "com.tw", "co.id", "com.my", "com.pk",
}


def _split(url: str):
    # urlsplit needs a scheme to recognise the hostname
    url = url if "://" in url else "http://" + url
    try:
        return urlsplit(url)
    except ValueError:
        # malformed URL, e.g. unbalanced IPv6 brackets: drop the brackets and parse the rest
        return urlsplit(url.replace("[", "").replace("]", ""))


def count_subdomains(hostname: str) -> int:
    if not hostname:
        return 0
    try:
        ipaddress.ip_address(hostname)
        return 0
    except ValueError:
        pass
    labels = [p for p in hostname.split(".") if p]
    suffix_len = 2 if ".".join(labels[-2:]) in TWO_LEVEL_SUFFIXES else 1
    # labels left after removing the public suffix and the registered name
    return max(len(labels) - suffix_len - 1, 0)


def extract_features(url: str) -> dict:
    url = str(url).strip()
    parts = _split(url)
    hostname = parts.hostname or ""
    path = parts.path
    query = parts.query

    n = len(url)
    digits = sum(c.isdigit() for c in url)
    letters = sum(c.isalpha() for c in url)
    special = n - digits - letters

    feats = {
        "url_length": n,
        "hostname_length": len(hostname),
        "path_length": len(path),
        "query_length": len(query),
    }
    for ch, name in COUNT_CHARS.items():
        feats[f"count_{name}"] = url.count(ch)

    feats.update({
        "num_subdomains": count_subdomains(hostname),
        "num_digits": digits,
        "num_letters": letters,
        "num_special": special,
        "digit_ratio": digits / n if n else 0.0,
        "letter_ratio": letters / n if n else 0.0,
        "special_ratio": special / n if n else 0.0,
        "path_depth": len([s for s in path.split("/") if s]),
        "num_query_params": len([p for p in query.split("&") if p]),
    })
    return feats


def main(in_path="phiusiiL_phishing_url_dataset.csv", out_path="phiusiil_features.csv",label_cell_name = "label"):
    df = pd.read_csv(in_path, usecols=["URL", label_cell_name])
    # PhiUSIIL: 1 = legitimate, 0 = phishing  ->  reverse so 1 = phishing
    df[label_cell_name] = 1 - df[label_cell_name]

    features = pd.DataFrame([extract_features(u) for u in df["URL"]])
    out = pd.concat([df[["URL"]], features, df[[label_cell_name]]], axis=1)
    out.to_csv(out_path, index=False)

    print(f"Wrote {out.shape[0]} rows x {out.shape[1]} columns to {out_path}")
    print("Label counts (1 = phishing, 0 = legitimate):")
    print(out[label_cell_name].value_counts().to_string())


if __name__ == "__main__":
    main(*sys.argv[1:3])
