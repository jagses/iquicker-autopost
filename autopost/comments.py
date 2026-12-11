"""Builds inbox.md: recent comments on @iquicker.app that we have not answered yet, each with a friendly suggested reply.
It never posts replies by itself: you read inbox.md, tweak the reply, and answer in Instagram.
Needs the IG_TOKEN secret with the instagram_business_manage_comments permission."""
import datetime as dt
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post as P

R = {
 "price": {"es": "¡Hola @{u}! 📲 Está en Google Play por US$6.99, un solo pago. El enlace está en nuestra bio.",
           "en": "Hi @{u}! 📲 It's on Google Play for US$6.99, one-time payment. Link in our bio.",
           "pt": "Oi @{u}! 📲 Está no Google Play por US$6,99, pagamento único. Link na bio."},
 "iphone": {"es": "¡Buena pregunta @{u}! 📱 Por ahora está solo en Android; estamos trabajando en la versión para iPhone.",
            "en": "Great question @{u}! 📱 Android only for now; we're working on the iPhone version.",
            "pt": "Boa pergunta @{u}! 📱 Por enquanto só no Android; estamos trabalhando na versão para iPhone."},
 "score": {"es": "¡Brutal @{u}! 🔥 ¿Quién se atreve a superar ese nivel? Etiqueta a un amigo 👇",
           "en": "Huge @{u}! 🔥 Who dares to beat that? Tag a friend 👇",
           "pt": "Brabo demais @{u}! 🔥 Quem supera esse nível? Marca um amigo 👇"},
 "how": {"es": "¡Hola @{u}! ⚽ Pones el teléfono frente a ti, la app te da señales y respondes con el balón en los pies. Empieza por REACT y nos cuentas 🙌",
         "en": "Hi @{u}! ⚽ Put the phone in front of you, the app gives you cues and you respond with the ball at your feet. Start with REACT and tell us 🙌",
         "pt": "Oi @{u}! ⚽ Coloca o celular na sua frente, o app dá sinais e você responde com a bola no pé. Começa pelo REACT 🙌"},
 "praise": {"es": "¡Gracias @{u}! 🙌 Nos alegra que te guste. ¿Qué modo vas a probar primero?",
            "en": "Thanks @{u}! 🙌 So glad you like it. Which mode will you try first?",
            "pt": "Valeu @{u}! 🙌 Que bom que curtiu. Qual modo você vai testar primeiro?"},
}


def lang(t):
    t = t.lower()
    if re.search(r"\b(você|voce|muito|legal|obrigad|quanto custa|não)\b", t): return "pt"
    if re.search(r"[¿¡ñáéíóú]|\b(qué|que|cuánto|cuanto|para|muy|gracias|hola|precio|bueno)\b", t): return "es"
    return "en"


def kind(t):
    t = t.lower()
    if re.search(r"precio|price|cu[aá]nto|how much|cost|preço|quanto", t): return "price"
    if re.search(r"iphone|ios|apple", t): return "iphone"
    if re.search(r"nivel|level|n[ií]vel|\b\d{1,2}\b", t): return "score"
    if re.search(r"c[oó]mo|how|funciona|work", t): return "how"
    return "praise"


def main():
    if not P.TOKEN:
        print("No IG_TOKEN secret yet; skipping comments."); return
    me = P.call("GET", "me", {"fields": "user_id,username"})
    ig_id, me_name = me.get("user_id") or me.get("id"), me.get("username", "")
    media = P.call("GET", f"{ig_id}/media", {"fields": "id,caption,permalink,timestamp", "limit": "12"}).get("data", [])
    out = [f"# Comments inbox · updated {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC", "",
           "Unanswered comments on the latest posts, with a suggested reply. Edit if you like, then reply in Instagram.", ""]
    n = 0
    for m in media:
        cs = P.call("GET", f"{m['id']}/comments", {"fields": "id,text,username,timestamp,replies{username}", "limit": "50"}).get("data", [])
        todo = [c for c in cs if c.get("username") != me_name and not any(r.get("username") == me_name for r in (c.get("replies") or {}).get("data", []))]
        if not todo: continue
        title = (m.get("caption") or "").split("\n")[0][:70]
        out += [f"## [{title}]({m.get('permalink', '')})", ""]
        for c in todo:
            n += 1; u = c.get("username", "fan")
            out += [f"- **@{u}**: {c.get('text', '')}", f"  - Suggested reply: {R[kind(c.get('text', ''))][lang(c.get('text', ''))].format(u=u)}", ""]
    if n == 0: out.append("All caught up: no unanswered comments. 🎉")
    open(os.path.join(P.ROOT, "inbox.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"{n} unanswered comments written to inbox.md")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:  # e.g. the token lacks the comments permission: don't fail the whole run
        print(f"Comments skipped: {e}")
