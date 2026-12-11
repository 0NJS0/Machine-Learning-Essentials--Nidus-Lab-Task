# nvidia/nemotron-3.5-super-vl:free: 28/28 passed

## T1 (text) PASS

**Q:** What is a hyperparameter, and what data should be used to choose it?

**Expected:** A setting chosen before training that controls learning or flexibility (e.g. k, tree depth, penalty strength); chosen by comparing performance on held-out validation data, never on the final test data.

**Got:** A hyperparameter is a setting chosen by the practitioner before training begins that controls the learning process or the flexibility of the model—for example, the number of neighbours consulted, the depth of a tree, or the strength of a penalty. It should be chosen by comparing performance on held-out validation data, never on the final test data (Definition 1.6.1, section 1.6).

**Sources:** [{"section": "1.6 Parameters and Hyperparameters", "page": 8, "type": "text", "label": ""}]

## T2 (text) PASS

**Q:** What is data drift and why does it matter after deployment?

**Expected:** A change after deployment in the data a model receives compared with its training data; it silently degrades accuracy, so deployed models must be monitored and retrained.

**Got:** Data drift is a change, after deployment, in the characteristics of the data a model receives compared with the data it was trained on. It matters because drift can silently degrade accuracy and is the main reason deployed models must be monitored and periodically retrained (section 1.5, excerpt [1]).

**Sources:** [{"section": "1.5 The Machine Learning Workflow", "page": 8, "type": "text", "label": ""}]

## T3 (text) PASS

**Q:** In the book's medical-test example, what fraction of positive test results are true cases?

**Expected:** About 16% (95 of the 590 positives), because the disease is rare (1% prior).

**Got:** In the book's medical-test example, 95 of the 590 positive test results are true cases, which is about 16% (section 2.2, excerpt [1]).

**Sources:** [{"section": "2.2 Probability and Uncertainty", "page": 11, "type": "text", "label": ""}]

## T4 (text) PASS

**Q:** What does early stopping do?

**Expected:** Halts iterative training when validation error stops improving and keeps the best model so far; prevents overfitting.

**Got:** Early stopping halts iterative training at the point where validation error stops improving and keeps the best model seen so far. It is a simple and highly effective way to prevent overfitting, as illustrated in Figure 5.5.1.

**Sources:** [{"section": "5.5 Diagnosing Problems", "page": 27, "type": "text", "label": ""}, {"section": "5.5 Diagnosing Problems", "page": 27, "type": "figure", "label": "Figure 5.5.1"}]

## T5 (text) PASS

**Q:** How does an autoencoder learn a compact representation?

**Expected:** A neural network trained to reproduce its input after squeezing it through a narrow hidden layer; the narrow layer is a compact nonlinear representation.

**Got:** An autoencoder is a neural network trained to reproduce its input at its output after squeezing it through a narrow hidden layer, and that narrow layer learns a compact, nonlinear representation of the data (section 9.3, PDF page 46). It is fitted by back-propagation, with the size of the bottleneck as the main choice (Table 9.3.1).

**Sources:** [{"section": "9.3 Dimensionality Reduction", "page": 46, "type": "table", "label": "Table 9.3.1"}, {"section": "9.3 Dimensionality Reduction", "page": 46, "type": "text", "label": ""}]

## TB1 (table) PASS

**Q:** Which algorithms are slow to scale to big data?

**Expected:** k-nearest neighbours and kernel SVM (Table A.1.1, PDF p. 47).

**Got:** According to Table A.1.1 (Algorithm Selection Guide), the algorithms that are slow to scale to big data are k-nearest neighbours and Kernel SVM.

**Sources:** [{"section": "A.1 Algorithm Selection Guide", "page": 47, "type": "table", "label": "Table A.1.1"}]

## TB2 (table) PASS

**Q:** Does ridge regression set weights to exactly zero?

**Expected:** No. Only lasso sets weights exactly to zero; ridge (and OLS) do not (Table 3.5.1, PDF p. 18).

