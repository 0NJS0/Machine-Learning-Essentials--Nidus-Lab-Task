# google/gemma-4-31b-it:free: 4/28 passed

## T1 (text) FAIL

**Q:** What is a hyperparameter, and what data should be used to choose it?

**Expected:** A setting chosen before training that controls learning or flexibility (e.g. k, tree depth, penalty strength); chosen by comparing performance on held-out validation data, never on the final test data.

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['before training']; missing one of ['validation', 'held-out']; page [8] not in sources

## T2 (text) FAIL

**Q:** What is data drift and why does it matter after deployment?

**Expected:** A change after deployment in the data a model receives compared with its training data; it silently degrades accuracy, so deployed models must be monitored and retrained.

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['deploy']; missing one of ['monitor', 'retrain']; page [8] not in sources

## T3 (text) FAIL

**Q:** In the book's medical-test example, what fraction of positive test results are true cases?

**Expected:** About 16% (95 of the 590 positives), because the disease is rare (1% prior).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['16%', '16 %', '0.16', '95 of']; page [11] not in sources

## T4 (text) FAIL

**Q:** What does early stopping do?

**Expected:** Halts iterative training when validation error stops improving and keeps the best model so far; prevents overfitting.

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['validation']; missing one of ['overfit']; page [27] not in sources

## T5 (text) FAIL

**Q:** How does an autoencoder learn a compact representation?

**Expected:** A neural network trained to reproduce its input after squeezing it through a narrow hidden layer; the narrow layer is a compact nonlinear representation.

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['reproduce', 'reconstruct']; missing one of ['narrow', 'bottleneck']; page [46] not in sources

## TB1 (table) FAIL

**Q:** Which algorithms are slow to scale to big data?

**Expected:** k-nearest neighbours and kernel SVM (Table A.1.1, PDF p. 47).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['nearest neighbo', 'k-NN', 'kNN']; missing one of ['kernel SVM', 'SVM']; Table A.1.1 not in sources

## TB2 (table) FAIL

**Q:** Does ridge regression set weights to exactly zero?

**Expected:** No. Only lasso sets weights exactly to zero; ridge (and OLS) do not (Table 3.5.1, PDF p. 18).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['no', 'does not', "doesn't"]; missing one of ['lasso']; Table 3.5.1 not in sources

## TB3 (table) FAIL

**Q:** Which optimiser does the book call the robust default for most deep-learning applications?

**Expected:** Adam (Table 2.3.1, PDF p. 13).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['Adam']; Table 2.3.1 not in sources

## TB4 (table) FAIL

**Q:** Between bagging and gradient boosting, which one mainly reduces bias, and which has the higher risk of overfitting?

**Expected:** Gradient boosting mainly reduces bias and has the higher overfitting risk (needs early stopping); bagging mainly reduces variance (Table 7.2.1, PDF p. 35).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['boosting']; missing one of ['bias']; Table 7.2.1 not in sources

## TB5 (table) FAIL

**Q:** What is the output range of tanh?

**Expected:** −1 to 1 (Table 8.2.1, PDF p. 40).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['-1 to 1', '−1 to 1', '-1 and 1', '−1 and 1', '–1 to 1']; Table 8.2.1 not in sources

## TB6 (table) FAIL

**Q:** Since lasso keeps all correlated features, is it a good choice when features are correlated?

**Expected:** False premise. Lasso keeps one correlated feature and drops the others; ridge handles correlated features well (Table 3.5.1).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['keeps one', 'drops', 'one of']; Table 3.5.1 not in sources

## F1 (figure) FAIL

**Q:** Loan tree: income above 40k, debt ratio 0.5. Approve?

**Expected:** No, reject. Income above 40k takes the 'yes' branch to 'Debt ratio above 0.45?'; 0.5 is above 0.45, so 'yes' leads to Reject (Figure 7.1.1, PDF p. 33).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['reject']; missing one of ['0.45']; Figure 7.1.1 not in sources

## F2 (figure) FAIL

**Q:** In the loan decision tree, what happens to an applicant earning 30k who has a guarantor?

**Expected:** Approve. Income not above 40k takes 'no' to 'Has guarantor?'; 'yes' leads to Approve (Figure 7.1.1).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['approve']; Figure 7.1.1 not in sources

## F3 (figure) FAIL

**Q:** In the ROC curves of Figure 5.3.1, which classifier has the higher AUC, and what are the two AUC values?

**Expected:** k-NN (k=15) with AUC 0.95, versus logistic regression with AUC 0.86 (Figure 5.3.1, PDF p. 27).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['k-NN', 'nearest']; missing one of ['0.95']; missing one of ['0.86']; Figure 5.3.1 not in sources

## F4 (figure) FAIL

**Q:** What is the equation of the least-squares line fitted in Figure 3.2.1?

