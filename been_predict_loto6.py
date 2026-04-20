from typing import List, Tuple, Optional

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score


def _predict_with_models(models, input_df: pd.DataFrame) -> List[int]:
    predictions: List[int] = []
    for model in models:
        pred = model.predict(input_df)[0]
        predictions.append(int(pred))
    return predictions


def run_been_model(csv_path: str = "loto6_results.csv", time_to_predict: Optional[int] = None) -> Tuple[List[int], int]:
    """
    RandomForest による been 方式の予測を実行し、本数字6個とボーナス数字を返す。

    引数:
      - csv_path: 学習に用いる CSV のパス
      - time_to_predict: 予測対象の回数。None の場合は CSV の最大回数 + 1 を用いる。
    戻り値:
      - (main_numbers[6], bonus_number)
    """
    data = pd.read_csv(csv_path, header=None, skiprows=1)
    data.columns = ["回数", "当選番号1", "当選番号2", "当選番号3", "当選番号4", "当選番号5", "当選番号6", "ボーナス数字"]
    data.dropna(inplace=True)

    X = data[["回数"]]
    y_nums = [data[f"当選番号{i}"] for i in range(1, 7)]
    y_b = data["ボーナス数字"]

    models = []
    for i in range(6):
        X_train, X_test, y_train, y_test = train_test_split(X, y_nums[i], test_size=0.2, random_state=100)
        model = RandomForestClassifier(random_state=100)
        model.fit(X_train, y_train)
        # 精度は学習時にのみ算出（ログ出力は呼び出し側で必要なら行う）
        _ = accuracy_score(y_test, model.predict(X_test))
        models.append(model)

    X_train, X_test, y_train, y_test = train_test_split(X, y_b, test_size=0.2, random_state=100)
    model_b = RandomForestClassifier(random_state=100)
    model_b.fit(X_train, y_train)
    _ = accuracy_score(y_test, model_b.predict(X_test))
    models.append(model_b)

    if time_to_predict is None:
        try:
            max_time = int(pd.to_numeric(data["回数"], errors="coerce").max())
        except Exception:
            max_time = int(data["回数"].max())
        time_to_predict = max_time + 1

    input_df = pd.DataFrame([[time_to_predict]], columns=["回数"])
    predicted_numbers = _predict_with_models(models, input_df)

    predicted_main_numbers = [int(num) for num in predicted_numbers[:6]]
    predicted_bonus_number = int(predicted_numbers[6])

    return predicted_main_numbers, predicted_bonus_number


if __name__ == "__main__":
    # CLI 実行用：従来の動作を維持
    csv_path = "loto6_results.csv"
    try:
        time_to_predict = int(input("予測したい回数を入力してください: "))
    except Exception:
        time_to_predict = None
    main_nums, bonus_num = run_been_model(csv_path, time_to_predict)
    label = "指定回" if time_to_predict is not None else "次回"
    t = time_to_predict if time_to_predict is not None else "(CSV最大+1)"
    print(f"{label} 第{t}回のロト6の予測:")
    print(f"  - 本数字: {main_nums}")
    print(f"  - ボーナス数字: {bonus_num}")