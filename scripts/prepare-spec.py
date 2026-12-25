#!/usr/bin/env python3
"""Prepare the live API description for the SDK generators: prepare-spec.py <in.json> <out.json>

The server's description says nothing about authentication and leaves most answers untyped, so generated clients had no
place for the API key and dropped the body of almost every answer. This adds both, and removes the addresses that other
services call back (Stripe, Meta, Telegram, OAuth), which no SDK user calls.
"""
import json
import re
import sys

FILE = {"type": "string", "format": "binary"}
# The server's own Java classes for an uploaded file, which mean nothing to a client.
UPLOAD_CLASSES = ("FormDataContentDisposition", "FormDataMultiPart", "FormDataBodyPart", "BodyPart", "MultiPart",
                  "ContentDisposition", "ParameterizedHeader", "BodyPartMediaType")
CALLBACKS = {"metaVerify", "metaWebhook", "telegramWebhook", "socialOAuthCallback", "webhook"}


def plain_uploads(node):
    """Replace every reference to an upload class with a plain file field."""
    if isinstance(node, list):
        return [plain_uploads(n) for n in node]
    if not isinstance(node, dict):
        return node
    name = str(node.get("$ref", "")).rsplit("/", 1)[-1]
    if name in ("FormDataMultiPart", "MultiPart"):
        return {"type": "object", "properties": {"file": FILE, "name": {"type": "string"}, "datasetType": {"type": "string"}}}
    if name in UPLOAD_CLASSES:
        return dict(FILE)
    return {k: plain_uploads(v) for k, v in node.items()}


def plain(name):
    return re.sub("[^a-z0-9]", "", name.lower())


def one_spelling(schemas):
    """Where a field is described both as index_name and indexName, keep the documented index_name."""
    for schema in schemas.values():
        props = schema.get("properties", {})
        snake = {plain(p) for p in props if "_" in p}
        for p in [p for p in props if "_" not in p and plain(p) in snake]:
            del props[p]
            if p in schema.get("required", []):
                schema["required"].remove(p)


def distinct_names(spec):
    """Generators name an operation's parameters <Operation>Request: keep the schemas clear of those names."""
    ops = [op for item in spec["paths"].values() for op in item.values() if isinstance(op, dict)]
    for op in ops:
        if op.get("operationId") == "clone":      # a method every generated client already has
            op["operationId"] = "cloneListing"
    taken = {plain(op["operationId"]) + "request" for op in ops if "operationId" in op}
    text = json.dumps(spec)
    for name in list(spec["components"]["schemas"]):
        if plain(name) in taken:
            new = name[:-len("Request")] + "Payload"
            assert new not in spec["components"]["schemas"], new
            text = text.replace(f'"#/components/schemas/{name}"', f'"#/components/schemas/{new}"')
            text = text.replace(f'"{name}": {{', f'"{new}": {{', 1)
    return json.loads(text)


def main(src: str, dst: str) -> None:
    spec = json.load(open(src))
    spec["servers"] = [s for s in spec["servers"] if s["url"].startswith("https://")]
    spec.setdefault("components", {})["securitySchemes"] = {
        "ApiKey": {"type": "apiKey", "in": "header", "name": "X-API-Key",
                   "description": "Your API key, written as key_id:secret (console, API keys)"},
        "Session": {"type": "http", "scheme": "bearer", "description": "The session token returned by login"},
    }
    spec["security"] = [{"ApiKey": []}, {"Session": []}]
    for path in list(spec["paths"]):
        item = spec["paths"][path]
        for method in list(item):
            op = item[method]
            if op.get("operationId") in CALLBACKS:
                del item[method]
                continue
            answers = op.setdefault("responses", {})
            if "default" in answers and not any(c.startswith("2") for c in answers):
                # The API describes its answer as "default", which the Python client throws away.
                answers["200"] = answers.pop("default")
                answers["201"] = json.loads(json.dumps(answers["200"]))
            for code, resp in answers.items():
                if code != "default" and not code.startswith("2"):
                    continue
                content = resp.get("content") or {}
                types = {t.lower() for t in content}
                if all("schema" not in c for c in content.values()) and (not types or types & {"*/*", "application/json"}):
                    resp["content"] = {"application/json": {"schema": {}}}     # any JSON
        if not item:
            del spec["paths"][path]
    for name in UPLOAD_CLASSES:
        spec["components"]["schemas"].pop(name, None)
    spec["paths"] = plain_uploads(spec["paths"])
    one_spelling(spec["components"]["schemas"])
    spec = distinct_names(spec)
    json.dump(spec, open(dst, "w"), indent=1, ensure_ascii=False)
    print(sum(len(v) for v in spec["paths"].values()), "operations")


if __name__ == "__main__":
    main(*sys.argv[1:3])
