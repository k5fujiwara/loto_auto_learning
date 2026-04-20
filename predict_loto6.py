import csv
import math
from typing import List, Set, Tuple, Dict


def read_draws(csv_path: str) -> Tuple[List[Set[int]], List[int]]:
    """
    CSVを読み込み、各回の本数字(6個)セットのリストとボーナス数字のリストを返す。
    対応ヘッダー例:
      - 回数,数字1,数字2,数字3,数字4,数字5,数字6,ボーナス数字
      - time,num_1,num_2,num_3,num_4,num_5,num_6,num_b
      - 回数,当選番号1,当選番号2,当選番号3,当選番号4,当選番号5,当選番号6,ボーナス数字
    """
    draws_main: List[Set[int]] = []
    draws_bonus: List[int] = []
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []

        # ヘッダー自動判別
        if {"数字1", "数字2", "数字3", "数字4", "数字5", "数字6", "ボーナス数字"}.issubset(fieldnames):
            main_keys = ["数字1", "数字2", "数字3", "数字4", "数字5", "数字6"]
            bonus_key = "ボーナス数字"
        elif {"num_1", "num_2", "num_3", "num_4", "num_5", "num_6", "num_b"}.issubset(fieldnames):
            main_keys = ["num_1", "num_2", "num_3", "num_4", "num_5", "num_6"]
            bonus_key = "num_b"
        elif {"当選番号1", "当選番号2", "当選番号3", "当選番号4", "当選番号5", "当選番号6", "ボーナス数字"}.issubset(fieldnames):
            main_keys = ["当選番号1", "当選番号2", "当選番号3", "当選番号4", "当選番号5", "当選番号6"]
            bonus_key = "ボーナス数字"
        else:
            # 既知フォーマットでない場合は空返し
            return [], []

        for row in reader:
            if not row:
                continue
            try:
                nums = [int(row[k]) for k in main_keys]
                bonus = int(row[bonus_key])
            except Exception:
                # 数値に変換できない行はスキップ
                continue
            draws_main.append(set(nums))
            draws_bonus.append(bonus)
    return draws_main, draws_bonus


def build_features_for_number(
    history_main: List[Set[int]], history_bonus: List[int], number: int, time_index: int
) -> List[float]:
    """
    与えられた履歴(0..time_index-1)から、指定したnumberの特徴量を生成。
    特徴量例:
    - 直近5回/10回での出現回数(本数字)
    - これまでの累計出現回数(本数字)
    - 直近で出たか(本数字)
    - 直近5回/10回でのボーナス出現回数
    - ボーナス累計出現回数
    - 直近出現からの経過回数(本数字, ボーナス) 未出なら大きな値
    - 時間トレンド(正規化)
    """
    total_draws = time_index
    recent5 = history_main[max(0, total_draws - 5) : total_draws]
    recent10 = history_main[max(0, total_draws - 10) : total_draws]
    recent5_bonus = history_bonus[max(0, total_draws - 5) : total_draws]
    recent10_bonus = history_bonus[max(0, total_draws - 10) : total_draws]

    def count_in(draws: List[Set[int]]) -> int:
        return sum(1 for d in draws if number in d)

    def last_seen_gap(draws: List[Set[int]]) -> int:
        for idx in range(total_draws - 1, -1, -1):
            if number in history_main[idx]:
                return total_draws - 1 - idx
        # 未出の場合は大きな定数
        return 99

    def last_seen_gap_bonus(bonus_seq: List[int]) -> int:
        for idx in range(total_draws - 1, -1, -1):
            if number == history_bonus[idx]:
                return total_draws - 1 - idx
        return 99

    recent5_cnt = count_in(recent5)
    recent10_cnt = count_in(recent10)
    cumulative_cnt = count_in(history_main)
    last_draw_flag = 1 if total_draws > 0 and number in history_main[-1] else 0

    recent5_bonus_cnt = sum(1 for b in recent5_bonus if b == number)
    recent10_bonus_cnt = sum(1 for b in recent10_bonus if b == number)
    cumulative_bonus_cnt = sum(1 for b in history_bonus if b == number)

    gap_main = last_seen_gap(history_main)
    gap_bonus = last_seen_gap_bonus(history_bonus)

    # 時間トレンド(0..1)
    time_trend = 0.0 if total_draws <= 1 else (total_draws - 1) / max(1, len(history_main))

    return [
        recent5_cnt,
        recent10_cnt,
        cumulative_cnt,
        last_draw_flag,
        recent5_bonus_cnt,
        recent10_bonus_cnt,
        cumulative_bonus_cnt,
        gap_main,
        gap_bonus,
        time_trend,
    ]


def make_training_data(
    draws_main: List[Set[int]], draws_bonus: List[int], num_pool: int = 43
) -> Tuple[List[List[float]], List[int], List[List[float]], List[int]]:
    """
    学習用データ生成。
    X_main, y_main: 本数字出現(1/0)
    X_bonus, y_bonus: ボーナス出現(1/0)
    各回t(1..T-1)について、履歴0..t-1から特徴を作り、t回目のラベルを付与。
    """
    X_main: List[List[float]] = []
    y_main: List[int] = []
    X_bonus: List[List[float]] = []
    y_bonus: List[int] = []

    for t in range(1, len(draws_main)):
        history_main = draws_main[:t]
        history_bonus = draws_bonus[:t]
        current_main = draws_main[t]
        current_bonus = draws_bonus[t]

        for n in range(1, num_pool + 1):
            feat = build_features_for_number(history_main, history_bonus, n, t)
            X_main.append(feat)
            y_main.append(1 if n in current_main else 0)

            X_bonus.append(feat)
            y_bonus.append(1 if n == current_bonus else 0)

    return X_main, y_main, X_bonus, y_bonus


