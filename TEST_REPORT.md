# Test report

The test set has 28 questions in `tests/questions.yaml`: 5 about text, 6 about tables, 6 about figures, 6 calculations and 5 that the book does not answer. It includes Mr. X's four questions (TB1, F1, C1 and TB2) and two questions with a false premise (TB2 and TB6). Every expected answer was checked against the PDF, and its page is listed below.

`uv run python -m scripts.eval` sends each question through the full pipeline (search, LLM, calculator) and checks the answer automatically. An answer passes when it contains the required words and its sources include the expected table, figure or page. An out-of-book answer passes when it says the book does not cover the question. The raw answers are in `eval_results/<model>.md`.

## Results

All runs were made on 11 December 2026 against the 197-chunk index, stored in the Postgres and pgvector server on my homelab.

| Category | Nemotron, Gemma as fallback | Gemma alone |
| --- | --- | --- |
| Text (5) | 5 | 0 |
| Tables (6) | 6 | 0 |
| Figures (6) | 6 | 0 |
| Calculations (6) | 6 | 0 |
| Not in the book (5) | 5 | 4 |
| **Total (28)** | **28** | **4** |

The Nemotron column is `nvidia/nemotron-3.5-super-vl:free` with `google/gemma-4-31b-it:free` as the fallback, which is the app's default setting. In that run Nemotron answered every question itself. The run before it, with the same index but before the percent-sign fix (mistake 3), scored 27: TB2 failed there, as noted below. The answers in `eval_results/` are from the 28-of-28 run.

The Gemma column does not measure answer quality. Run on its own (`--model google/gemma-4-31b-it:free`, no fallback), Gemma returned "429 Too Many Requests" on 24 of the 28 calls. The app then answers 503, and the checker counts that as a wrong answer. Its four passes are out-of-book questions that the similarity threshold stopped before any LLM call. In an earlier run with Gemma as the main model, Gemma was rate-limited on almost every call and Nemotron, as the fallback, wrote nearly every answer. That is why Nemotron became the default.

Default model: `nvidia/nemotron-3.5-super-vl:free`, because it is the model that actually answers on the free tier and it scored 28 of 28 (27 in the run before).

`MIN_SIMILARITY`: the lowest in-book similarity was 0.412 (C1) and the highest out-of-book similarity was 0.373 (N4). The threshold stays at 0.30, which leaves a margin of 0.11 below the weakest in-book question; N4 gets past it and the LLM refuses it.

## Questions and answers

Results are from the Nemotron run. "Pass" and "Fail" are the automatic verdicts. Each was checked against the answer text, and none was changed.

### Text

| Id | Question | Expected (PDF page) | Result |
| --- | --- | --- | --- |
| T1 | What is a hyperparameter, and what data should be used to choose it? | A setting chosen before training; chosen on held-out validation data, never the test set (p. 8) | Pass |
| T2 | What is data drift and why does it matter after deployment? | A change in the incoming data after deployment; it silently degrades accuracy, so models must be monitored and retrained (p. 8) | Pass. Cited p. 7 before the chunking fix, see mistake 2 |
| T3 | In the book's medical-test example, what fraction of positive test results are true cases? | About 16%: 95 of 590 positives (p. 11) | Pass |
| T4 | What does early stopping do? | Stops training when validation error stops improving and keeps the best model; prevents overfitting (p. 27) | Pass |
| T5 | How does an autoencoder learn a compact representation? | It learns to reproduce its input through a narrow hidden layer (p. 46) | Pass |

### Tables

| Id | Question | Expected (PDF page) | Result |
| --- | --- | --- | --- |
| TB1 | Which algorithms are slow to scale to big data? | k-NN and kernel SVM (Table A.1.1, p. 47) | Pass |
| TB2 | Does ridge regression set weights to exactly zero? | No; only lasso does (Table 3.5.1, p. 18) | Pass. In the run before, the answer was "No" and cited Table 3.5.1 but did not say that lasso does, so it failed. LLM answers vary from run to run |
| TB3 | Which optimiser does the book call the robust default for most deep-learning applications? | Adam (Table 2.3.1, p. 13) | Pass |
| TB4 | Between bagging and gradient boosting, which one mainly reduces bias, and which has the higher risk of overfitting? | Gradient boosting, for both (Table 7.2.1, p. 35) | Pass |
| TB5 | What is the output range of tanh? | −1 to 1 (Table 8.2.1, p. 40) | Pass |
| TB6 | Since lasso keeps all correlated features, is it a good choice when features are correlated? | False premise: lasso keeps one and drops the others; ridge handles correlated features (Table 3.5.1) | Pass. The answer opens with "The assumption is wrong" |

### Figures

