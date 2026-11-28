# GitHub 更新操作（v3 一致性版）

## 推荐：使用 GitHub 网页上传

1. 在电脑上解压 `corridor-depth-v3-github-ready.zip`。
2. 打开 https://github.com/LandBoat0610/corridor-depth ，进入 `main` 分支。
3. 选择 `Add file` → `Upload files`，把**解压后 `corridor-depth` 文件夹里面的内容**拖进上传框（包含 `paper/`、`verification/`、`certificates/`、`.github/` 等子目录）。请勿只上传 ZIP 文件或多嵌套一层 `corridor-depth/`。
4. 核对更改清单，提交到 `main`（或新分支再发 PR）。
5. 打开 `Actions` → `Verify computer-assisted proof` 查看执行结果。
6. 打开 `paper/corridor-depth.pdf`，确认与这次提供的 PDF 一致；打开 README 确认不再把 path bijection 作为结果。

如果网页上传不保留隐藏的 `.github/` 目录，使用本机 git 提交最稳妥。

## Git 命令方式（从解压后 `corridor-depth` 文件夹旁执行）

```bash
git clone https://github.com/LandBoat0610/corridor-depth.git corridor-depth-live
# 将本包 corridor-depth/ 内的文件和隐藏目录复制到 corridor-depth-live/ 根目录，覆盖同名文件
cd corridor-depth-live
git add -A
git commit -m "Synchronize v3 manuscript, unbounded certificates, and verification workflow"
git push origin main
```

## 注意

- `certificates/linear.jsonl` 是必要的，不要因为文件较大而省略。
- `exact_linear.py` 和 `certificate_tools.py` 应与证书一同提交。
- 旧版 `verify_lemma4.py`、`verify_boundary_largek.py` 保留作为有界回归测试，不可说它们单独证明无界命题。
- 证明结论是 **reachable final flag relations are preserved**，不是路径双射。
- 上传不等于通过独立同行审稿；不要把 CI 绿灯解释成形式化证明。