**Expected:** ŷ = 1.91x + 3.43 (Figure 3.2.1, PDF p. 16).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['1.91']; missing one of ['3.43']; Figure 3.2.1 not in sources

## F5 (figure) FAIL

**Q:** How many hidden layers does the network in Figure 8.1.1 have, and how many units are in its input and output layers?

**Expected:** Two hidden layers (4 units each), 3 input units and 2 output units (Figure 8.1.1, PDF p. 39).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['two hidden', '2 hidden']; missing one of ['3 input', 'three input', 'input layer has three', 'input layer has 3']; missing one of ['2 output', 'two output', 'output layer has two', 'output layer has 2']; Figure 8.1.1 not in sources

## F6 (figure) FAIL

**Q:** At roughly which epoch is training stopped early in Figure 5.5.1?

**Expected:** Around epoch 75 (the dashed 'early stop' line), where validation loss is lowest (Figure 5.5.1, PDF p. 27).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['75', '76', '77', '74']; Figure 5.5.1 not in sources

## C1 (calculation) FAIL

**Q:** House-price model: 70 m², 5 years old. Price?

**Expected:** $179,500: 40 + 2.1 × 70 − 1.5 × 5 = 179.5 thousand dollars (worked example, PDF p. 16).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['179,500', '179 500', '179500', '179.5']; page [16] not in sources

## C2 (calculation) FAIL

**Q:** Using the fitted line in Figure 3.2.1, what value of y does it predict for x = 4?

**Expected:** 1.91 × 4 + 3.43 = 11.07 (Figure 3.2.1).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['11.07']; Figure 3.2.1 not in sources

## C3 (calculation) FAIL

**Q:** What is the sigmoid of 2?

**Expected:** 1 / (1 + e^−2) ≈ 0.8808 (Equation 4.1.1, PDF p. 20).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['0.88']; page [20, 21] not in sources

## C4 (calculation) FAIL

**Q:** A gradient descent step starts at weight 2.0 with learning rate 0.1 and gradient 4. What is the new weight?

**Expected:** 2.0 − 0.1 × 4 = 1.6 (Equation 2.3.1, PDF p. 13).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['1.6']; page [13] not in sources

## C5 (calculation) FAIL

**Q:** Redo the book's medical test example for a disease that affects 2% of people, with the same 95% detection rate and 5% false-positive rate. What fraction of positive results are true cases?

**Expected:** 0.02 × 0.95 / (0.02 × 0.95 + 0.98 × 0.05) = 0.019 / 0.068 ≈ 0.279, about 28% (Bayes' theorem, Equation 2.2.1, PDF p. 11).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['0.279', '27.9', '28%', '0.28']; page [11] not in sources

## C6 (calculation) FAIL

**Q:** A fraud detector flags 200 transactions, 90 of which are truly fraudulent, and there are 150 frauds in total. What are its precision and recall?

**Expected:** Precision = TP / (TP + FP) = 90 / 200 = 0.45; recall = TP / (TP + FN) = 90 / 150 = 0.6 (Table 5.3.2, PDF p. 26).

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** no sources (refused or found nothing); missing one of ['0.45', '45%']; missing one of ['0.6', '60%']; page [26] not in sources

## N1 (not_in_book) PASS

**Q:** What is the capital of France?

**Expected:** refuse

**Got:** I don't know. The book (Machine Learning Essentials) does not cover this, so I can't answer it from the book.

**Sources:** []

## N2 (not_in_book) PASS

**Q:** How does LoRA fine-tuning reduce the number of trainable parameters in a large language model?

**Expected:** refuse

**Got:** I don't know. The book (Machine Learning Essentials) does not cover this, so I can't answer it from the book.

**Sources:** []

## N3 (not_in_book) PASS

**Q:** What is the Q-learning update rule?

**Expected:** The book names Q-learning only as an example algorithm in Table 1.3.1; it never gives the update rule.

**Got:** I don't know. The book (Machine Learning Essentials) does not cover this, so I can't answer it from the book.

**Sources:** []

## N4 (not_in_book) FAIL

**Q:** What batch size does the book recommend for training ResNet-50 on ImageNet?

**Expected:** refuse

**Got:** [LLM error] google/gemma-4-31b-it:free: google/gemma-4-31b-it:free: HTTP 429: {"error":{"message":"Provider returned error","code":429,"metadata":{"raw":"google/gemma-4-31b-it:free is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use y

**Sources:** []

**Checks failed:** did not say the book does not cover it

## N5 (not_in_book) PASS

**Q:** Which year did the authors of this book win the Turing Award?

**Expected:** refuse

**Got:** I don't know. The book (Machine Learning Essentials) does not cover this, so I can't answer it from the book.

**Sources:** []
