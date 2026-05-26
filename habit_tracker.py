import json
import os
import sys
from datetime import datetime, timedelta

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "habits.json")


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"habits": [], "records": {}}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "habits" not in data:
            data["habits"] = []
        if "records" not in data:
            data["records"] = {}
        for date in list(data["records"].keys()):
            data["records"][date] = [h for h in data["records"][date] if h in data["habits"]]
        return data
    except (json.JSONDecodeError, IOError):
        return {"habits": [], "records": {}}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_today():
    return datetime.now().strftime("%Y-%m-%d")


def add_habit(data):
    print("\n--- 添加习惯 ---")
    name = input("请输入习惯名称: ").strip()
    if not name:
        print("习惯名称不能为空！")
        return
    if name in data["habits"]:
        print(f"习惯「{name}」已存在！")
        return
    data["habits"].append(name)
    save_data(data)
    print(f"已添加习惯：{name}")


def remove_habit(data):
    print("\n--- 删除习惯 ---")
    if not data["habits"]:
        print("还没有添加任何习惯！")
        return
    list_habits(data)
    try:
        idx = int(input("请输入要删除的习惯编号: ")) - 1
        if 0 <= idx < len(data["habits"]):
            name = data["habits"].pop(idx)
            for date in data["records"]:
                if name in data["records"][date]:
                    data["records"][date].remove(name)
            save_data(data)
            print(f"已删除习惯：{name}")
        else:
            print("无效的编号！")
    except ValueError:
        print("请输入有效的数字！")


def list_habits(data):
    if not data["habits"]:
        print("还没有添加任何习惯！")
        return
    print("\n当前习惯列表：")
    for i, habit in enumerate(data["habits"], 1):
        print(f"  {i}. {habit}")


def check_in(data):
    print("\n--- 今日打卡 ---")
    if not data["habits"]:
        print("还没有添加任何习惯，请先添加习惯！")
        return
    today = get_today()
    existing = data["records"].get(today, [])

    if existing:
        print(f"今日已完成：{', '.join(existing)}")
        print("将更新今日打卡记录，请重新选择完成的习惯。")
    else:
        print("今日尚未打卡，请选择完成的习惯。")

    list_habits(data)
    print("\n输入完成的习惯编号，多个用空格分隔（例如：1 3）")
    print("输入 0 表示今天全部没完成")
    try:
        choices = input("请选择: ").strip().split()
        if not choices:
            print("未选择任何习惯，打卡取消")
            return
        if choices[0] == "0":
            data["records"][today] = []
            save_data(data)
            print("已更新今日打卡：全部未完成")
            return

        completed = []
        for c in choices:
            idx = int(c) - 1
            if 0 <= idx < len(data["habits"]):
                habit = data["habits"][idx]
                if habit not in completed:
                    completed.append(habit)
            else:
                print(f"忽略无效编号：{c}")

        data["records"][today] = completed
        save_data(data)
        if completed:
            print(f"已更新今日打卡完成：{', '.join(completed)}")
        else:
            print("未选择任何有效的习惯，打卡取消")
    except ValueError:
        print("请输入有效的数字！")


def show_weekly_stats(data):
    print("\n--- 最近一周完成情况 ---")
    if not data["habits"]:
        print("还没有添加任何习惯！")
        return

    today = datetime.now()
    dates = [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

    header = ["习惯"] + [f"{dates[i][5:]}\n{weekdays[(datetime.strptime(dates[i], '%Y-%m-%d').weekday())]}" for i in range(7)]
    col_widths = [max(len(h), 8) for h in header]

    for i in range(len(col_widths)):
        if i == 0:
            col_widths[i] = max(len(h) for h in data["habits"] + [header[0]]) + 2
        else:
            col_widths[i] = 8

    print("-" * (sum(col_widths) + len(col_widths) + 1))
    header_line = "|"
    for i, h in enumerate(header):
        lines = h.split("\n")
        header_line += f" {lines[0]:^{col_widths[i]}} |"
    print(header_line)
    if len(header[1].split("\n")) > 1:
        header_line2 = "|"
        for i, h in enumerate(header):
            lines = h.split("\n")
            header_line2 += f" {lines[1] if len(lines) > 1 else '':^{col_widths[i]}} |"
        print(header_line2)
    print("-" * (sum(col_widths) + len(col_widths) + 1))

    for habit in data["habits"]:
        row = f"| {habit:<{col_widths[0]-2}} |"
        for date in dates:
            done = habit in data["records"].get(date, [])
            mark = "✓" if done else " "
            row += f" {mark:^{col_widths[1]}} |"
        print(row)
    print("-" * (sum(col_widths) + len(col_widths) + 1))

    print("\n图例：✓ 已完成    未完成")


def show_completion_rate(data):
    print("\n--- 习惯总完成率 ---")
    if not data["habits"]:
        print("还没有添加任何习惯！")
        return
    if not data["records"]:
        print("还没有任何打卡记录！")
        return

    all_dates = sorted(data["records"].keys())
    if not all_dates:
        print("还没有任何打卡记录！")
        return

    start_date = datetime.strptime(all_dates[0], "%Y-%m-%d")
    end_date = datetime.strptime(all_dates[-1], "%Y-%m-%d")
    total_days = (end_date - start_date).days + 1

    print(f"统计周期：{all_dates[0]} 至 {all_dates[-1]}（共 {total_days} 天）")
    print("-" * 50)
    print(f"{'习惯':<12}{'完成天数':<10}{'总天数':<10}{'完成率':<10}")
    print("-" * 50)

    for habit in data["habits"]:
        done_days = sum(1 for date in data["records"] if habit in data["records"][date])
        rate = (done_days / total_days * 100) if total_days > 0 else 0
        bar_len = int(rate / 5)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        print(f"{habit:<12}{done_days:<10}{total_days:<10}{rate:>6.1f}%  {bar}")
    print("-" * 50)


def show_menu():
    print("\n" + "=" * 30)
    print("      好习惯打卡小程序")
    print("=" * 30)
    print(f"今天是：{get_today()}")
    print("\n请选择操作：")
    print("  1. 添加习惯")
    print("  2. 删除习惯")
    print("  3. 今日打卡")
    print("  4. 查看最近一周")
    print("  5. 查看总完成率")
    print("  6. 退出")
    print("=" * 30)


def main():
    data = load_data()
    while True:
        show_menu()
        choice = input("请输入选项 (1-6): ").strip()
        if choice == "1":
            add_habit(data)
        elif choice == "2":
            remove_habit(data)
        elif choice == "3":
            check_in(data)
        elif choice == "4":
            show_weekly_stats(data)
        elif choice == "5":
            show_completion_rate(data)
        elif choice == "6":
            print("再见！坚持好习惯，加油！")
            sys.exit(0)
        else:
            print("无效的选项，请输入 1-6 之间的数字！")


if __name__ == "__main__":
    main()
