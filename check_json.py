from pathlib import Path
import json
import sys

# ========== 基础配置 ==========
root = Path(__file__).resolve().parent
artifacts_dir = root / "artifacts"
all_json_path = artifacts_dir / "relics_all.json"
single_dir = artifacts_dir / "relics_single"

required_fields = [
    "编号",
    "文物名称",
    "图像",
    "朝代",
    "种类",
    "材质",
    "作者",
    "铭文",
    "官方来源",
    "官方简介",
    "备注",
]

ok = True


def load_json(file_path):
    try:
        with file_path.open("r", encoding="utf-8") as f:
            return json.load(f), None
    except json.JSONDecodeError as e:
        return None, f"JSON 解析失败：{e}"
    except Exception as e:
        return None, f"读取失败：{e}"


def check_image(item, label):
    global ok
    img_value = item.get("图像")

    if img_value is None:
        ok = False
        print(f"[失败] {label}：缺少「图像」字段")
        return

    # 兼容字符串 / 列表
    if isinstance(img_value, str):
        image_list = [img_value]
    elif isinstance(img_value, list):
        image_list = img_value
    else:
        ok = False
        print(f"[失败] {label}：「图像」必须是字符串或数组")
        return

    if len(image_list) == 0:
        ok = False
        print(f"[失败] {label}：「图像」为空")
        return

    for img in image_list:
        if not isinstance(img, str) or not img.strip():
            ok = False
            print(f"[失败] {label}：存在无效图片路径 -> {img}")
            continue

        img_full = artifacts_dir / img
        if not img_full.exists():
            ok = False
            print(f"[失败] {label}：图片不存在 -> {img}")
        else:
            print(f"  [图片正常] {img}")


def check_required_fields(item, label):
    global ok
    for field in required_fields:
        if field not in item:
            ok = False
            print(f"[失败] {label}：缺少字段「{field}」")


def normalize_items(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [data]
    return []


print("===== 校验开始 =====")

# 1. 校验总文件
print("\n--- 总文件 ---")
all_data, err = load_json(all_json_path)
if err:
    ok = False
    print(f"[失败] 总文件：{err}")
    all_items = []
else:
    all_items = normalize_items(all_data)
    print(f"总文件读取成功，共 {len(all_items)} 条")

for idx, item in enumerate(all_items, start=1):
    if not isinstance(item, dict):
        ok = False
        print(f"[失败] 总文件第 {idx} 条不是对象")
        continue
    label = item.get("编号", f"总文件第{idx}条")
    check_required_fields(item, label)
    check_image(item, label)

# 2. 校验单件
print("\n--- 单件 JSON ---")
single_files = sorted(single_dir.glob("*.json"))
print(f"找到单件 JSON：{len(single_files)} 个")

for file_path in single_files:
    data, err = load_json(file_path)
    if err:
        ok = False
        print(f"[失败] {file_path.name}：{err}")
        continue

    items = normalize_items(data)
    if len(items) == 0:
        ok = False
        print(f"[失败] {file_path.name}：没有有效文物数据")
        continue

    for item in items:
        if not isinstance(item, dict):
            ok = False
            print(f"[失败] {file_path.name}：内容不是对象")
            continue
        label = f"{file_path.name} / {item.get('编号', '无编号')}"
        check_required_fields(item, label)
        check_image(item, label)

    if ok:
        print(f"[正常] {file_path.name}")

print("\n===== 校验结束 =====")

if ok:
    print("全部通过 [OK]")
    sys.exit(0)
else:
    print("存在问题 [×]")
    sys.exit(1)
