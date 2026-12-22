from pathlib import Path
import json
import sys
import os
import subprocess
import streamlit as st

root = Path(__file__).resolve().parent
all_json = root / "artifacts" / "relics_all.json"
single_dir = root / "artifacts" / "relics_single"
check_script = root / "check_json.py"

st.set_page_config(page_title="文物语料库进展看板")
st.title("任佳瑶｜文物语料库数据看板")

if all_json.exists():
    try:
        data = json.loads(all_json.read_text(encoding="utf-8"))
        st.success(f"总文件读取成功：{len(data)} 条")
        st.dataframe(data, use_container_width=True)
    except Exception as e:
        st.error(f"总文件读取失败：{e}")
else:
    st.error(f"找不到总文件：{all_json}")

single_files = sorted(single_dir.glob("*.json")) if single_dir.exists() else []
st.subheader(f"单件 JSON：{len(single_files)} 个")

if st.button("运行 check_json.py"):
    try:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        result = subprocess.run(
            [sys.executable, str(check_script)],
            capture_output=True,
            text=True,
            errors="replace",
            cwd=str(root),
            env=env,
        )

        out = result.stdout or ""
        err = result.stderr or ""
        combined = out + "\n" + err

        st.code(combined if combined.strip() else "（没有捕获到输出）")
        st.write("退出码：", result.returncode)

        if result.returncode == 0:
            st.success("校验通过")
        else:
            st.error("校验存在问题")
    except Exception as e:
        st.exception(e)
