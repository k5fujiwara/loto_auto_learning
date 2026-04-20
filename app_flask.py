import os
from typing import Dict, Tuple

from flask import Flask, render_template, request

from predict_loto6 import read_draws, predict_probabilities, pick_numbers
from been_predict_loto6 import run_been_model


app = Flask(__name__)


def load_history_from_fixed_csv() -> Tuple[list, list, str]:
    """固定ファイル 'loto6_results.csv' を読み込み、(draws_main, draws_bonus, error_message) を返す。"""
    csv_path = "loto6_results.csv"
    if not os.path.exists(csv_path):
        return [], [], "作業フォルダに 'loto6_results.csv' が見つかりません。"
    try:
        dm, db = read_draws(csv_path)
        if not dm:
            return [], [], "CSVに有効なデータがありません。"
        return dm, db, ""
    except Exception as e:
        return [], [], f"CSV読み込みエラー: {e}"


def get_next_time_from_csv(csv_path: str = "loto6_results.csv") -> int:
    """CSVの最大『回数/time』+1 を返す。異常時は0。"""
    try:
        import csv as _csv
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            reader = _csv.reader(f)
            rows = list(reader)
            if not rows or len(rows) < 2:
                return 0
            header = [h.strip() for h in rows[0]]
            # ヘッダー優先で列を特定
            idx = 0
            if "回数" in header:
                idx = header.index("回数")
            elif "time" in header:
                idx = header.index("time")
            # データ部から最大値を取得
            max_time = 0
            for r in rows[1:]:
                try:
                    t = int(str(r[idx]).strip())
                    if t > max_time:
                        max_time = t
                except Exception:
                    continue
            return max_time + 1 if max_time > 0 else 0
    except Exception:
        return 0


@app.route("/", methods=["GET", "POST"])
def index():
    context: Dict = {
        "results": None,
        "error": "",
    }

    if request.method == "POST":
        draws_main, draws_bonus, err = load_history_from_fixed_csv()
        if err:
            context.update({
                "error": err,
            })
            return render_template("index.html", **context)

        next_time = get_next_time_from_csv("loto6_results.csv")

        # 方式A: 既存ロジスティック/ヒューリスティック
        prob_main, prob_bonus = predict_probabilities(draws_main, draws_bonus, num_pool=43)
        a_main_numbers, a_bonus_number = pick_numbers(prob_main, prob_bonus, k_main=6)

        # 方式B: been の RandomForest
        try:
            b_main_numbers, b_bonus_number = run_been_model("loto6_results.csv", time_to_predict=next_time)
        except Exception as e:
            b_main_numbers, b_bonus_number = [], None
            context["error"] = (context.get("error", "") + f" | been方式エラー: {e}").strip(" |")

        context.update({
            "results": {
                "total_draws": len(draws_main),
                "next_time": next_time,
                "algo_a": {
                    "label": "確率モデル",
                    "main_numbers": a_main_numbers,
                    "bonus_number": a_bonus_number,
                },
                "algo_b": {
                    "label": "RandomForest",
                    "main_numbers": b_main_numbers,
                    "bonus_number": b_bonus_number,
                },
            },
        })

    return render_template("index.html", **context)


if __name__ == "__main__":
    # 開発用サーバ
    app.run(host="0.0.0.0", port=5000, debug=True)