def predict_probabilities(
    draws_main: List[Set[int]], draws_bonus: List[int], num_pool: int = 43
) -> Tuple[Dict[int, float], Dict[int, float]]:
    """
    直近までの履歴から各数字(1..num_pool)の本数字/ボーナス出現確率を推定。
    scikit-learn が無い場合は、頻度・新しさベースの簡易スコアで代替。
    """
    try:
        from sklearn.linear_model import LogisticRegression
    except Exception:
        return heuristic_probabilities(draws_main, draws_bonus, num_pool)

    # 学習データ
    X_main, y_main, X_bonus, y_bonus = make_training_data(draws_main, draws_bonus, num_pool)

    if len(X_main) < 100:
        # データが極端に少ない場合はヒューリスティックにフォールバック
        return heuristic_probabilities(draws_main, draws_bonus, num_pool)

    # クラス不均衡対策
    clf_main = LogisticRegression(max_iter=200, solver="liblinear", class_weight="balanced", random_state=42)
    clf_bonus = LogisticRegression(max_iter=200, solver="liblinear", class_weight="balanced", random_state=42)

    clf_main.fit(X_main, y_main)
    clf_bonus.fit(X_bonus, y_bonus)

    # 予測フェーズ: 最新履歴で特徴作成
    t = len(draws_main)
    history_main = draws_main
    history_bonus = draws_bonus

    prob_main: Dict[int, float] = {}
    prob_bonus: Dict[int, float] = {}
    for n in range(1, num_pool + 1):
        feat = [build_features_for_number(history_main, history_bonus, n, t)]
        prob_main[n] = float(clf_main.predict_proba(feat)[0][1])
        prob_bonus[n] = float(clf_bonus.predict_proba(feat)[0][1])

    return prob_main, prob_bonus


def heuristic_probabilities(
    draws_main: List[Set[int]], draws_bonus: List[int], num_pool: int
) -> Tuple[Dict[int, float], Dict[int, float]]:
    """
    ライブラリが無い/学習データが少ない場合の代替: 直近頻度 + recency の単純スコア。
    スコアを0-1に正規化して確率風に扱う。
    """
    total = len(draws_main)
    recent_k = min(10, total)
    recent = draws_main[-recent_k:] if total > 0 else []

    # 出現回数
    freq: Dict[int, int] = {n: 0 for n in range(1, num_pool + 1)}
    for d in recent:
        for n in d:
            freq[n] += 1

    # recency 逆数
    rec_inv: Dict[int, float] = {n: 0.0 for n in range(1, num_pool + 1)}
    for n in range(1, num_pool + 1):
        gap = 99
        for idx in range(total - 1, -1, -1):
            if n in draws_main[idx]:
                gap = total - 1 - idx
                break
        rec_inv[n] = 1.0 / (1.0 + gap)

    # スコア合成
    scores = {n: 0.7 * (freq[n] / max(1, recent_k)) + 0.3 * rec_inv[n] for n in range(1, num_pool + 1)}
    max_s = max(scores.values()) if scores else 1.0
    min_s = min(scores.values()) if scores else 0.0
    span = max(1e-6, max_s - min_s)
    prob_main = {n: (scores[n] - min_s) / span for n in range(1, num_pool + 1)}

    # ボーナスは直近のボーナス頻度を弱く足す
    bonus_freq: Dict[int, int] = {n: 0 for n in range(1, num_pool + 1)}
    for b in draws_bonus[-recent_k:]:
        bonus_freq[b] += 1
    bonus_scores = {n: 0.5 * prob_main[n] + 0.5 * (bonus_freq[n] / max(1, recent_k)) for n in range(1, num_pool + 1)}
    max_sb = max(bonus_scores.values()) if bonus_scores else 1.0
    min_sb = min(bonus_scores.values()) if bonus_scores else 0.0
    span_b = max(1e-6, max_sb - min_sb)
    prob_bonus = {n: (bonus_scores[n] - min_sb) / span_b for n in range(1, num_pool + 1)}

    return prob_main, prob_bonus


def pick_numbers(prob_main: Dict[int, float], prob_bonus: Dict[int, float], k_main: int = 6) -> Tuple[List[int], int]:
    """
    確率(スコア)上位から本数字6個、残りからボーナス1個を選ぶ。
    """
    main_sorted = sorted(prob_main.items(), key=lambda x: x[1], reverse=True)
    chosen_main = [n for n, _ in main_sorted[:k_main]]

    remaining = {n: p for n, p in prob_bonus.items() if n not in chosen_main}
    bonus = max(remaining.items(), key=lambda x: x[1])[0] if remaining else max(prob_bonus, key=prob_bonus.get)

    return sorted(chosen_main), bonus


def main():
    csv_path = "loto6_results.csv"
    draws_main, draws_bonus = read_draws(csv_path)
    if not draws_main:
        print("CSVに有効なデータがありません。")
        return

    prob_main, prob_bonus = predict_probabilities(draws_main, draws_bonus, num_pool=43)
    main_numbers, bonus_number = pick_numbers(prob_main, prob_bonus, k_main=6)

    print("予測 本数字6個:", ", ".join(map(str, main_numbers)))
    print("予測 ボーナス数字:", bonus_number)


if __name__ == "__main__":
    main()