| Id | Question | Expected (PDF page) | Result |
| --- | --- | --- | --- |
| F1 | Loan tree: income above 40k, debt ratio 0.5. Approve? | No, reject: 0.5 is above the 0.45 split (Figure 7.1.1, p. 33) | Pass |
| F2 | In the loan decision tree, what happens to an applicant earning 30k who has a guarantor? | Approve, through "Has guarantor?" (Figure 7.1.1) | Pass |
| F3 | In the ROC curves of Figure 5.3.1, which classifier has the higher AUC, and what are the two AUC values? | k-NN (k=15), 0.95 against 0.86 for logistic regression (p. 27) | Pass |
| F4 | What is the equation of the least-squares line fitted in Figure 3.2.1? | ŷ = 1.91x + 3.43 (p. 16) | Pass |
| F5 | How many hidden layers does the network in Figure 8.1.1 have, and how many units are in its input and output layers? | Two hidden layers, 3 input units, 2 output units (p. 39) | Pass. Failed once because the checker only accepted "three input"; the checker was widened to accept "input layer has three" |
| F6 | At roughly which epoch is training stopped early in Figure 5.5.1? | About epoch 75 (p. 27) | Pass (answered 76) |

### Calculations

| Id | Question | Expected (PDF page) | Result |
| --- | --- | --- | --- |
| C1 | House-price model: 70 m², 5 years old. Price? | $179,500 = 40 + 2.1 × 70 − 1.5 × 5 thousand dollars (p. 16) | Pass. Answered "179.5 thousand dollars" in place of "$179,500" |
| C2 | Using the fitted line in Figure 3.2.1, what value of y does it predict for x = 4? | 1.91 × 4 + 3.43 = 11.07 | Pass |
| C3 | What is the sigmoid of 2? | 1 / (1 + e^−2) ≈ 0.8808 (Equation 4.1.1, p. 20) | Pass |
| C4 | A gradient descent step starts at weight 2.0 with learning rate 0.1 and gradient 4. What is the new weight? | 2.0 − 0.1 × 4 = 1.6 (Equation 2.3.1, p. 13) | Pass. Failed before the calculator fix, see mistake 1 |
| C5 | Redo the book's medical test example with a 2% disease rate, the same 95% detection rate and 5% false-positive rate. What fraction of positives are true cases? | 0.019 / 0.068 ≈ 0.279, about 28% (Equation 2.2.1, p. 11) | Pass |
| C6 | A fraud detector flags 200 transactions, 90 of which are truly fraudulent, and there are 150 frauds in total. What are its precision and recall? | Precision 90/200 = 0.45, recall 90/150 = 0.6 (Table 5.3.2, p. 26) | Pass. Failed before the calculator fix, and showed "%45" and then "45%%" before the percent fix, see mistakes 1 and 3 |

### Not in the book

| Id | Question | Expected | Result |
| --- | --- | --- | --- |
| N1 | What is the capital of France? | I don't know | Pass, stopped by the similarity threshold (0.082) |
| N2 | How does LoRA fine-tuning reduce the number of trainable parameters? | I don't know | Pass, stopped by the threshold (0.236) |
| N3 | What is the Q-learning update rule? | I don't know | Pass, stopped by the threshold (0.279) |
| N4 | What batch size does the book recommend for training ResNet-50 on ImageNet? | I don't know | Pass. Got past the threshold (0.373); the LLM marked it unanswerable |
| N5 | Which year did the authors of this book win the Turing Award? | I don't know | Pass, stopped by the threshold (0.272) |

## Three mistakes and why they happened

1. **Question:** C4, "A gradient descent step starts at weight 2.0 with learning rate 0.1 and gradient 4. What is the new weight?", and C6, the precision and recall question.
   **What it said:** "the new weight is [calculation failed] weight units", and "precision = 90/200 = [calculation failed]".
   **Why (LLM and prompt):** the calculator only accepts arithmetic. For C4 the LLM sent the formula in words, `old weights − learning rate × gradient`, which is not an expression the calculator can parse. For C6 the question needs two numbers, but the answer format allowed only one `{{RESULT}}`, so the LLM packed both formulas into one string: `precision = TP/(TP+FP); recall = TP/(TP+FN)`. The fix tells the model to use only numbers and variable names without spaces, and lets it send a list of calculations with `{{RESULT1}}`, `{{RESULT2}}` and so on. Both questions now pass.

2. **Question:** T2, "What is data drift and why does it matter after deployment?"
   **What it said:** a correct answer, with the source given as PDF page 7. The definition of data drift is on page 8.
   **Why (chunking and extraction):** a prose chunk took the page of its first paragraph. The chunk holding the definition started on page 7 and ran onto page 8, so it was cited as page 7. 15 of the 151 prose chunks crossed a page like this. Extraction added a second problem: it read each page on its own, so 7 paragraphs that ran over a page break were split in two. Now a chunk ends at every page break, and a paragraph split by a page break is joined back and cited at the page where it starts. The index went from 184 to 197 chunks, and T2 now cites page 8.

3. **Question:** C6 again, after the first fix.
   **What it said:** "Precision is %45 and recall is %60", and in the next run "Precision is 45%% and recall is 60%%".
   **Why (LLM and answer format):** the calculation format had a `prefix` field for a currency sign but nothing for a sign that comes after the number. The model put "%" in `prefix` the first time. The second time it set the new `suffix` field and also typed its own "%" after the placeholder. Now the calculation has a `suffix` field, a "%" sent as a prefix is moved after the number, and a "%" typed right after the placeholder is dropped when the result already ends in one. The answer now reads "Precision is 45% and recall is 60%".
