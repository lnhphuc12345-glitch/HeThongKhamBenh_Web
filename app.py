import os
from flask import Flask, jsonify, render_template, request

from he_thong import HeThongDieuPhoiKhamBenh

app = Flask(__name__)
he_thong = HeThongDieuPhoiKhamBenh()


@app.get("/")
def trang_chu():
    return render_template("index.html")


@app.get("/api/trang-thai")
def api_trang_thai():
    return jsonify(he_thong.lay_trang_thai())


@app.post("/api/tiep-nhan")
def api_tiep_nhan():
    du_lieu = request.get_json(silent=True) or {}
    thanh_cong, thong_bao = he_thong.tiep_nhan_benh_nhan(
        du_lieu.get("ho_ten", ""),
        du_lieu.get("muc_do", "Bình thường"),
    )
    return jsonify({"thanh_cong": thanh_cong, "thong_bao": thong_bao}), (200 if thanh_cong else 400)


@app.post("/api/ngau-nhien")
def api_ngau_nhien():
    thanh_cong, thong_bao = he_thong.tiep_nhan_ngau_nhien()
    return jsonify({"thanh_cong": thanh_cong, "thong_bao": thong_bao}), (200 if thanh_cong else 400)


@app.post("/api/dat-lai")
def api_dat_lai():
    he_thong.dat_lai_he_thong()
    return jsonify({"thanh_cong": True, "thong_bao": "Đã đặt lại hệ thống."})


@app.get("/api/lich-su")
def api_lich_su():
    return jsonify(he_thong.lay_lich_su())


if __name__ == "__main__":
    cong = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=cong, debug=False, threaded=True)
