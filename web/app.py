import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flask import Flask, redirect, render_template, request, url_for  # noqa: E402

from agent import orchestrator  # noqa: E402
from agent.orchestrator import engine, handle_command, reset_session  # noqa: E402

app = Flask(__name__)

history: list[dict] = []  # basit, bellek-ici gecmis (sunucu kapanirsa silinir)

@app.route("/", methods=["GET"])
def index():
    telemetry = engine.get_telemetry().state
    return render_template("index.html", telemetry=telemetry, history=list(reversed(history)))


@app.route("/command", methods=["POST"])
def command():
    user_command = request.form.get("command", "").strip()
    if user_command:
        try:
            result = handle_command(user_command)
        except Exception as e:
            result = f"Beklenmeyen hata: {e}"
        basarili = not result.lower().startswith("komut reddedildi") and "hata" not in result.lower()
        reddedildi = result.lower().startswith("komut reddedildi")
        history.append({
            "command": user_command,
            "result": result,
            "basarili": basarili,
            "reddedildi": reddedildi,
        })
    return redirect(url_for("index"))


@app.route("/aciklama", methods=["POST"])
def aciklama():
    lr = orchestrator.last_rejection
    if lr is None:
        aciklama_metni = "Açıklanacak bir red bulunmuyor."
    else:
        aciklama_metni = lr['explanation']
    history.append({
        "command": "Neden reddedildi?",
        "result": aciklama_metni,
        "basarili": True,
        "reddedildi": False,
    })
    return redirect(url_for("index"))


@app.route("/reset", methods=["POST"])
def reset():
    reset_session()
    history.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)