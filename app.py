from flask import Flask, render_template

from models.database import init_db
from models.party_member import PartyMember

app = Flask(__name__)

init_db()


def carregar_builds(game_id: str) -> list[dict]:
    membros = PartyMember.buscar_por_jogo(game_id)
    builds = []
    for m in membros:
        build = PartyMember.buscar_build_completa(m["id"])
        if build is not None:
            builds.append(build)
    return builds


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/p3r")
def p3r():
    return render_template("p3r.html", builds=carregar_builds("p3r"), game_id="p3r")


@app.route("/p4g")
def p4g():
    return render_template("p4g.html", builds=carregar_builds("p4g"), game_id="p4g")


@app.route("/p5r")
def p5r():
    return render_template("p5r.html", builds=carregar_builds("p5r"), game_id="p5r")


if __name__ == "__main__":
    app.run(debug=True)