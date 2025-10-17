import os
import subprocess
import tempfile

mirror_source_map = {
    "pyqt6": "https://mirrors.aliyun.com/pypi/simple/"
}

def run_cmd(cmd):
    """运行命令并返回输出"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip()

def generate_min_requirements(project_path="."):
    print("🔍 正在分析项目依赖...")

    # 临时文件
    tmp_reqs = tempfile.NamedTemporaryFile(delete=False, suffix=".txt")
    tmp_all = tempfile.NamedTemporaryFile(delete=False, suffix=".txt")
    tmp_reqs.close()
    tmp_all.close()

    print(tmp_reqs.name, tmp_all.name)

    try:
        # 确保依赖工具存在
        subprocess.run("pip install pipreqs pip-chill -q", shell=True, check=True)

        # 1️⃣ 用 pipreqs 扫描项目实际 import 的包
        run_cmd(f"pipreqs {project_path} --encoding=utf8 --force --savepath {tmp_reqs.name}")

        # 2️⃣ 用 pip-chill 获取当前环境中安装的包和版本
        all_pkgs = run_cmd("pip-chill")

        with open(tmp_all.name, "w", encoding="utf-8") as f:
            f.write(all_pkgs)

        # 3️⃣ 求交集：只保留项目中实际用到的库
        reqs = set()
        with open(tmp_reqs.name, "r", encoding="utf-8") as f:
            for line in f:
                print(line)
                pkg = line.split("==")[0].strip()
                if pkg:
                    reqs.add(pkg.lower())

        print(reqs)

        final_lines = []
        with open(tmp_all.name, "r", encoding="utf-8") as f:
            for line in f:
                pkg = line.split("==")[0].strip()
                if pkg.lower() in reqs:
                    if pkg.lower() in mirror_source_map:
                        line = "-i " + mirror_source_map[pkg.lower()] + " " + line
                    final_lines.append(line.strip())

        print(final_lines)

        # 4️⃣ 写出最终 requirements.txt
        with open(os.path.join(project_path , "requirements.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(sorted(final_lines)) + "\n")

        print("✅ 已生成最小化 requirements.txt，包含以下依赖：")
        for line in final_lines:
            print("  ", line)

    finally:
        os.remove(tmp_reqs.name)
        os.remove(tmp_all.name)


if __name__ == "__main__":
    """返回当前执行脚本所在的目录"""
    # 获取当前脚本的绝对路径
    script_path = os.path.abspath(__file__)
    # 从绝对路径中提取目录部分
    script_dir = os.path.dirname(script_path)
    generate_min_requirements(os.path.dirname(script_dir))