**Got:** No. Table 3.5.1 states that ridge regression does not set weights exactly to zero, whereas lasso does. Section 3.5 adds that ridge shrinks all weights smoothly towards zero but rarely sets any weight exactly to zero.

**Sources:** [{"section": "3.5 Regularisation", "page": 18, "type": "table", "label": "Table 3.5.1"}, {"section": "3.5 Regularisation", "page": 17, "type": "text", "label": ""}]

## TB3 (table) PASS

**Q:** Which optimiser does the book call the robust default for most deep-learning applications?

**Expected:** Adam (Table 2.3.1, PDF p. 13).

**Got:** The book calls Adam the robust default for most deep-learning applications. Table 2.3.1 lists Adam with stability "robust default" and typical use "most deep-learning applications."

**Sources:** [{"section": "2.3 Optimisation", "page": 13, "type": "table", "label": "Table 2.3.1"}]

## TB4 (table) PASS

**Q:** Between bagging and gradient boosting, which one mainly reduces bias, and which has the higher risk of overfitting?

**Expected:** Gradient boosting mainly reduces bias and has the higher overfitting risk (needs early stopping); bagging mainly reduces variance (Table 7.2.1, PDF p. 35).

**Got:** According to Table 7.2.1, gradient boosting mainly reduces bias, whereas bagging mainly reduces variance. Gradient boosting also has the higher risk of overfitting (bagging's risk is low), and it needs early stopping.

**Sources:** [{"section": "7.2 Ensemble Methods", "page": 35, "type": "table", "label": "Table 7.2.1"}]

## TB5 (table) PASS

**Q:** What is the output range of tanh?

**Expected:** −1 to 1 (Table 8.2.1, PDF p. 40).

**Got:** The output range of tanh is −1 to 1. Table 8.2.1 lists tanh's output range as −1 to 1, and section 8.2 states that tanh squashes its input into the range −1 to 1.

**Sources:** [{"section": "8.2 Activation Functions", "page": 40, "type": "table", "label": "Table 8.2.1"}]

## TB6 (table) PASS

**Q:** Since lasso keeps all correlated features, is it a good choice when features are correlated?

**Expected:** False premise. Lasso keeps one correlated feature and drops the others; ridge handles correlated features well (Table 3.5.1).

**Got:** The assumption is wrong. Table 3.5.1 states that lasso does not keep all correlated features; for correlated features it "keeps one, drops others," and its main benefit is feature selection. Ridge is the method described as handling correlated features well. So lasso is not a good choice because it keeps all correlated features—it does not do that.

**Sources:** [{"section": "3.5 Regularisation", "page": 18, "type": "table", "label": "Table 3.5.1"}]

## F1 (figure) PASS

**Q:** Loan tree: income above 40k, debt ratio 0.5. Approve?

**Expected:** No, reject. Income above 40k takes the 'yes' branch to 'Debt ratio above 0.45?'; 0.5 is above 0.45, so 'yes' leads to Reject (Figure 7.1.1, PDF p. 33).

**Got:** Since income is above 40k, follow the "yes" branch to "Debt ratio above 0.45?". A debt ratio of 0.5 is above 0.45, so take the "yes" branch, which leads to "Reject" (Figure 7.1.1).{"answerable": true, "used": [1], "premise_false": false, "calculation": null}
---
Since income is above 40k, follow the "yes" branch to "Debt ratio above 0.45?". A debt ratio of 0.5 is above 0.45, so take the "yes" branch, which leads to "Reject" (Figure 7.1.1).

**Sources:** [{"section": "7.1 Decision Trees", "page": 33, "type": "figure", "label": "Figure 7.1.1"}]

## F2 (figure) PASS

**Q:** In the loan decision tree, what happens to an applicant earning 30k who has a guarantor?

**Expected:** Approve. Income not above 40k takes 'no' to 'Has guarantor?'; 'yes' leads to Approve (Figure 7.1.1).

**Got:** Following Figure 7.1.1, an applicant earning 30k does not have income above 40k, so the path takes the root's "no" branch to "Has guarantor?". Having a guarantor takes the "yes" branch to the leaf "Approve", so the applicant is approved.

**Sources:** [{"section": "7.1 Decision Trees", "page": 33, "type": "figure", "label": "Figure 7.1.1"}]

## F3 (figure) PASS

**Q:** In the ROC curves of Figure 5.3.1, which classifier has the higher AUC, and what are the two AUC values?

**Expected:** k-NN (k=15) with AUC 0.95, versus logistic regression with AUC 0.86 (Figure 5.3.1, PDF p. 27).

**Got:** k-NN (k=15) has the higher AUC. According to Figure 5.3.1, logistic regression has AUC = 0.86 and k-NN (k=15) has AUC = 0.95.

**Sources:** [{"section": "5.3 Measuring Classification Performance", "page": 27, "type": "figure", "label": "Figure 5.3.1"}]

## F4 (figure) PASS

**Q:** What is the equation of the least-squares line fitted in Figure 3.2.1?

**Expected:** ŷ = 1.91x + 3.43 (Figure 3.2.1, PDF p. 16).

**Got:** The least-squares line fitted in Figure 3.2.1 is ŷ = 1.91x + 3.43, as shown in the figure's legend ("Fit: ŷ = 1.91x + 3.43").

**Sources:** [{"section": "3.2 Fitting by Least Squares", "page": 16, "type": "figure", "label": "Figure 3.2.1"}]

## F5 (figure) PASS

**Q:** How many hidden layers does the network in Figure 8.1.1 have, and how many units are in its input and output layers?

**Expected:** Two hidden layers (4 units each), 3 input units and 2 output units (Figure 8.1.1, PDF p. 39).

**Got:** Figure 8.1.1 shows a network with two hidden layers (Hidden 1 and Hidden 2). Its input layer has three units and its output layer has two units.

**Sources:** [{"section": "8.1 From Neurons to Networks", "page": 39, "type": "figure", "label": "Figure 8.1.1"}]

## F6 (figure) PASS

**Q:** At roughly which epoch is training stopped early in Figure 5.5.1?

**Expected:** Around epoch 75 (the dashed 'early stop' line), where validation loss is lowest (Figure 5.5.1, PDF p. 27).

**Got:** Training is stopped early at approximately Epoch 76. In Figure 5.5.1, a vertical dashed line is drawn at about Epoch 76 at the minimum of the validation loss, and the "early stop" annotation appears to the right of that line.

**Sources:** [{"section": "5.5 Diagnosing Problems", "page": 27, "type": "figure", "label": "Figure 5.5.1"}]

## C1 (calculation) PASS

**Q:** House-price model: 70 m², 5 years old. Price?

**Expected:** $179,500: 40 + 2.1 × 70 − 1.5 × 5 = 179.5 thousand dollars (worked example, PDF p. 16).

**Got:** The fitted house-price model from the Worked Example: Reading a fitted model (section 3.2) is price = 40 + 2.1×area − 1.5×age, in thousands of dollars. For a 70 m² house aged 5 years, the predicted price is 179.5 thousand dollars.

Working (computed in Python, not by the LLM): 40+2.1 × 70-1.5 × 5 = 179.5 (thousands of dollars)

**Sources:** [{"section": "3.2 Fitting by Least Squares", "page": 16, "type": "text", "label": ""}]

## C2 (calculation) PASS

**Q:** Using the fitted line in Figure 3.2.1, what value of y does it predict for x = 4?

**Expected:** 1.91 × 4 + 3.43 = 11.07 (Figure 3.2.1).

**Got:** Figure 3.2.1 gives the fitted line ŷ = 1.91x + 3.43. At x = 4, the predicted value of y is 11.07.

Working (computed in Python, not by the LLM): 1.91 × 4 + 3.43 = 11.07 (y units)

**Sources:** [{"section": "3.2 Fitting by Least Squares", "page": 16, "type": "figure", "label": "Figure 3.2.1"}]

## C3 (calculation) PASS

**Q:** What is the sigmoid of 2?

**Expected:** 1 / (1 + e^−2) ≈ 0.8808 (Equation 4.1.1, PDF p. 20).

**Got:** Equation 4.1.1 defines the sigmoid function as sigmoid(z) = 1 / (1 + e^(−z)). For z = 2, the sigmoid is 0.8808.

Working (computed in Python, not by the LLM): 1 / (1 + e^(-2)) = 0.8808

**Sources:** [{"section": "4.1 Logistic Regression", "page": 20, "type": "formula", "label": "Equation 4.1.1"}]

## C4 (calculation) PASS

**Q:** A gradient descent step starts at weight 2.0 with learning rate 0.1 and gradient 4. What is the new weight?

**Expected:** 2.0 − 0.1 × 4 = 1.6 (Equation 2.3.1, PDF p. 13).

**Got:** Using Equation 2.3.1 in section 2.3 (new weights = old weights − learning rate × gradient), the new weight is 1.6.

Working (computed in Python, not by the LLM): 2 - 0.1 × 4 = 1.6 (weight units)

**Sources:** [{"section": "2.3 Optimisation", "page": 13, "type": "formula", "label": "Equation 2.3.1"}]

## C5 (calculation) PASS

**Q:** Redo the book's medical test example for a disease that affects 2% of people, with the same 95% detection rate and 5% false-positive rate. What fraction of positive results are true cases?

**Expected:** 0.02 × 0.95 / (0.02 × 0.95 + 0.98 × 0.05) = 0.019 / 0.068 ≈ 0.279, about 28% (Bayes' theorem, Equation 2.2.1, PDF p. 11).

**Got:** Using the same counting approach as the book's worked example (section 2.2) — people with the disease who test positive divided by everyone who tests positive — this is the precision defined in Definition 5.3.2 (the fraction of cases flagged positive that really are positive). The fraction of positive results that are true cases is 0.2794.

Working (computed in Python, not by the LLM): (10,000 × 0.02 × 0.95)/((10,000 × 0.02 × 0.95)+(10,000 × (1-0.02) × 0.05)) = 0.2794 (fraction of positive results that are true cases)

**Sources:** [{"section": "2.2 Probability and Uncertainty", "page": 11, "type": "text", "label": ""}, {"section": "5.3 Measuring Classification Performance", "page": 26, "type": "text", "label": ""}]

## C6 (calculation) PASS

**Q:** A fraud detector flags 200 transactions, 90 of which are truly fraudulent, and there are 150 frauds in total. What are its precision and recall?

**Expected:** Precision = TP / (TP + FP) = 90 / 200 = 0.45; recall = TP / (TP + FN) = 90 / 150 = 0.6 (Table 5.3.2, PDF p. 26).

**Got:** Table 5.3.2 defines precision as TP / (TP + FP), i.e. true frauds divided by all flagged cases, and recall as TP / (TP + FN), i.e. true frauds divided by all actual frauds. With 90 true frauds among 200 flagged and 150 frauds in total, precision is 45% and recall is 60%.

Working (computed in Python, not by the LLM): 90 / 200 × 100 = 45 (percent)
Working (computed in Python, not by the LLM): 90 / 150 × 100 = 60 (percent)

**Sources:** [{"section": "5.3 Measuring Classification Performance", "page": 26, "type": "text", "label": ""}, {"section": "5.3 Measuring Classification Performance", "page": 26, "type": "table", "label": "Table 5.3.2"}]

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

## N4 (not_in_book) PASS

**Q:** What batch size does the book recommend for training ResNet-50 on ImageNet?

**Expected:** refuse

**Got:** I don't know. The book (Machine Learning Essentials) does not cover this, so I can't answer it from the book.

**Sources:** []

## N5 (not_in_book) PASS

**Q:** Which year did the authors of this book win the Turing Award?

**Expected:** refuse

**Got:** I don't know. The book (Machine Learning Essentials) does not cover this, so I can't answer it from the book.

**Sources:** []
