# 网页计算器发布说明

这个文件夹已经整理成一个可以直接上传 GitHub 的仓库根目录。你可以选择两种发布方式：

## 方式一：GitHub Pages 发布静态网页

适合展示给外国客户，打开速度快，不需要服务器。

1. 在 GitHub 新建一个仓库，例如 `precision-physiotherapy-calculator`。
2. 把本文件夹 `Web_Calculator_Publish_20260608` 里面的所有文件上传到仓库根目录。
3. 确认仓库根目录有 `index.html`。
4. 进入仓库 `Settings`。
5. 点击 `Pages`。
6. 在 `Build and deployment` 里选择：
   - Source: `Deploy from a branch`
   - Branch: `main`
   - Folder: `/root`
7. 保存后等待 GitHub 生成访问链接。

发布后访问链接通常类似：

```text
https://你的用户名.github.io/precision-physiotherapy-calculator/
```

## 方式二：Streamlit Cloud 发布交互式网页

适合需要更正式的模型展示，包括概率条、DCA、校准图、模型系数表。

1. 先按上面方法把本文件夹上传到 GitHub 仓库。
2. 打开 Streamlit Community Cloud。
3. 选择 `New app`。
4. 连接你的 GitHub 仓库。
5. 设置：
   - Branch: `main`
   - Main file path: `streamlit_app.py`
6. 点击部署。

Streamlit 会自动读取：

- `requirements.txt`
- `streamlit_app.py`
- `model_coefficients.json`
- `assets/decision_curve_enhanced.csv`
- `assets/calibration_curve_groups.csv`
- `assets/prediction_validation.csv`

## 本地预览 Streamlit

如果你电脑已经安装 Python，可以在这个文件夹里运行：

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## 更新模型的方法

以后如果你用真实锁定数据重新建模，只需要替换：

- `model_coefficients.json`
- `assets/prediction_validation.csv`
- `assets/calibration_curve_groups.csv`
- `assets/decision_curve_enhanced.csv`
- `assets/prediction_probabilities.csv`

替换后重新推送到 GitHub，GitHub Pages 和 Streamlit Cloud 会使用新的文件。

## 建议仓库公开前检查

- 不要上传任何患者姓名、电话、住院号、身份证号、病历号等可识别信息。
- `assets/prediction_probabilities.csv` 当前只包含研究编号、结局和预测概率；如果以后替换真实数据，请确认研究编号不可反向识别患者。
- 对外展示前，把页面标题、机构名称、联系人信息按需要加入 `index.html` 或 Streamlit 页面。
