# ScamLens AI

**An Explainable Artificial Intelligence System for Digital Scam Detection, Risk Assessment and Message Investigation**

ScamLens AI is a student prototype that screens pasted English message text. It combines a supervised spam/ham text classifier with transparent rule-based indicators to produce an investigation report.

## Features
- Official UCI SMS Spam Collection downloader.
- Text cleaning and label encoding.
- TF-IDF with unigrams and bigrams.
- Comparison of Multinomial Naive Bayes, Logistic Regression and Linear SVM.
- Model selection using spam-class F1, then spam recall and macro F1.
- Rule-based indicators for OTP/credentials, upfront payment, urgency, prize claims, links and remote-access requests.
- Heuristic risk score, possible category and explanation.
- Streamlit web interface and model evaluation page.
- Excel export for full cleaned data and reproducible train/test split.

## Scope and limitations
- The ML classifier predicts **spam** or **ham** using the UCI dataset labels. Spam and fraud are not identical.
- Rule matches are warning indicators, not proof of fraud.
- The risk score is a heuristic, **not a calibrated probability**.
- Users manually paste text. The app does not scan WhatsApp, SMS inboxes or email accounts.
- No live URL reputation checks, sender verification, OCR or multilingual model is implemented.
- False positives and false negatives are possible.
- Do not enter real OTPs, passwords, PINs, CVVs or other sensitive data.

## Dataset
UCI SMS Spam Collection: https://archive.ics.uci.edu/dataset/228/sms+spam+collection
The dataset contains English SMS messages labelled `ham` and `spam`. It is downloaded locally and is not committed to this repository.

## Setup – Windows PowerShell
Open this folder in VS Code:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If activation is blocked:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Setup – macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the application
Run commands from the repository root, in this order:

1. Download the dataset:
```bash
python -m src.download_dataset
```

2. Train and compare the models:
```bash
python -m src.train_model
```

This generates `models/scamlens_pipeline.joblib`, `reports/model_metrics.json` and `reports/model_comparison.csv`. Check these reports for the actual winning model and metrics; do not invent performance claims.

3. Optional Excel export:
```bash
python -m src.export_dataset_excel
```
Creates `reports/ScamLens_Dataset_Training_Testing.xlsx` with Summary, Full_Dataset, Training_Data and Testing_Data sheets.

4. Launch Streamlit:
```bash
python -m streamlit run src/app.py
```
Open the local URL printed in the terminal, usually http://localhost:8501.

## Optional tests
```bash
pip install pytest
python -m pytest
```

## Project structure
```text
ScamLens_AI_GitHub_Repository/
├── data/                  # downloaded dataset (not committed)
├── models/                # generated model (not committed)
├── reports/               # generated reports (not committed)
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── download_dataset.py
│   ├── data_loader.py
│   ├── train_model.py
│   ├── analyzer.py
│   ├── app.py
│   └── export_dataset_excel.py
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

## Method
1. Clean the UCI data and map ham=0, spam=1.
2. Split into 80% training and 20% testing using stratification.
3. Fit TF-IDF on training text only inside a scikit-learn Pipeline.
4. Train and evaluate three classifiers.
5. Select the model by spam F1, then spam recall, then macro F1.
6. Save the selected TF-IDF + classifier pipeline with Joblib.
7. At inference, show the raw ML result separately from the rule-assisted assessment.

## Dataset reference
Almeida, T. A., Gómez Hidalgo, J. M., & Yamakami, A. (2011). Contributions to the study of SMS spam filtering: new collection and results. Proceedings of the 2011 ACM Symposium on Document Engineering. UCI Machine Learning Repository, SMS Spam Collection. https://doi.org/10.24432/C5CC84
