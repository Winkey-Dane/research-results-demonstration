# 实验室研究成果展示平台

为了更好地对外宣传实验室的成果，本平台将实验室的成果和数据集统一展示，用于体现实验室的科研实力。

# 项目配置

## 安装依赖

```bash
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
```

## 生成依赖(添加新包的时候调用)
```bash
python ./tools/generate_requirements.py
```

# 运行应用

```bash
python main.py
```

# 打包应用

```bash
# 如果没有pyinstaller，请安装
pip install pyinstaller

# 打包，自动识别平台
python ./build.py
```

# 代码上传

1. 从远端 `master` 分支创建新的本地分支（新分支是工作分支）
2. 提交更改到本地工作分支
3. 将远端 `master` 分支合并到当前工作分支
4. 将当前工作分支推送到远程
5. 在 `gitee` 上提交 `Merge Request`，申请将新分支合并到 `master` 分支

git学习资料：[Git教程](https://www.runoob.com/git/git-tutorial.html)，百度，`chatgpt`