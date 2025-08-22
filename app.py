from flask import Flask, request, render_template_string
import hashlib, string

app = Flask(__name__)

# Alfabeto Base62
ALPHABET = string.ascii_letters + string.digits
BASE = len(ALPHABET)

def int_to_base62(num: int) -> str:
    if num == 0:
        return ALPHABET[0]
    out = []
    while num > 0:
        num, rem = divmod(num, BASE)
        out.append(ALPHABET[rem])
    return ''.join(reversed(out))

def make_txid(chain: str, hash_hex: str, length=12, chk_len=2) -> str:
    h = hash_hex.lower().replace("0x","")
    try:
        num = int(h, 16)
    except ValueError:
        return "⚠️ Hash inválido"
    b62 = int_to_base62(num)
    chk = hashlib.sha256((chain + h).encode()).hexdigest()[:chk_len]
    return f"tx_{chain}_{b62[:length]}_{chk}"

# HTML simple
HTML = """
<!doctype html>
<title>TxID Generator</title>
<h2>Traductor Universal de Hashes 🔑</h2>
<form method="post">
  <label>Blockchain:</label>
  <input name="chain" value="eth"><br><br>
  <label>Hash:</label><br>
  <textarea name="hash" rows="3" cols="70">{{hash}}</textarea><br><br>
  <input type="submit" value="Generar TxID">
</form>

{% if txid %}
  <h3>Resultado:</h3>
  <p><b>TxID:</b> {{txid}}</p>
{% endif %}
"""

@app.route("/", methods=["GET", "POST"])
def index():
    txid = None
    hash_val = ""
    if request.method == "POST":
        chain = request.form.get("chain", "eth")
        hash_val = request.form.get("hash", "")
        txid = make_txid(chain, hash_val)
    return render_template_string(HTML, txid=txid, hash=hash_val)

# Endpoint API simple
@app.route("/api/encode", methods=["POST"])
def api_encode():
    data = request.get_json(force=True)
    chain = data.get("chain", "eth")
    hash_hex = data.get("hash", "")
    return {"txid": make_txid(chain, hash_hex)}

if __name__ == "__main__":
    # Render necesita host=0.0.0.0
    app.run(host="0.0.0.0", port=5000)
