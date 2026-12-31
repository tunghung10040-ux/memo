import base64, gc, io, json, urllib.request
from PIL import Image
from memo_update import VERSION

URL = "https://script.google.com/macros/s/AKfycbwmMsvektBirvHA92BqSWOo1JIjXlEXauT6l1vTVBHwtIvEnBY_3yz0BkDjb8g88-uE/exec"

def picture(path):
    with Image.open(path) as im, io.BytesIO() as out:
        small = im.convert("RGB"); small.thumbnail((1280, 1280))
        small.save(out, "JPEG", quality=75); small.close()
        return {"mimeType": "image/jpeg", "data": base64.b64encode(out.getvalue()).decode()}

def send(form, bug_paths, feature_paths):
    rating = int(form.get("rating") or 0)
    if not 1 <= rating <= 5: return {"ok": False, "error": "rating"}
    bug, feature = bool(form.get("is_bug")), bool(form.get("is_feature"))
    try:
        body = json.dumps({
            "app_name": "Memo", "app_version": VERSION, "language": "EN" if form.get("language") == "EN" else "VI",
            "rating": rating,
            "is_bug": bug, "bug_description": form.get("bug", "") if bug else "",
            "bug_images": [picture(p) for p in bug_paths[:3]] if bug else [],
            "is_feature": feature, "feature_description": form.get("feature", "") if feature else "",
            "feature_images": [picture(p) for p in feature_paths[:3]] if feature else [],
            "additional_note": form.get("note", ""), "contact_info": form.get("contact", "")}).encode()
        request = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=60) as r: reply = json.loads(r.read(65536))
        ok = reply.get("status") == "success"
        return {"ok": ok, "id": reply.get("feedback_id", ""), "error": "" if ok else reply.get("message", "")}
    except Exception as e:
        return {"ok": False, "error": str(e)}
    finally:
        body = request = None; gc.collect()
